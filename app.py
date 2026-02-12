import io
import os
import math
import copy
import json
import requests
import streamlit as st
import pandas as pd

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.text import MSO_AUTO_SIZE


# =========================
# CONFIG
# =========================
TEMPLATE_PATH = os.getenv("PPTX_TEMPLATE_PATH", "template_nr2.pptx")

# Secrets / ENV
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
MAPBOX_TOKEN = os.getenv("MAPBOX_TOKEN", "")
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "")

# Mapbox styles
MAPBOX_STYLE_SAT = "mapbox/satellite-streets-v12"
MAPBOX_STYLE_MAP = "mapbox/streets-v12"

# ---------- Streamlit page ----------
st.set_page_config(page_title="Cosimo Exposé Studio (Neu)", layout="wide")


# =========================
# PPTX HELPERS
# =========================
def _shape_xml_index(slide, shape):
    spTree = slide.shapes._spTree
    el = shape._element
    for i, child in enumerate(spTree):
        if child is el:
            return i
    return None


def _remove_shape(shape):
    el = shape._element
    el.getparent().remove(el)


def _add_pic_keep_zorder(slide, img_bytes, left, top, width, height, insert_at=None):
    """
    Add picture and (optionally) move it to a specific z-order index.
    """
    pic = slide.shapes.add_picture(io.BytesIO(img_bytes), left, top, width=width, height=height)
    if insert_at is not None:
        spTree = slide.shapes._spTree
        el = pic._element
        spTree.remove(el)
        spTree.insert(insert_at, el)
    return pic


def replace_picture_by_name(slide, shape_name, img_bytes):
    """
    Replace an existing picture shape by name, keeping exact position/size and z-order.
    """
    target = None
    for sh in slide.shapes:
        if sh.name == shape_name and sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
            target = sh
            break
    if target is None:
        raise ValueError(f"Bild-Shape '{shape_name}' nicht gefunden.")

    idx = _shape_xml_index(slide, target)
    left, top, width, height = target.left, target.top, target.width, target.height
    _remove_shape(target)
    _add_pic_keep_zorder(slide, img_bytes, left, top, width, height, insert_at=idx)


def set_text_keep_style(shape, new_text):
    """
    Replace text but keep first-run style as best as possible.
    Also enables "text to fit shape" so it won't overflow.
    """
    if not shape.has_text_frame:
        raise ValueError(f"Shape '{shape.name}' hat kein Textfeld.")

    tf = shape.text_frame

    # capture style from first run if exists
    base_font = None
    if tf.paragraphs and tf.paragraphs[0].runs:
        r0 = tf.paragraphs[0].runs[0]
        base_font = {
            "name": r0.font.name,
            "size": r0.font.size,
            "bold": r0.font.bold,
            "italic": r0.font.italic,
            "color": getattr(getattr(r0.font.color, "rgb", None), "value", None)
        }

    tf.clear()
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE

    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = new_text.strip()

    if base_font:
        run.font.name = base_font["name"]
        run.font.size = base_font["size"]
        run.font.bold = base_font["bold"]
        run.font.italic = base_font["italic"]
        # color handling is tricky across themes; we skip setting exact rgb if not safe.


def find_shape(slide, name, must_exist=True):
    for sh in slide.shapes:
        if sh.name == name:
            return sh
    if must_exist:
        raise ValueError(f"Shape '{name}' nicht gefunden.")
    return None


def find_table(slide, name):
    sh = find_shape(slide, name, must_exist=True)
    if sh.shape_type != MSO_SHAPE_TYPE.TABLE:
        raise ValueError(f"Shape '{name}' ist keine Tabelle.")
    return sh.table


def set_table_cell(table, r, c, text):
    cell = table.cell(r, c)
    tf = cell.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = str(text).strip()


def remove_slide(prs, slide_index_0based):
    """
    Remove slide at index.
    """
    sldIdLst = prs.slides._sldIdLst
    slides = list(prs.slides)
    slide = slides[slide_index_0based]
    rId = slide._element.getparent().attrib.get("r:id")
    # safer way:
    prs.part.drop_rel(slide._element.get("r:id"))
    sldIdLst.remove(sldIdLst[slide_index_0based])


def duplicate_slide(prs, slide):
    """
    Duplicate slide by deep-copying its XML.
    Returns new slide object (at end).
    """
    new_slide = prs.slides.add_slide(slide.slide_layout)
    # remove all shapes on new_slide
    for shp in list(new_slide.shapes):
        _remove_shape(shp)

    # copy shapes xml
    for shp in slide.shapes:
        new_el = copy.deepcopy(shp._element)
        new_slide.shapes._spTree.insert_element_before(new_el, 'p:extLst')

    return new_slide


