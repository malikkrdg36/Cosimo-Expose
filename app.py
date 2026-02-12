import io
import os
import re
import copy
import math
import requests
import streamlit as st
import pandas as pd

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.text import MSO_AUTO_SIZE

# -------------------------
# CONFIG
# -------------------------
TEMPLATE_PATH = os.getenv("PPTX_TEMPLATE_PATH", "template_nr2.pptx")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "") or st.secrets.get("OPENAI_API_KEY", "")
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "") or st.secrets.get("GOOGLE_MAPS_API_KEY", "")
MAPBOX_API_KEY = os.getenv("MAPBOX_API_KEY", "") or st.secrets.get("MAPBOX_API_KEY", "")

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

MAPBOX_STYLE_MAP = "mapbox/streets-v12"
MAPBOX_STYLE_SAT = "mapbox/satellite-streets-v12"

st.set_page_config(page_title="Cosimo Exposé Studio – Template (Auto)", layout="wide")


# =========================
# BASIC PARSING / FORMATTING
# =========================
def parse_euro_to_float(s):
    if s is None:
        return 0.0
    s = str(s).strip()
    if not s:
        return 0.0
    s = s.replace("€", "").replace(" ", "")
    s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except:
        return 0.0


def parse_area_to_float(s):
    if s is None:
        return 0.0
    s = str(s).strip().lower()
    s = s.replace("m²", "").replace(" ", "")
    s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except:
        return 0.0


def format_euro(x: float):
    s = f"{x:,.0f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{s} €"


def format_km_from_m(meters: float):
    if meters is None:
        return ""
    km = meters / 1000.0
    if km < 1:
        return f"{int(round(meters))} m"
    return f"{km:.1f}".replace(".", ",") + " km"


def one_line(s: str):
    return re.sub(r"\s+", " ", (s or "").strip())


# =========================
# GOOGLE API (wie in app-4.py)
# =========================
def gmaps_get(url, params, timeout=25):
    r = requests.get(url, params=params, timeout=timeout)
    if r.status_code != 200:
        raise RuntimeError(f"Google API HTTP {r.status_code}")
    return r.json()


@st.cache_data(show_spinner=False)
def google_geocode(address: str):
    if not GOOGLE_MAPS_API_KEY:
        raise RuntimeError("GOOGLE_MAPS_API_KEY fehlt.")
    url = "https://maps.googleapis.com/maps/api/geocode/json"
    data = gmaps_get(url, {"address": address, "language": "de", "key": GOOGLE_MAPS_API_KEY})
    if data.get("status") != "OK" or not data.get("results"):
        raise RuntimeError(f"Geocoding fehlgeschlagen: {data.get('status')}")
    res = data["results"][0]
    loc = res["geometry"]["location"]
    return float(loc["lat"]), float(loc["lng"]), res


@st.cache_data(show_spinner=False)
def google_distance_matrix(origin_lat, origin_lng, dests_latlng, mode="driving"):
    """
    dests_latlng: list[(lat,lng)]
    returns list[distance_m or None] in same order
    """
    if not GOOGLE_MAPS_API_KEY:
        raise RuntimeError("GOOGLE_MAPS_API_KEY fehlt.")
    if not dests_latlng:
        return []

    url = "https://maps.googleapis.com/maps/api/distancematrix/json"
    destinations = "|".join([f"{lat},{lng}" for lat, lng in dests_latlng])
    data = gmaps_get(
        url,
        {
            "origins": f"{origin_lat},{origin_lng}",
            "destinations": destinations,
            "mode": mode,
            "units": "metric",
            "language": "de",
            "key": GOOGLE_MAPS_API_KEY,
        },
    )
    if data.get("status") != "OK":
        return [None for _ in dests_latlng]

    els = data["rows"][0]["elements"]
    out = []
    for el in els:
        if el.get("status") != "OK":
            out.append(None)
        else:
            out.append(float(el["distance"]["value"]))
    return out