# =========================
# API HELPERS
# =========================
@st.cache_data(show_spinner=False)
def mapbox_geocode(query: str):
    if not MAPBOX_TOKEN:
        raise RuntimeError("MAPBOX_TOKEN fehlt.")
    url = f"https://api.mapbox.com/geocoding/v5/mapbox.places/{requests.utils.quote(query)}.json"
    params = {"access_token": MAPBOX_TOKEN, "limit": 1, "language": "de"}
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()
    feats = data.get("features", [])
    if not feats:
        raise ValueError(f"Adresse nicht gefunden: {query}")
    lon, lat = feats[0]["center"]
    return float(lat), float(lon), feats[0].get("place_name", query)


@st.cache_data(show_spinner=False)
def google_distance_km(origin: str, destination: str, mode="driving"):
    if not GOOGLE_MAPS_API_KEY:
        raise RuntimeError("GOOGLE_MAPS_API_KEY fehlt.")
    url = "https://maps.googleapis.com/maps/api/distancematrix/json"
    params = {
        "origins": origin,
        "destinations": destination,
        "mode": mode,
        "language": "de",
        "units": "metric",
        "key": GOOGLE_MAPS_API_KEY
    }
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()
    if data.get("status") != "OK":
        raise RuntimeError(f"Google DistanceMatrix Fehler: {data}")
    el = data["rows"][0]["elements"][0]
    if el.get("status") != "OK":
        raise RuntimeError(f"DistanceMatrix Element Fehler: {el}")
    meters = el["distance"]["value"]
    km = meters / 1000.0
    return km


def mapbox_static_image(style: str, center_lat: float, center_lon: float, zoom: float, width=1200, height=800, markers=None):
    """
    markers: list of dicts: {"lat":..., "lon":..., "label":"1", "color":"e00518"}
    """
    if not MAPBOX_TOKEN:
        raise RuntimeError("MAPBOX_TOKEN fehlt.")

    # Mapbox marker labels are single char [a-z0-9]
    overlay = ""
    if markers:
        parts = []
        for m in markers:
            label = (m.get("label") or "1").lower()[:1]
            color = (m.get("color") or "e00518").replace("#", "")
            lon = m["lon"]
            lat = m["lat"]
            parts.append(f"pin-s-{label}+{color}({lon},{lat})")
        overlay = ",".join(parts) + "/"

    url = f"https://api.mapbox.com/styles/v1/{style}/static/{overlay}{center_lon},{center_lat},{zoom},0/{width}x{height}"
    params = {"access_token": MAPBOX_TOKEN, "attribution": "false", "logo": "false"}
    r = requests.get(url, params=params, timeout=60)
    r.raise_for_status()
    return r.content


def openai_generate_text(system: str, user: str, max_chars: int = 900):
    """
    Minimal OpenAI call (works with openai>=1.x).
    Falls back to manual text if no key.
    """
    if not OPENAI_API_KEY:
        return ""

    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)
        resp = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=0.5,
        )
        text = resp.choices[0].message.content.strip()
        if len(text) > max_chars:
            text = text[:max_chars].rsplit(" ", 1)[0].strip()
        return text
    except Exception as e:
        st.warning(f"OpenAI Fehler: {e}")
        return ""


# =========================
# UI STATE DEFAULTS
# =========================
def default_rent_table():
    # Tabelle 6 (8x8) and Tabelle 5 (5x8) structure: user edits.
    t6 = pd.DataFrame(
        [
            ["EG", "GE 0.1", "1.222 m²", "Bosch AG", "01.03.2026", "10 Jahre", "19,40 € / m²", "284.482 €"],
            ["1.OG", "GE 1.1", "1.141 m²", "Bosch AG", "01.03.2026", "10 Jahre", "18,50 € / m²", "253.253 €"],
            ["2.OG", "GE 2.1", "881 m²", "Bosch AG", "01.03.2026", "10 Jahre", "18,50 € / m²", "195.571 €"],
            ["3.OG", "GE 3.1", "838 m²", "Bosch AG", "01.03.2026", "10 Jahre", "18,50 € / m²", "185.954 €"],
            ["EG", "GE 0.3", "1.220 m²", "Cosimo Group", "01.03.2026", "10 Jahre", "17,90 € / m²", "262.056 €"],
            ["1.OG", "GE 1.2", "1.342 m²", "Cosimo Group", "01.03.2026", "10 Jahre", "18,50 € / m²", "297.826 €"],
            ["2.OG", "GE 2.2", "930 m²", "Cosimo Group", "01.03.2026", "10 Jahre", "18,50 € / m2", "206.433 €"],
        ],
        columns=["Gesch", "Einheit", "Mietfl.", "Mieter", "Mietbeginn", "Laufzeit", "NM/m²", "NM p.a."],
    )
    t5 = pd.DataFrame(
        [
            ["3.OG", "GE 3.2", "929 m²", "Cosimo Group", "01.03.2026", "10 Jahre", "18,50 € / m²", "206.300 €"],
            ["UG", "TG", "26 ST", "Bosch GmbH", "01.03.2026", "10 Jahre", "80,00 € / ST", "24.960 €"],
            ["UG", "TG", "24 ST", "Cosimo GmbH", "01.03.2026", "10 Jahre", "80,00 € / ST", "23.040 €"],
        ],
        columns=["Gesch", "Einheit", "Mietfl.", "Mieter", "Mietbeginn", "Laufzeit", "NM/m²", "NM p.a."],
    )
    return t6, t5


def parse_euro_to_float(s: str):
    if s is None:
        return 0.0
    s = str(s).strip()
    if not s:
        return 0.0
    # "1.939.875 €" -> 1939875
    s = s.replace("€", "").replace(" ", "")
    s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except:
        return 0.0


def parse_area_to_float(s: str):
    if s is None:
        return 0.0
    s = str(s).strip().lower()
    s = s.replace("m²", "").replace(" ", "").replace(".", "").replace(",", ".")
    try:
        return float(s)
    except:
        return 0.0


def format_euro(x: float):
    # German-ish formatting without locale dependency
    s = f"{x:,.0f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{s} €"


def format_km(x: float):
    if x < 1:
        return f"{int(round(x*1000))} m"
    return f"{x:.1f}".replace(".", ",") + " km"


# =========================
# UI
# =========================
st.title("Cosimo Exposé Studio – neue app.py (Template-basiert)")

with st.expander("Setup / Keys (Kurz)"):
    st.write(
        "- Lege `template_nr2.pptx` neben diese `app.py` (oder setze `PPTX_TEMPLATE_PATH`).\n"
        "- Setze Secrets/ENV: `OPENAI_API_KEY`, `MAPBOX_TOKEN`, `GOOGLE_MAPS_API_KEY`.\n"
        "- Export erstellt eine fertige PPTX auf Basis deiner Template."
    )

tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9, tab_floor, tab_export = st.tabs(
    ["1 Deckblatt", "2 Vorhaben", "3 Eckdaten", "4 Makro", "5 Mikro", "6 Mikro-Entfernungen",
     "7 Flurkarte/Luftbild", "8 Umgebung", "9 Visualisierung", "10+ Grundrisse", "Export"]
)

# ---------- PAGE 1 ----------
with tab1:
    c1, c2 = st.columns([1, 1])
    with c1:
        obj_title = st.text_input("Titel (Seite 1, Textfeld 21)", value="Bürogebäude (Neubau)")
        obj_address = st.text_area("Adresse (Seite 1, Textfeld 22)", value="Am Borsigturm 74\n13507 Berlin Tegel", height=80)
    with c2:
        cover_img = st.file_uploader("Deckblatt-Bild ersetzen (Seite 1, Grafik 3)", type=["png", "jpg", "jpeg", "webp"])

# ---------- PAGE 2 ----------
with tab2:
    left_img_p2 = st.file_uploader("Seite 2 Bild 1 ersetzen (Picture 2)", type=["png", "jpg", "jpeg", "webp"], key="p2a")
    right_img_p2 = st.file_uploader("Seite 2 Bild 2 ersetzen (Grafik 100)", type=["png", "jpg", "jpeg", "webp"], key="p2b")

    st.subheader("Vorhabensbeschreibung – Text (ChatGPT oder manuell)")
    p2_facts = st.text_area(
        "Stichpunkte/Fakten für ChatGPT (z. B. Grundstück, Gebäude, Stellplätze, Vermietung, Besonderheiten)",
        value="",
        height=120
    )

    colA, colB = st.columns([1, 1])
    with colA:
        if st.button("Text mit ChatGPT erzeugen (Seite 2)", use_container_width=True):
            system = "Du schreibst professionelle Exposé-Texte auf Deutsch, präzise, bankfähig."
            user = (
                "Erstelle eine Vorhabensbeschreibung in 1–2 Absätzen. "
                "Keine Überschrift, keine Bulletpoints. Maximal so lang, dass es in ein Textfeld passt.\n\n"
                f"Fakten:\n{p2_facts}"
            )
            st.session_state["p2_text"] = openai_generate_text(system, user, max_chars=1300)

    with colB:
        p2_text = st.text_area(
            "Text (wird in Seite 2 Textfeld 3 geschrieben)",
            value=st.session_state.get("p2_text", ""),
            height=220
        )
        st.session_state["p2_text"] = p2_text