@st.cache_data(show_spinner=False)
def google_places_nearby(lat: float, lng: float, place_type: str, radius: int, max_results: int):
    if not GOOGLE_MAPS_API_KEY:
        raise RuntimeError("GOOGLE_MAPS_API_KEY fehlt.")
    url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
    data = gmaps_get(
        url,
        {
            "location": f"{lat},{lng}",
            "radius": radius,
            "type": place_type,
            "language": "de",
            "key": GOOGLE_MAPS_API_KEY,
        },
    )
    if data.get("status") not in ("OK", "ZERO_RESULTS"):
        return []
    out = []
    for rr in data.get("results", [])[:max_results]:
        loc = (rr.get("geometry") or {}).get("location") or {}
        if "lat" not in loc or "lng" not in loc:
            continue
        out.append({"name": rr.get("name"), "lat": float(loc["lat"]), "lng": float(loc["lng"]), "types": rr.get("types", [])})
    return out


@st.cache_data(show_spinner=False)
def google_places_textsearch(query: str, max_results: int = 3):
    if not GOOGLE_MAPS_API_KEY:
        raise RuntimeError("GOOGLE_MAPS_API_KEY fehlt.")
    url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
    data = gmaps_get(url, {"query": query, "language": "de", "key": GOOGLE_MAPS_API_KEY})
    if data.get("status") not in ("OK", "ZERO_RESULTS"):
        return []
    out = []
    for rr in data.get("results", [])[:max_results]:
        loc = (rr.get("geometry") or {}).get("location") or {}
        if "lat" not in loc or "lng" not in loc:
            continue
        out.append({"name": rr.get("name"), "lat": float(loc["lat"]), "lng": float(loc["lng"]), "types": rr.get("types", [])})
    return out


def extract_city_from_geocode(geo_result: dict) -> str:
    comps = geo_result.get("address_components", []) or []
    city = ""
    for c in comps:
        types = c.get("types", [])
        if "locality" in types:
            city = c.get("long_name", "")
            break
    if not city:
        for c in comps:
            types = c.get("types", [])
            if "postal_town" in types or "administrative_area_level_2" in types:
                city = c.get("long_name", "")
                break
    return city or ""


# =========================
# MAPBOX STATIC (wie du’s nutzt)
# =========================
@st.cache_data(show_spinner=False)
def mapbox_static(style: str, center_lat: float, center_lng: float, zoom: float, width=1400, height=900, markers=None):
    if not MAPBOX_TOKEN:
        raise RuntimeError("MAPBOX_TOKEN fehlt.")
    overlay = ""
    if markers:
        parts = []
        for m in markers:
            label = (m.get("label") or "1").lower()[:1]  # Mapbox pin labels only 1 char
            color = (m.get("color") or "e00518").replace("#", "")
            parts.append(f"pin-s-{label}+{color}({m['lng']},{m['lat']})")
        overlay = ",".join(parts) + "/"

    url = f"https://api.mapbox.com/styles/v1/{style}/static/{overlay}{center_lng},{center_lat},{zoom},0/{width}x{height}"
    r = requests.get(url, params={"access_token": MAPBOX_TOKEN, "logo": "false", "attribution": "false"}, timeout=40)
    if r.status_code != 200 or not r.content:
        raise RuntimeError(f"Mapbox Static Fehler (HTTP {r.status_code}).")
    return r.content


# =========================
# OPENAI (wie app-4: OpenAI client)
# =========================
def openai_generate(system: str, user: str, max_chars: int):
    if not OPENAI_API_KEY:
        return ""

    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)
        resp = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=0.5,
        )
        txt = (resp.choices[0].message.content or "").strip()
        if len(txt) > max_chars:
            txt = txt[:max_chars].rsplit(" ", 1)[0].strip()
        return txt
    except Exception as e:
        st.warning(f"OpenAI Fehler: {e}")
        return ""