# ---------- PAGE 3 ----------
with tab3:
    st.subheader("Eckdaten-Tabellen (bearbeiten + Auto-Summe)")

    colL, colR = st.columns([1, 1])
    with colL:
        img_p3 = st.file_uploader("Seite 3 Bild ersetzen (Grafik 7)", type=["png", "jpg", "jpeg", "webp"], key="p3img")

        st.caption("Tabelle 4 (2x2)")
        g1 = st.text_input("Grundstücksgröße (Tabelle 4, Zeile 0 Spalte 1)", value="3.604 m²")
        g2 = st.text_input("Gesamtmietfläche (Tabelle 4, Zeile 1 Spalte 1)", value="8.502 m²")
        st.session_state["t4_vals"] = (g1, g2)

    with colR:
        if "rent_t6" not in st.session_state:
            t6, t5 = default_rent_table()
            st.session_state["rent_t6"] = t6
            st.session_state["rent_t5"] = t5

        st.caption("Tabelle 6 (Haupttabelle)")
        t6_edit = st.data_editor(st.session_state["rent_t6"], num_rows="fixed", use_container_width=True, key="t6ed")
        st.session_state["rent_t6"] = t6_edit

        st.caption("Tabelle 5 (Rest + Summe wird berechnet)")
        t5_edit = st.data_editor(st.session_state["rent_t5"], num_rows="fixed", use_container_width=True, key="t5ed")
        st.session_state["rent_t5"] = t5_edit

        # Auto sum
        all_nm_pa = 0.0
        for df in (t6_edit, t5_edit):
            for v in df["NM p.a."].tolist():
                all_nm_pa += parse_euro_to_float(v)

        all_area = 0.0
        for df in (t6_edit, t5_edit):
            for v in df["Mietfl."].tolist():
                all_area += parse_area_to_float(v)

        avg_nm_m2 = 0.0
        if all_area > 0:
            avg_nm_m2 = all_nm_pa / all_area / 12.0  # approx per month per m² if area is m²; this is heuristic

        st.info(
            f"Auto-Summe (für Summe-Zeile): **{all_area:,.0f} m²**, **{format_euro(all_nm_pa)}**, "
            f"Ø **{avg_nm_m2:.2f} €/m²** (heuristisch)."
        )
        st.session_state["sum_area"] = all_area
        st.session_state["sum_nm_pa"] = all_nm_pa
        st.session_state["avg_nm_m2"] = avg_nm_m2


# ---------- PAGE 4 ----------
with tab4:
    st.subheader("Makrolage")

    macro_city = st.text_input("Stadt (für Makrotext)", value="Berlin")
    macro_address = st.text_input("Objektadresse (für Distanzberechnung & Geocoding)", value=obj_address.replace("\n", ", "))

    col1, col2 = st.columns([1, 1])
    with col1:
        st.caption("Makro-Text (ChatGPT)")
        macro_facts = st.text_area("Stichpunkte (Wirtschaft, Anbindung, Besonderheiten)", value="", height=120)
        if st.button("Makro-Text erzeugen", use_container_width=True):
            system = "Du schreibst professionelle Exposé-Texte auf Deutsch, bankfähig, ohne Übertreibungen."
            user = (
                "Schreibe einen Makrolage-Text (1 Absatz) für eine Immobilie. "
                "Maximal so lang, dass er in ein Textfeld passt. Keine Bulletpoints.\n\n"
                f"Stadt: {macro_city}\n"
                f"Objekt: {macro_address}\n"
                f"Stichpunkte:\n{macro_facts}"
            )
            st.session_state["macro_text"] = openai_generate_text(system, user, max_chars=1400)

        macro_text = st.text_area("Makro-Text (Seite 4 Textfeld 9)", value=st.session_state.get("macro_text", ""), height=220)
        st.session_state["macro_text"] = macro_text

    with col2:
        st.caption("Distanzen (Google) + Makro-Karte (Mapbox)")
        city_center_query = st.text_input("Stadtmitte Query", value=f"{macro_city} Mitte")
        hbf_query = st.text_input("Hauptbahnhof Query", value=f"{macro_city} Hauptbahnhof")
        airport_query = st.text_input("Flughafen Query", value=f"Flughafen {macro_city}")

        if st.button("Distanzen berechnen + Makro-Karte vorbereiten", use_container_width=True):
            # distances
            d1 = google_distance_km(macro_address, city_center_query)
            d2 = google_distance_km(macro_address, hbf_query)
            d3 = google_distance_km(macro_address, airport_query)

            st.session_state["macro_dist_lines"] = [
                f"{macro_city} Mitte\t\t\t{format_km(d1)}",
                f"{macro_city} Hauptbahnhof\t\t\t{format_km(d2)}",
                f"Flughafen\t\t\t{format_km(d3)}",
            ]

            # coords
            lat_o, lon_o, _ = mapbox_geocode(macro_address)
            lat_c, lon_c, _ = mapbox_geocode(city_center_query)
            lat_h, lon_h, _ = mapbox_geocode(hbf_query)
            lat_a, lon_a, _ = mapbox_geocode(airport_query)

            # center: object
            img = mapbox_static_image(
                style=MAPBOX_STYLE_MAP,
                center_lat=lat_o,
                center_lon=lon_o,
                zoom=10.5,
                width=1400,
                height=900,
                markers=[
                    {"lat": lat_o, "lon": lon_o, "label": "1", "color": "e00518"},
                    {"lat": lat_c, "lon": lon_c, "label": "2", "color": "111111"},
                    {"lat": lat_h, "lon": lon_h, "label": "3", "color": "111111"},
                    {"lat": lat_a, "lon": lon_a, "label": "4", "color": "111111"},
                ],
            )
            st.session_state["macro_map_img"] = img

        dist_lines = st.session_state.get("macro_dist_lines", [])
        st.text_area("Distanz-Liste (Seite 4 Textfeld 18)", value="\n".join(dist_lines), height=120)

        if st.session_state.get("macro_map_img"):
            st.image(st.session_state["macro_map_img"], caption="Makrolage Mapbox Vorschau (für Seite 4 Grafik 12)", use_container_width=True)


# ---------- PAGE 5 ----------
with tab5:
    st.subheader("Mikrolage")
    micro_facts = st.text_area("Stichpunkte für Mikrolage (Umfeld, ÖPNV, Versorgung, Highlights)", value="", height=120)
    if st.button("Mikro-Text erzeugen", use_container_width=True):
        system = "Du schreibst professionelle Exposé-Texte auf Deutsch, präzise, ohne Bulletpoints."
        user = (
            "Schreibe einen Mikrolage-Text (1 Absatz) für eine Immobilie. "
            "Maximal so lang, dass er in ein Textfeld passt. Keine Bulletpoints.\n\n"
            f"Objektadresse: {macro_address}\n"
            f"Stichpunkte:\n{micro_facts}"
        )
        st.session_state["micro_text"] = openai_generate_text(system, user, max_chars=1400)

    micro_text = st.text_area("Mikrolage-Text (Seite 5 Textfeld 5)", value=st.session_state.get("micro_text", ""), height=220)
    st.session_state["micro_text"] = micro_text

    colA, colB = st.columns(2)
    with colA:
        micro_img_left = st.file_uploader("Seite 5 Bild links ersetzen (Picture 4)", type=["png", "jpg", "jpeg", "webp"], key="p5l")
    with colB:
        micro_img_right = st.file_uploader("Seite 5 Bild rechts ersetzen (Picture 10)", type=["png", "jpg", "jpeg", "webp"], key="p5r")


# ---------- PAGE 6 ----------
with tab6:
    st.subheader("Mikrolage – Standortentfernungen (Google + Mapbox)")

    origin_addr = st.text_input("Projektstandort (Adresse)", value=macro_address)

    col1, col2 = st.columns(2)
    with col1:
        opnv_a = st.text_input("ÖPNV Standort 1", value="Bushaltestelle nahe Objekt")
        opnv_b = st.text_input("ÖPNV Standort 2", value="U-Bahn nahe Objekt")
        nah = st.text_input("Nahversorgung", value="Supermarkt nahe Objekt")
        uni_a = st.text_input("Universität/Hochschule 1", value="Universität")
        uni_b = st.text_input("Universität/Hochschule 2", value="Hochschule")
        uni_c = st.text_input("Universität/Hochschule 3", value="Technische Universität")
        hi_a = st.text_input("Highlight 1", value="Park")
        hi_b = st.text_input("Highlight 2", value="Museum")

    with col2:
        if st.button("Mikro-Entfernungen berechnen + Karte", use_container_width=True):
            # Distances
            d_opnv_a = google_distance_km(origin_addr, opnv_a)
            d_opnv_b = google_distance_km(origin_addr, opnv_b)
            d_nah = google_distance_km(origin_addr, nah)
            d_uni_a = google_distance_km(origin_addr, uni_a)
            d_uni_b = google_distance_km(origin_addr, uni_b)
            d_uni_c = google_distance_km(origin_addr, uni_c)
            d_hi_a = google_distance_km(origin_addr, hi_a)
            d_hi_b = google_distance_km(origin_addr, hi_b)

            # Build text similar to template block
            lines = []
            lines.append(f"1   Projektstandort / {origin_addr}")
            lines.append("")
            lines.append("2 ÖPNV\t\t\t\tEntfernung")
            lines.append(f"    {opnv_a}\t\t\t{format_km(d_opnv_a)}")
            lines.append(f"    {opnv_b}\t\t\t{format_km(d_opnv_b)}")
            lines.append("")
            lines.append("   Nahversorgung")
            lines.append(f"    {nah}\t\t\t{format_km(d_nah)}")
            lines.append("")
            lines.append("3 Universitäten (Uni) und Hochschule (HS)")
            lines.append(f"    {uni_a}\t\t\t{format_km(d_uni_a)}")
            lines.append(f"    {uni_b}\t\t\t{format_km(d_uni_b)}")
            lines.append(f"    {uni_c}\t\t\t{format_km(d_uni_c)}")
            lines.append("")
            lines.append("4 Highlights")
            lines.append(f"    {hi_a}\t\t\t{format_km(d_hi_a)}")
            lines.append(f"    {hi_b}\t\t\t{format_km(d_hi_b)}")

            st.session_state["micro_dist_text"] = "\n".join(lines)

            # Map image
            lat_o, lon_o, _ = mapbox_geocode(origin_addr)
            pts = []
            for lab, q in [("1", origin_addr), ("2", opnv_a), ("3", opnv_b), ("4", nah), ("5", uni_a), ("6", uni_b), ("7", uni_c), ("8", hi_a), ("9", hi_b)]:
                try:
                    lat, lon, _ = mapbox_geocode(q)
                    pts.append({"lat": lat, "lon": lon, "label": lab, "color": "e00518" if lab == "1" else "111111"})
                except:
                    pass

            st.session_state["micro_map_img"] = mapbox_static_image(
                style=MAPBOX_STYLE_MAP,
                center_lat=lat_o,
                center_lon=lon_o,
                zoom=13.0,
                width=1400,
                height=900,
                markers=pts[:15]
            )

        micro_dist_text = st.text_area(
            "Textblock (Seite 6 Textfeld 6)",
            value=st.session_state.get("micro_dist_text", ""),
            height=260
        )
        st.session_state["micro_dist_text"] = micro_dist_text

        if st.session_state.get("micro_map_img"):
            st.image(st.session_state["micro_map_img"], caption="Mikrolage Karte Vorschau (für Seite 6 Grafik 4)", use_container_width=True)