# =========================
# PPTX HELPERS (Template: nur ersetzen, nix verschieben)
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
    pic = slide.shapes.add_picture(io.BytesIO(img_bytes), left, top, width=width, height=height)
    if insert_at is not None:
        spTree = slide.shapes._spTree
        el = pic._element
        spTree.remove(el)
        spTree.insert(insert_at, el)
    return pic


def replace_picture_by_name(slide, shape_name, img_bytes):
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
    if not shape.has_text_frame:
        raise ValueError(f"Shape '{shape.name}' hat kein Textfeld.")
    tf = shape.text_frame

    base_font = None
    if tf.paragraphs and tf.paragraphs[0].runs:
        r0 = tf.paragraphs[0].runs[0]
        base_font = {
            "name": r0.font.name,
            "size": r0.font.size,
            "bold": r0.font.bold,
            "italic": r0.font.italic,
        }

    tf.clear()
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = (new_text or "").strip()

    if base_font:
        run.font.name = base_font["name"]
        run.font.size = base_font["size"]
        run.font.bold = base_font["bold"]
        run.font.italic = base_font["italic"]


def find_shape(slide, name):
    for sh in slide.shapes:
        if sh.name == name:
            return sh
    raise ValueError(f"Shape '{name}' nicht gefunden.")


def find_table(slide, name):
    sh = find_shape(slide, name)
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


def remove_slide_by_index(prs, idx):
    sldIdLst = prs.slides._sldIdLst
    slide_id = sldIdLst[idx].rId
    prs.part.drop_rel(slide_id)
    del sldIdLst[idx]


def duplicate_slide(prs, slide):
    new_slide = prs.slides.add_slide(slide.slide_layout)
    for shp in list(new_slide.shapes):
        _remove_shape(shp)
    for shp in slide.shapes:
        new_el = copy.deepcopy(shp._element)
        new_slide.shapes._spTree.insert_element_before(new_el, 'p:extLst')
    return new_slide


def move_last_slide_before_last(prs):
    sldIdLst = prs.slides._sldIdLst
    last = sldIdLst[-1]
    sldIdLst.remove(last)
    sldIdLst.insert(len(sldIdLst) - 1, last)


# =========================
# DEFAULT TABLES (wie vorher)
# =========================
def default_tables():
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


def compute_table_stats(df6: pd.DataFrame, df5: pd.DataFrame):
    all_nm_pa = 0.0
    all_area = 0.0

    for df in (df6, df5):
        for v in df.get("NM p.a.", []).tolist():
            all_nm_pa += parse_euro_to_float(v)
        for v in df.get("Mietfl.", []).tolist():
            all_area += parse_area_to_float(v)

    avg_nm_m2 = 0.0
    if all_area > 0:
        # grobe Näherung: Jahresnetto / Fläche / 12
        avg_nm_m2 = all_nm_pa / all_area / 12.0

    return {
        "sum_nm_pa": all_nm_pa,
        "sum_area": all_area,
        "avg_nm_m2": avg_nm_m2,
    }


# =========================
# AUTO-POI LOGIC (vollautomatisch)
# =========================
def uniq_by_name(pois):
    seen = set()
    out = []
    for p in pois:
        k = (p.get("name") or "").strip().lower()
        if not k or k in seen:
            continue
        seen.add(k)
        out.append(p)
    return out


def pick_nearest(origin_lat, origin_lng, pois, count, mode):
    pois = uniq_by_name(pois)
    dests = [(p["lat"], p["lng"]) for p in pois]
    dists = google_distance_matrix(origin_lat, origin_lng, dests, mode=mode)
    enriched = []
    for i, p in enumerate(pois):
        enriched.append({**p, "distance_m": dists[i] if i < len(dists) else None})
    enriched.sort(key=lambda x: (x["distance_m"] is None, x["distance_m"] if x["distance_m"] is not None else 10**12))
    return enriched[:count]


def build_macro_targets(city: str, origin_lat: float, origin_lng: float):
    # Stadtmitte / Hauptbahnhof / Flughafen: primär TextSearch, fallback Nearby
    center = google_places_textsearch(f"{city} Stadtmitte", 3)
    if not center:
        center = google_places_textsearch(f"{city} Zentrum", 3)

    hbf = google_places_textsearch(f"{city} Hauptbahnhof", 3)
    airport = google_places_textsearch(f"Flughafen {city}", 3)

    if not hbf:
        hbf = google_places_nearby(origin_lat, origin_lng, "train_station", 40000, 5)
    if not airport:
        airport = google_places_nearby(origin_lat, origin_lng, "airport", 100000, 5)

    # pick nearest of each group
    center_pick = pick_nearest(origin_lat, origin_lng, center, 1, mode="driving")
    hbf_pick = pick_nearest(origin_lat, origin_lng, hbf, 1, mode="driving")
    airport_pick = pick_nearest(origin_lat, origin_lng, airport, 1, mode="driving")

    return {
        "center": center_pick[0] if center_pick else None,
        "hbf": hbf_pick[0] if hbf_pick else None,
        "airport": airport_pick[0] if airport_pick else None,
    }


def build_micro_targets(origin_lat: float, origin_lng: float):
    # ÖPNV 2: mix aus subway/bus/train/transit
    opnv = []
    for t, rad, mx in [
        ("transit_station", 5000, 6),
        ("subway_station", 7000, 6),
        ("bus_station", 4000, 6),
        ("train_station", 7000, 6),
    ]:
        opnv += google_places_nearby(origin_lat, origin_lng, t, rad, mx)

    nah = google_places_nearby(origin_lat, origin_lng, "supermarket", 2500, 8)

    unis = google_places_nearby(origin_lat, origin_lng, "university", 15000, 8)

    highlights = []
    for t, rad, mx in [
        ("tourist_attraction", 15000, 8),
        ("museum", 15000, 6),
        ("park", 12000, 6),
    ]:
        highlights += google_places_nearby(origin_lat, origin_lng, t, rad, mx)

    opnv_pick = pick_nearest(origin_lat, origin_lng, opnv, 2, mode="walking")
    nah_pick = pick_nearest(origin_lat, origin_lng, nah, 1, mode="walking")
    uni_pick = pick_nearest(origin_lat, origin_lng, unis, 3, mode="driving")
    hi_pick = pick_nearest(origin_lat, origin_lng, highlights, 2, mode="driving")

    return {
        "opnv": opnv_pick,
        "nah": nah_pick,
        "uni": uni_pick,
        "hi": hi_pick,
    }


def micro_textblock(address_one_line: str, micro_targets: dict):
    lines = []
    lines.append(f"1   Projektstandort / {address_one_line}")
    lines.append("")
    lines.append("2 ÖPNV\t\t\t\tEntfernung")
    for p in micro_targets.get("opnv", []):
        lines.append(f"    {one_line(p.get('name'))}\t\t\t{format_km_from_m(p.get('distance_m'))}")
    lines.append("")
    lines.append("   Nahversorgung")
    for p in micro_targets.get("nah", []):
        lines.append(f"    {one_line(p.get('name'))}\t\t\t{format_km_from_m(p.get('distance_m'))}")
    lines.append("")
    lines.append("3 Universitäten (Uni) und Hochschule (HS)")
    for p in micro_targets.get("uni", []):
        lines.append(f"    {one_line(p.get('name'))}\t\t\t{format_km_from_m(p.get('distance_m'))}")
    lines.append("")
    lines.append("4 Highlights")
    for p in micro_targets.get("hi", []):
        lines.append(f"    {one_line(p.get('name'))}\t\t\t{format_km_from_m(p.get('distance_m'))}")
    return "\n".join(lines)