# ---------- PAGE 7 ----------
with tab7:
    st.subheader("Flurkarte & Luftbild (Seite 7)")

    col1, col2 = st.columns(2)
    with col1:
        flur_upload = st.file_uploader("Flurkarte (Upload optional) – ersetzt Grafik 4", type=["png", "jpg", "jpeg", "webp"], key="flur")
    with col2:
        luft_upload = st.file_uploader("Luftbild (Upload optional) – ersetzt Grafik 5", type=["png", "jpg", "jpeg", "webp"], key="luft")

    if st.button("Alternativ per Mapbox generieren (wenn kein Upload)", use_container_width=True):
        lat, lon, _ = mapbox_geocode(macro_address)
        if not flur_upload:
            st.session_state["flur_img"] = mapbox_static_image(MAPBOX_STYLE_MAP, lat, lon, zoom=16, width=1200, height=900, markers=[{"lat": lat, "lon": lon, "label": "1"}])
        if not luft_upload:
            st.session_state["luft_img"] = mapbox_static_image(MAPBOX_STYLE_SAT, lat, lon, zoom=17, width=1200, height=900, markers=[{"lat": lat, "lon": lon, "label": "1"}])

    if st.session_state.get("flur_img"):
        st.image(st.session_state["flur_img"], caption="Flurkarte Vorschau", use_container_width=True)
    if st.session_state.get("luft_img"):
        st.image(st.session_state["luft_img"], caption="Luftbild Vorschau", use_container_width=True)


# ---------- PAGE 8 ----------
with tab8:
    st.subheader("Bilder – Umgebung (Seite 8)")
    env_imgs = []
    cols = st.columns(5)
    keys = ["env1", "env2", "env3", "env4", "env5"]
    for i in range(5):
        with cols[i]:
            env_imgs.append(st.file_uploader(f"Bild {i+1}", type=["png", "jpg", "jpeg", "webp"], key=keys[i]))
    st.session_state["env_imgs"] = env_imgs


# ---------- PAGE 9 ----------
with tab9:
    st.subheader("Visualisierungen / Innenraum (Seite 9)")
    col1, col2 = st.columns(2)
    with col1:
        vis1 = st.file_uploader("Bild 1 (Grafik 12)", type=["png", "jpg", "jpeg", "webp"], key="vis1")
    with col2:
        vis2 = st.file_uploader("Bild 2 (Grafik 11)", type=["png", "jpg", "jpeg", "webp"], key="vis2")
    st.session_state["vis_imgs"] = [vis1, vis2]