def macro_dist_lines(city: str, macro_targets: dict):
    # Format wie in der Template (Textfeld 18) – 3 Zeilen
    out = []
    c = macro_targets.get("center")
    h = macro_targets.get("hbf")
    a = macro_targets.get("airport")

    if c:
        out.append(f"      {one_line(c.get('name'))}\t\t\t{format_km_from_m(c.get('distance_m'))}")
    else:
        out.append(f"      {city} Mitte\t\t\t")

    if h:
        out.append(f"      {one_line(h.get('name'))}\t\t\t{format_km_from_m(h.get('distance_m'))}")
    else:
        out.append(f"      {city} Hauptbahnhof\t\t\t")

    if a:
        out.append(f"      {one_line(a.get('name'))}\t\t\t{format_km_from_m(a.get('distance_m'))}")
    else:
        out.append(f"      Flughafen\t\t\t")

    return "\n".join(out)


# =========================
# UI: MINIMAL INPUT
# =========================
st.title("Exposé – minimaler Input (KI + Distanzen + Karten automatisch)")

missing = []
if not OPENAI_API_KEY:
    missing.append("OPENAI_API_KEY")
if not GOOGLE_MAPS_API_KEY:
    missing.append("GOOGLE_MAPS_API_KEY")
if not MAPBOX_API_KEY:
    missing.append("MAPBOX_API_KEY")

if missing:
    st.error("Fehlende Keys: " + ", ".join(missing))

colA, colB = st.columns([1, 1])
with colA:
    obj_title = st.text_input("Titel", value="Bürogebäude (Neubau)")
    obj_address = st.text_area("Adresse", value="Am Borsigturm 74\n13507 Berlin Tegel", height=90)

with colB:
    cover_img = st.file_uploader("Deckblatt-Bild (Seite 1 – Grafik 3)", type=["png", "jpg", "jpeg", "webp"])

st.divider()

# Page 2 images
st.subheader("Bilder (Upload) – Rest automatisch")
p2c1, p2c2 = st.columns(2)
with p2c1:
    p2_img_1 = st.file_uploader("Seite 2 Bild links (Picture 2)", type=["png", "jpg", "jpeg", "webp"], key="p2l")
with p2c2:
    p2_img_2 = st.file_uploader("Seite 2 Bild rechts (Grafik 100)", type=["png", "jpg", "jpeg", "webp"], key="p2r")

# Page 3 image
p3_img = st.file_uploader("Seite 3 Bild (Grafik 7)", type=["png", "jpg", "jpeg", "webp"], key="p3")

# Page 5 images
p5c1, p5c2 = st.columns(2)
with p5c1:
    p5_img_1 = st.file_uploader("Seite 5 Bild (Picture 4)", type=["png", "jpg", "jpeg", "webp"], key="p5l")
with p5c2:
    p5_img_2 = st.file_uploader("Seite 5 Bild (Picture 10)", type=["png", "jpg", "jpeg", "webp"], key="p5r")

# Page 8 env
st.subheader("Seite 8 – Umgebung (optional)")
env_cols = st.columns(5)
env_uploads = []
for i in range(5):
    with env_cols[i]:
        env_uploads.append(st.file_uploader(f"Bild {i+1}", type=["png", "jpg", "jpeg", "webp"], key=f"env{i}"))

# Page 9 visualization
st.subheader("Seite 9 – Visualisierungen (optional)")
v1, v2 = st.columns(2)
with v1:
    vis_1 = st.file_uploader("Bild 1 (Grafik 12)", type=["png", "jpg", "jpeg", "webp"], key="vis1")
with v2:
    vis_2 = st.file_uploader("Bild 2 (Grafik 11)", type=["png", "jpg", "jpeg", "webp"], key="vis2")

# Floorplans
st.subheader("Grundrisse (Seiten dynamisch)")
floor_imgs = st.file_uploader("Grundriss-Bilder (mehrfach)", type=["png", "jpg", "jpeg", "webp"], accept_multiple_files=True)

st.divider()

# Tables
st.subheader("Seite 3 – Tabellen (du gibst nur Zahlen/Zeilen ein, Rest berechnet)")
if "t6" not in st.session_state:
    t6, t5 = default_tables()
    st.session_state["t6"] = t6
    st.session_state["t5"] = t5