# ---------- FLOORPLANS ----------
with tab_floor:
    st.subheader("Grundrisse (dynamische Seitenanzahl)")
    st.caption("Wenn du 1 Grundriss hochlädst, wird nur 1 Seite erstellt. Bei mehreren entsprechend mehr.")
    floor_imgs = st.file_uploader(
        "Grundriss-Bilder (mehrfach auswählen)",
        type=["png", "jpg", "jpeg", "webp"],
        accept_multiple_files=True,
        key="floor_imgs"
    )
    floor_titles = st.text_area(
        "Optional: Titel pro Grundriss (eine Zeile pro Bild). Leer lassen = automatische Nummerierung.",
        value="",
        height=120
    )
    st.session_state["floor_imgs_list"] = floor_imgs
    st.session_state["floor_titles_raw"] = floor_titles


# ---------- EXPORT ----------
with tab_export:
    st.subheader("Export PPTX")

    def build_pptx_bytes():
        prs = Presentation(TEMPLATE_PATH)

        # Slide references (template has 14 slides)
        s1 = prs.slides[0]
        s2 = prs.slides[1]
        s3 = prs.slides[2]
        s4 = prs.slides[3]
        s5 = prs.slides[4]
        s6 = prs.slides[5]
        s7 = prs.slides[6]
        s8 = prs.slides[7]
        s9 = prs.slides[8]
        # s10-13 will be replaced dynamically
        # s14 remains unchanged

        # --- Page 1 text & cover image ---
        set_text_keep_style(find_shape(s1, "Textfeld 21"), obj_title)
        set_text_keep_style(find_shape(s1, "Textfeld 22"), obj_address)

        if cover_img is not None:
            replace_picture_by_name(s1, "Grafik 3", cover_img.read())

        # --- Page 2 images & text ---
        if left_img_p2 is not None:
            replace_picture_by_name(s2, "Picture 2", left_img_p2.read())
        if right_img_p2 is not None:
            replace_picture_by_name(s2, "Grafik 100", right_img_p2.read())

        p2_txt = st.session_state.get("p2_text", "").strip()
        if p2_txt:
            set_text_keep_style(find_shape(s2, "Textfeld 3"), p2_txt)

        # --- Page 3 image & tables ---
        if img_p3 is not None:
            replace_picture_by_name(s3, "Grafik 7", img_p3.read())

        # Table 4 updates (2x2)
        t4 = find_table(s3, "Tabelle 4")
        g1, g2 = st.session_state.get("t4_vals", ("", ""))
        set_table_cell(t4, 0, 1, g1)
        set_table_cell(t4, 1, 1, g2)

        # Table 6 (8x8) first row is header in pptx; we fill rows 1..7
        t6 = find_table(s3, "Tabelle 6")
        df6 = st.session_state.get("rent_t6", pd.DataFrame())
        # Write rows (limit to 7)
        for i in range(min(7, len(df6))):
            row = df6.iloc[i].tolist()
            for c in range(8):
                set_table_cell(t6, i + 1, c, row[c] if c < len(row) else "")

        # Table 5 (5x8): rows 0..2 are items, row 4 is sum row in template
        t5 = find_table(s3, "Tabelle 5")
        df5 = st.session_state.get("rent_t5", pd.DataFrame())
        for i in range(min(3, len(df5))):
            row = df5.iloc[i].tolist()
            for c in range(8):
                set_table_cell(t5, i, c, row[c] if c < len(row) else "")

        # Sum row
        sum_area = st.session_state.get("sum_area", 0.0)
        sum_nm_pa = st.session_state.get("sum_nm_pa", 0.0)
        avg_nm_m2 = st.session_state.get("avg_nm_m2", 0.0)

        set_table_cell(t5, 4, 0, "Summe")
        set_table_cell(t5, 4, 1, f"{sum_area:,.0f}".replace(",", ".") + " m²" if sum_area else "")
        set_table_cell(t5, 4, 6, f"{avg_nm_m2:.2f}".replace(".", ",") + " € / m²" if avg_nm_m2 else "")
        set_table_cell(t5, 4, 7, format_euro(sum_nm_pa) if sum_nm_pa else "")

        # --- Page 4 macro text, distances, map ---
        macro_txt = st.session_state.get("macro_text", "").strip()
        if macro_txt:
            set_text_keep_style(find_shape(s4, "Textfeld 9"), macro_txt)

        dist_lines = st.session_state.get("macro_dist_lines", [])
        if dist_lines:
            set_text_keep_style(find_shape(s4, "Textfeld 18"), "\n".join(dist_lines))

        if st.session_state.get("macro_map_img"):
            replace_picture_by_name(s4, "Grafik 12", st.session_state["macro_map_img"])

        # --- Page 5 micro text & images ---
        micro_txt = st.session_state.get("micro_text", "").strip()
        if micro_txt:
            set_text_keep_style(find_shape(s5, "Textfeld 5"), micro_txt)

        if micro_img_left is not None:
            replace_picture_by_name(s5, "Picture 4", micro_img_left.read())
        if micro_img_right is not None:
            replace_picture_by_name(s5, "Picture 10", micro_img_right.read())

        # --- Page 6 micro distances text & map ---
        md_txt = st.session_state.get("micro_dist_text", "").strip()
        if md_txt:
            set_text_keep_style(find_shape(s6, "Textfeld 6"), md_txt)

        if st.session_state.get("micro_map_img"):
            replace_picture_by_name(s6, "Grafik 4", st.session_state["micro_map_img"])

        # --- Page 7 flur + luft ---
        if flur_upload is not None:
            replace_picture_by_name(s7, "Grafik 4", flur_upload.read())
        elif st.session_state.get("flur_img"):
            replace_picture_by_name(s7, "Grafik 4", st.session_state["flur_img"])

        if luft_upload is not None:
            replace_picture_by_name(s7, "Grafik 5", luft_upload.read())
        elif st.session_state.get("luft_img"):
            replace_picture_by_name(s7, "Grafik 5", st.session_state["luft_img"])

        # --- Page 8 env images (5 pics) ---
        # slide8 pictures are: Grafik 9, Grafik 10, Grafik 11, Grafik 17, Grafik 8
        env_map = ["Grafik 9", "Grafik 10", "Grafik 11", "Grafik 17", "Grafik 8"]
        env_imgs = st.session_state.get("env_imgs", [])
        for name, up in zip(env_map, env_imgs):
            if up is not None:
                replace_picture_by_name(s8, name, up.read())

        # --- Page 9 visualization images ---
        vis_map = ["Grafik 12", "Grafik 11"]
        vis_imgs = st.session_state.get("vis_imgs", [])
        for name, up in zip(vis_map, vis_imgs):
            if up is not None:
                replace_picture_by_name(s9, name, up.read())

        # --- Floorplan slides dynamic ---
        # Template currently has 4 floorplan slides at indices 9..12 (slides 10..13),
        # and last slide at index 13 must remain unchanged.
        floor_imgs = st.session_state.get("floor_imgs_list", []) or []
        raw_titles = (st.session_state.get("floor_titles_raw", "") or "").strip().splitlines()
        titles = [t.strip() for t in raw_titles if t.strip()]

        # Capture base floor slide BEFORE deleting (use slide 10 from template)
        base_floor_slide = prs.slides[9]  # slide 10 (Grundriss - EG)

        # Delete existing floor slides (slides 10-13) from end to start
        # Indices 12,11,10,9
        for idx in [12, 11, 10, 9]:
            # remove by index each time on current prs
            sldIdLst = prs.slides._sldIdLst
            sldIdLst.remove(sldIdLst[idx])

        # Insert new floor slides before last slide (which is now at end)
        # We'll append and then move before last by xml order
        last_slide = prs.slides[-1]

        def insert_before_last(new_slide):
            # move new_slide just before last_slide in sldIdLst
            sldIdLst = prs.slides._sldIdLst
            # last is at end
            # new is currently at end as well; move it to end-1
            sldId = sldIdLst[-1]
            sldIdLst.remove(sldId)
            sldIdLst.insert(len(sldIdLst)-1, sldId)

        n = len(floor_imgs)
        if n == 0:
            # If no floorplans provided, we simply don't add any floorplan slide.
            pass
        else:
            for i in range(n):
                ns = duplicate_slide(prs, base_floor_slide)
                insert_before_last(ns)

                # set title
                title_shape = None
                # base title on template is a text shape with the title text; in template it's a textbox named "Textfeld 2"
                # On floor slides it appears as "Textfeld 2" as well in many templates; we search by first text match fallback.
                for sh in ns.shapes:
                    if sh.has_text_frame and sh.text.strip():
                        # pick the title box by matching "Grundriss"
                        if "Grundriss" in sh.text:
                            title_shape = sh
                            break
                if title_shape:
                    t = titles[i] if i < len(titles) else f"Grundriss – {i+1}"
                    set_text_keep_style(title_shape, t)

                # replace picture: base has one picture named "Grafik 8" or similar
                # find first picture on slide
                pic_name = None
                for sh in ns.shapes:
                    if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                        pic_name = sh.name
                        break
                if pic_name:
                    replace_picture_by_name(ns, pic_name, floor_imgs[i].read())

        # Save
        buf = io.BytesIO()
        prs.save(buf)
        buf.seek(0)
        return buf.getvalue()

    export_name = st.text_input("Dateiname", value="Expose_export.pptx")

    if st.button("PPTX erstellen", type="primary", use_container_width=True):
        try:
            pptx_bytes = build_pptx_bytes()
            st.success("Export fertig.")
            st.download_button(
                "Download PPTX",
                data=pptx_bytes,
                file_name=export_name,
                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                use_container_width=True,
            )
        except Exception as e:
            st.error(f"Erstellung fehlgeschlagen: {e}")