t6_edit = st.data_editor(st.session_state["t6"], use_container_width=True, num_rows="fixed")
t5_edit = st.data_editor(st.session_state["t5"], use_container_width=True, num_rows="fixed")

st.session_state["t6"] = t6_edit
st.session_state["t5"] = t5_edit

stats = compute_table_stats(t6_edit, t5_edit)
st.info(
    f"Auto-Summe: **{stats['sum_area']:,.0f} m²**, **{format_euro(stats['sum_nm_pa'])}**, "
    f"Ø **{stats['avg_nm_m2']:.2f} €/m²** (heuristisch)."
)

# Optional: Preview generated texts
with st.expander("KI-Text Vorschau (automatisch generiert, optional ansehen)"):
    st.write("Die Texte werden beim Export automatisch aus Titel, Adresse und Tabellenkennzahlen generiert.")


# =========================
# BUILD PPTX
# =========================
def build_all_auto(obj_title: str, obj_address: str, stats: dict):
    # Geocode once
    lat, lng, geo = google_geocode(obj_address.replace("\n", ", "))
    city = extract_city_from_geocode(geo) or ""

    # Macro targets (center/hbf/airport)
    macro_targets = build_macro_targets(city or "Stadt", lat, lng)
    macro_dists_text = macro_dist_lines(city or "Stadt", macro_targets)

    # Micro targets (opnv/nah/uni/hi)
    micro_targets = build_micro_targets(lat, lng)
    micro_dists_text = micro_textblock(one_line(obj_address), micro_targets)

    # Maps (Mapbox)
    macro_markers = [{"lat": lat, "lng": lng, "label": "1", "color": "e00518"}]
    # label 2/3/4 for center/hbf/airport if available
    if macro_targets.get("center"):
        macro_markers.append({"lat": macro_targets["center"]["lat"], "lng": macro_targets["center"]["lng"], "label": "2", "color": "111111"})
    if macro_targets.get("hbf"):
        macro_markers.append({"lat": macro_targets["hbf"]["lat"], "lng": macro_targets["hbf"]["lng"], "label": "3", "color": "111111"})
    if macro_targets.get("airport"):
        macro_markers.append({"lat": macro_targets["airport"]["lat"], "lng": macro_targets["airport"]["lng"], "label": "4", "color": "111111"})

    macro_map = mapbox_static(MAPBOX_STYLE_MAP, lat, lng, zoom=10.5, width=1400, height=900, markers=macro_markers)

    micro_markers = [{"lat": lat, "lng": lng, "label": "1", "color": "e00518"}]
    # add up to 9 more markers (a..)
    lab = "2"
    for group in ["opnv", "nah", "uni", "hi"]:
        for p in micro_targets.get(group, []):
            micro_markers.append({"lat": p["lat"], "lng": p["lng"], "label": lab, "color": "111111"})
            # next label char
            lab = chr(ord(lab) + 1) if lab.isalpha() else str(int(lab) + 1)
            if len(micro_markers) >= 10:
                break
        if len(micro_markers) >= 10:
            break

    micro_map = mapbox_static(MAPBOX_STYLE_MAP, lat, lng, zoom=13.2, width=1400, height=900, markers=micro_markers)

    # Slide 7 "Flurkarte" + Luftbild (Mapbox)
    flur_img = mapbox_static(MAPBOX_STYLE_MAP, lat, lng, zoom=17.0, width=1200, height=900, markers=[{"lat": lat, "lng": lng, "label": "1", "color": "e00518"}])
    luft_img = mapbox_static(MAPBOX_STYLE_SAT, lat, lng, zoom=17.0, width=1200, height=900, markers=[{"lat": lat, "lng": lng, "label": "1", "color": "e00518"}])

    # AI texts
    sys = "Du schreibst professionelle Exposé-Texte auf Deutsch. Präzise, bankfähig, keine Bulletpoints, keine Übertreibungen."
    facts = (
        f"Titel: {obj_title}\n"
        f"Adresse: {one_line(obj_address)}\n"
        f"Gesamtmietfläche (Summe): {stats['sum_area']:.0f} m²\n"
        f"Jahresnettomiete (Summe): {format_euro(stats['sum_nm_pa'])}\n"
        f"Ø Nettomiete (heuristisch): {stats['avg_nm_m2']:.2f} €/m²\n"
        f"Stadt: {city}\n"
    )

    p2_user = (
        "Schreibe eine Vorhabensbeschreibung (1–2 Absätze). "
        "Sie muss in ein Textfeld passen (kurz, aber hochwertig). "
        "Keine Überschrift, keine Bulletpoints.\n\n"
        + facts
    )
    p4_user = (
        "Schreibe einen Makrolage-Text (1 Absatz). "
        "Er muss in ein Textfeld passen. Keine Bulletpoints.\n\n"
        + facts
    )
    p5_user = (
        "Schreibe einen Mikrolage-Text (1 Absatz). "
        "Er muss in ein Textfeld passen. Keine Bulletpoints.\n\n"
        + facts
    )

    p2_text = openai_generate(sys, p2_user, max_chars=1300)
    p4_text = openai_generate(sys, p4_user, max_chars=1400)
    p5_text = openai_generate(sys, p5_user, max_chars=1400)

    return {
        "lat": lat, "lng": lng, "city": city,
        "p2_text": p2_text,
        "p4_text": p4_text,
        "p5_text": p5_text,
        "macro_dists_text": macro_dists_text,
        "micro_dists_text": micro_dists_text,
        "macro_map": macro_map,
        "micro_map": micro_map,
        "flur_img": flur_img,
        "luft_img": luft_img,
    }


def build_pptx_bytes():
    prs = Presentation(TEMPLATE_PATH)

    # slides
    s1 = prs.slides[0]
    s2 = prs.slides[1]
    s3 = prs.slides[2]
    s4 = prs.slides[3]
    s5 = prs.slides[4]
    s6 = prs.slides[5]
    s7 = prs.slides[6]
    s8 = prs.slides[7]
    s9 = prs.slides[8]
    # floor slides original: indices 9..12
    last_slide = prs.slides[13]  # remains unchanged

    # auto compute
    auto = build_all_auto(obj_title, obj_address, stats)

    # --- Slide 1 ---
    set_text_keep_style(find_shape(s1, "Textfeld 21"), obj_title)
    set_text_keep_style(find_shape(s1, "Textfeld 22"), obj_address)

    if cover_img is not None:
        replace_picture_by_name(s1, "Grafik 3", cover_img.read())

    # --- Slide 2 ---
    if p2_img_1 is not None:
        replace_picture_by_name(s2, "Picture 2", p2_img_1.read())
    if p2_img_2 is not None:
        replace_picture_by_name(s2, "Grafik 100", p2_img_2.read())
    if auto["p2_text"]:
        set_text_keep_style(find_shape(s2, "Textfeld 3"), auto["p2_text"])

    # --- Slide 3 (tables + pic) ---
    if p3_img is not None:
        replace_picture_by_name(s3, "Grafik 7", p3_img.read())

    t4 = find_table(s3, "Tabelle 4")
    # Template expects those two cells; we keep default labels and only set values if you want.
    # Du kannst hier später noch weitere Eingaben ergänzen.
    set_table_cell(t4, 0, 1, f"{stats['sum_area']:,.0f}".replace(",", ".") + " m²" if stats["sum_area"] else "")
    set_table_cell(t4, 1, 1, f"{stats['sum_area']:,.0f}".replace(",", ".") + " m²" if stats["sum_area"] else "")

    t6 = find_table(s3, "Tabelle 6")
    for i in range(min(7, len(t6_edit))):
        row = t6_edit.iloc[i].tolist()
        for c in range(8):
            set_table_cell(t6, i + 1, c, row[c] if c < len(row) else "")

    t5 = find_table(s3, "Tabelle 5")
    for i in range(min(3, len(t5_edit))):
        row = t5_edit.iloc[i].tolist()
        for c in range(8):
            set_table_cell(t5, i, c, row[c] if c < len(row) else "")

    # Sum row on template: row 4
    set_table_cell(t5, 4, 0, "Summe")
    set_table_cell(t5, 4, 1, f"{stats['sum_area']:,.0f}".replace(",", ".") + " m²" if stats["sum_area"] else "")
    set_table_cell(t5, 4, 6, f"{stats['avg_nm_m2']:.2f}".replace(".", ",") + " € / m²" if stats["avg_nm_m2"] else "")
    set_table_cell(t5, 4, 7, format_euro(stats["sum_nm_pa"]) if stats["sum_nm_pa"] else "")

    # --- Slide 4 (macro) ---
    if auto["p4_text"]:
        set_text_keep_style(find_shape(s4, "Textfeld 9"), auto["p4_text"])
    set_text_keep_style(find_shape(s4, "Textfeld 18"), auto["macro_dists_text"])
    replace_picture_by_name(s4, "Grafik 12", auto["macro_map"])

    # --- Slide 5 (micro) ---
    if auto["p5_text"]:
        set_text_keep_style(find_shape(s5, "Textfeld 5"), auto["p5_text"])
    if p5_img_1 is not None:
        replace_picture_by_name(s5, "Picture 4", p5_img_1.read())
    if p5_img_2 is not None:
        replace_picture_by_name(s5, "Picture 10", p5_img_2.read())

    # --- Slide 6 (micro distances + map) ---
    set_text_keep_style(find_shape(s6, "Textfeld 6"), auto["micro_dists_text"])
    replace_picture_by_name(s6, "Grafik 4", auto["micro_map"])

    # --- Slide 7 (flur + luft, auto) ---
    replace_picture_by_name(s7, "Grafik 4", auto["flur_img"])
    replace_picture_by_name(s7, "Grafik 5", auto["luft_img"])

    # --- Slide 8 env pics ---
    env_map = ["Grafik 9", "Grafik 10", "Grafik 11", "Grafik 17", "Grafik 8"]
    for name, up in zip(env_map, env_uploads):
        if up is not None:
            replace_picture_by_name(s8, name, up.read())

    # --- Slide 9 vis pics ---
    vis_map = [("Grafik 12", vis_1), ("Grafik 11", vis_2)]
    for name, up in vis_map:
        if up is not None:
            replace_picture_by_name(s9, name, up.read())

    # --- Floorplans dynamic (insert before last slide) ---
    base_floor = prs.slides[9]  # slide 10 template
    # Remove original slides 10-13 (indices 9..12) from back to front
    for idx in [12, 11, 10, 9]:
        remove_slide_by_index(prs, idx)

    # Add new floorplan slides
    if floor_imgs:
        for i, f in enumerate(floor_imgs):
            ns = duplicate_slide(prs, base_floor)
            move_last_slide_before_last(prs)

            # title (Textfeld 2 on floor slides)
            try:
                title_sh = find_shape(ns, "Textfeld 2")
                set_text_keep_style(title_sh, f"Grundriss – {i+1}")
            except:
                pass

            # picture name differs (Grafik 8 or Grafik 9)
            pic_name = None
            for sh in ns.shapes:
                if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                    pic_name = sh.name
                    break
            if pic_name:
                replace_picture_by_name(ns, pic_name, f.read())

    # last slide stays unchanged automatically

    out = io.BytesIO()
    prs.save(out)
    out.seek(0)
    return out.getvalue()


# =========================
# EXPORT
# =========================
st.divider()
filename = st.text_input("Dateiname", value="Expose_export.pptx")

if st.button("PPTX erstellen", type="primary", use_container_width=True):
    try:
        pptx_bytes = build_pptx_bytes()
        st.success("Export fertig.")
        st.download_button(
            "Download PPTX",
            data=pptx_bytes,
            file_name=filename,
            mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
            use_container_width=True,
        )
    except Exception as e:
        st.error(f"Erstellung fehlgeschlagen: {e}")
