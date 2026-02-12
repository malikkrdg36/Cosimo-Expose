import io
import os
import re
import copy
import math
import requests
import streamlit as st
import pandas as pd

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE, MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import MSO_AUTO_SIZE, PP_ALIGN
from pptx.dml.color import RGBColor


# =========================
# CONFIG
# =========================
TEMPLATE_PATH = os.getenv("PPTX_TEMPLATE_PATH", "template_nr2.pptx")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "") or st.secrets.get("OPENAI_API_KEY", "")
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "") or st.secrets.get("GOOGLE_MAPS_API_KEY", "")

def get_mapbox_key():
    for k in ("MAPBOX_API_KEY", "MAPBOX_ACCESS_TOKEN", "MAPBOX_TOKEN"):
        v = os.getenv(k, "")
        if v:
            return v
    return (
        st.secrets.get("MAPBOX_API_KEY", "")
        or st.secrets.get("MAPBOX_ACCESS_TOKEN", "")
        or st.secrets.get("MAPBOX_TOKEN", "")
        or ""
    )

MAPBOX_API_KEY = get_mapbox_key()

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

MAPBOX_STYLE_MAP = "mapbox/streets-v12"
MAPBOX_STYLE_SAT = "mapbox/satellite-streets-v12"

st.set_page_config(page_title="Cosimo Exposé Studio – Template exakt", layout="wide")


# =========================
# BASIC FORMAT HELPERS
# =========================
def one_line(s: str):
    return re.sub(r"\s+", " ", (s or "").strip())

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

def clamp(n, a, b):
    return max(a, min(b, n))
# =========================
# FONT / TEXT NORMALIZATION (Calibri everywhere)
# =========================
def _iter_shape_tree(shape):
    # yield shape and nested shapes (groups)
    yield shape
    if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
        for s in shape.shapes:
            yield from _iter_shape_tree(s)

def apply_font_to_shape(shape, font_name: str = "Calibri", *, bold=None):
    # Text frames
    if getattr(shape, "has_text_frame", False):
        tf = shape.text_frame
        for p in tf.paragraphs:
            for r in p.runs:
                if font_name:
                    r.font.name = font_name
                if bold is not None:
                    r.font.bold = bool(bold)

    # Tables
    if getattr(shape, "has_table", False):
        tbl = shape.table
        for row in tbl.rows:
            for cell in row.cells:
                for p in cell.text_frame.paragraphs:
                    for r in p.runs:
                        if font_name:
                            r.font.name = font_name
                        if bold is not None:
                            r.font.bold = bool(bold)

def apply_calibri_everywhere(prs: Presentation):
    for slide in prs.slides:
        for sh in slide.shapes:
            for s in _iter_shape_tree(sh):
                apply_font_to_shape(s, "Calibri")

def force_shape_bold(shape, is_bold: bool):
    apply_font_to_shape(shape, font_name="Calibri", bold=is_bold)




# =========================
# GOOGLE APIs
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

def extract_city_from_geocode(geo_result: dict) -> str:
    comps = geo_result.get("address_components", []) or []
    for c in comps:
        if "locality" in (c.get("types") or []):
            return c.get("long_name", "") or ""
    for c in comps:
        t = c.get("types") or []
        if "postal_town" in t or "administrative_area_level_2" in t:
            return c.get("long_name", "") or ""
    return ""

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
        out.append({"name": rr.get("name"), "lat": float(loc["lat"]), "lng": float(loc["lng"])})
    return out

@st.cache_data(show_spinner=False)
def google_places_nearby(lat: float, lng: float, place_type: str, radius: int, max_results: int):
    if not GOOGLE_MAPS_API_KEY:
        raise RuntimeError("GOOGLE_MAPS_API_KEY fehlt.")
    url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
    data = gmaps_get(
        url,
        {"location": f"{lat},{lng}", "radius": radius, "type": place_type, "language": "de", "key": GOOGLE_MAPS_API_KEY},
    )
    if data.get("status") not in ("OK", "ZERO_RESULTS"):
        return []
    out = []
    for rr in data.get("results", [])[:max_results]:
        loc = (rr.get("geometry") or {}).get("location") or {}
        if "lat" not in loc or "lng" not in loc:
            continue
        out.append({"name": rr.get("name"), "lat": float(loc["lat"]), "lng": float(loc["lng"])})
    return out

@st.cache_data(show_spinner=False)
def google_distance_matrix(origin_lat, origin_lng, dests_latlng, mode="driving"):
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


# =========================
# MAPBOX STATIC (robust)
# =========================
@st.cache_data(show_spinner=False)
def mapbox_static(style: str, center_lat: float, center_lng: float, zoom: float, width=1200, height=800, markers=None):
    if not MAPBOX_API_KEY:
        raise RuntimeError("MAPBOX_API_KEY fehlt.")

    max_dim = 1280
    w, h = int(width), int(height)
    if w > max_dim or h > max_dim:
        scale = min(max_dim / w, max_dim / h)
        w = max(1, int(w * scale))
        h = max(1, int(h * scale))

    def build_overlay(mks):
        if not mks:
            return ""
        parts = []
        for m in mks:
            label = str(m.get("label", "1")).lower()[:1]
            if not re.match(r"^[a-z0-9]$", label):
                label = "1"
            color = (m.get("color") or "e00518").replace("#", "")
            parts.append(f"pin-s-{label}+{color}({m['lng']},{m['lat']})")
        return ",".join(parts) + "/"

    overlay = build_overlay(markers)
    url = f"https://api.mapbox.com/styles/v1/{style}/static/{overlay}{center_lng},{center_lat},{zoom},0/{w}x{h}"

    r = requests.get(url, params={"access_token": MAPBOX_API_KEY, "logo": "false", "attribution": "false"}, timeout=40)
    if r.status_code == 200 and r.content:
        return r.content

    # Retry smaller
    w2, h2 = min(w, 1024), min(h, 1024)
    url2 = f"https://api.mapbox.com/styles/v1/{style}/static/{overlay}{center_lng},{center_lat},{zoom},0/{w2}x{h2}"
    r2 = requests.get(url2, params={"access_token": MAPBOX_API_KEY, "logo": "false", "attribution": "false"}, timeout=40)
    if r2.status_code == 200 and r2.content:
        return r2.content

    # Retry without markers
    url3 = f"https://api.mapbox.com/styles/v1/{style}/static/{center_lng},{center_lat},{zoom},0/{w2}x{h2}"
    r3 = requests.get(url3, params={"access_token": MAPBOX_API_KEY, "logo": "false", "attribution": "false"}, timeout=40)
    if r3.status_code == 200 and r3.content:
        return r3.content

    raise RuntimeError(f"Mapbox Static Fehler (HTTP {r.status_code}).")

@st.cache_data(show_spinner=False)
def mapbox_static_cached(style: str, center_lat: float, center_lng: float, zoom: float, width: int, height: int, markers_json: str):
    markers = None
    if markers_json:
        try:
            import json as _json
            markers = _json.loads(markers_json)
        except Exception:
            markers = None
    return mapbox_static(style, center_lat, center_lng, zoom=zoom, width=width, height=height, markers=markers)


# =========================
# OPENAI (length-matched)
# =========================
def openai_generate(system: str, user: str):
    if not OPENAI_API_KEY:
        return ""
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)
        resp = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            temperature=0.55,
        )
        return (resp.choices[0].message.content or "").strip()
    except Exception as e:
        st.warning(f"OpenAI Fehler: {e}")
        return ""


# =========================
# PPTX HELPERS (preserve style)
# =========================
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

def get_text_length(shape):
    if not shape.has_text_frame:
        return 0
    return len((shape.text_frame.text or "").strip())

def _first_run(shape):
    tf = shape.text_frame
    for p in tf.paragraphs:
        if p.runs:
            return p, p.runs[0]
    # create run if missing
    p = tf.paragraphs[0]
    r = p.add_run()
    return p, r

def replace_text_preserve(shape, text: str):
    """Replace text without nuking formatting: keep paragraph + run formatting."""
    if not shape.has_text_frame:
        return
    tf = shape.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE

    p0, r0 = _first_run(shape)

    # keep alignment from existing paragraph
    align = p0.alignment

    # Clear all runs text (preserve rPr)
    for p in tf.paragraphs:
        for r in p.runs:
            r.text = ""
    # If there are multiple paragraphs, keep first and blank others
    # Put new text into first run
    p0.alignment = align
    r0.text = (text or "").strip()

def _first_run_cell(cell):
    tf = cell.text_frame
    for p in tf.paragraphs:
        if p.runs:
            return p, p.runs[0]
    p = tf.paragraphs[0]
    r = p.add_run()
    return p, r

def set_cell_text_preserve(cell, text: str):
    """Preserve cell formatting (font size/color) and avoid overflow."""
    tf = cell.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE

    p0, r0 = _first_run_cell(cell)
    align = p0.alignment

    # capture font (size especially)
    f = r0.font
    base_size = f.size

    # blank all texts
    for p in tf.paragraphs:
        for r in p.runs:
            r.text = ""
    p0.alignment = align
    r0.text = str(text).strip()

    # keep original size explicitly (important in tables!)
    if base_size is not None:
        r0.font.size = base_size

    # tiny fallback: if extremely long, reduce size a bit
    if base_size is not None:
        s = str(text)
        if len(s) > 28:
            r0.font.size = int(base_size * 0.92)
        if len(s) > 40:
            r0.font.size = int(base_size * 0.85)

def duplicate_slide(prs, slide):
    new_slide = prs.slides.add_slide(slide.slide_layout)
    for shp in list(new_slide.shapes):
        _remove_shape(shp)
    for shp in slide.shapes:
        new_el = copy.deepcopy(shp._element)
        new_slide.shapes._spTree.insert_element_before(new_el, 'p:extLst')
    return new_slide

def remove_slide_by_index(prs, idx):
    sldIdLst = prs.slides._sldIdLst
    slide_id = sldIdLst[idx].rId
    prs.part.drop_rel(slide_id)
    del sldIdLst[idx]

def move_last_slide_before_last(prs):
    sldIdLst = prs.slides._sldIdLst
    last = sldIdLst[-1]
    sldIdLst.remove(last)
    sldIdLst.insert(len(sldIdLst) - 1, last)


# =========================
# LABEL OVERLAYS (requested)
# =========================
def add_label_overlay(slide, picture_shape_name: str, label_text: str):
    pic = None
    for sh in slide.shapes:
        if sh.name == picture_shape_name and sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
            pic = sh
            break
    if pic is None:
        return

    pad_x = int(pic.width * 0.03)
    pad_y = int(pic.height * 0.04)
    box_w = int(pic.width * 0.46)
    box_h = int(pic.height * 0.12)

    left = pic.left + pad_x
    top = pic.top + pad_y

    box = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, left, top, box_w, box_h)
    box.fill.solid()
    # dark grey (looks like CI better than pure black)
    box.fill.fore_color.rgb = RGBColor(35, 35, 35)
    box.line.fill.background()

    tf = box.text_frame
    tf.clear()
    tf.word_wrap = False
    tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    run = p.add_run()
    run.text = label_text
    run.font.bold = True
    run.font.color.rgb = RGBColor(255, 255, 255)


# =========================
# TABLE DEFAULTS
# =========================
def default_table6():
    rows = [
        ["Gesch", "Einheit", "Mietfl.", "Mieter", "Mietbeginn", "Laufzeit", "NM/m²", "NM p.a."],
        ["EG", "GE 0.1", "1.222 m²", "Bosch AG", "01.03.2026", "10 Jahre", "19,40 € / m²", "284.482 €"],
        ["1.OG", "GE 1.1", "1.141 m²", "Bosch AG", "01.03.2026", "10 Jahre", "18,50 € / m²", "253.253 €"],
        ["2.OG", "GE 2.1", "881 m²", "Bosch AG", "01.03.2026", "10 Jahre", "18,50 € / m²", "195.571 €"],
        ["3.OG", "GE 3.1", "838 m²", "Bosch AG", "01.03.2026", "10 Jahre", "18,50 € / m²", "185.954 €"],
        ["EG", "GE 0.3", "1.220 m²", "Cosimo Group", "01.03.2026", "10 Jahre", "17,90 € / m²", "262.056 €"],
        ["1.OG", "GE 1.2", "1.342 m²", "Cosimo Group", "01.03.2026", "10 Jahre", "18,50 € / m²", "297.826 €"],
        ["2.OG", "GE 2.2", "930 m²", "Cosimo Group", "01.03.2026", "10 Jahre", "18,50 € / m2", "206.433 €"],
    ]
    return pd.DataFrame(rows)

def default_table5():
    rows = [
        ["3.OG", "GE 3.2", "929 m²", "Cosimo Group", "01.03.2026", "10 Jahre", "18,50 € / m²", "206.300 €"],
        ["UG", "TG", "26 ST", "Bosch GmbH", "01.03.2026", "10 Jahre", "80,00 € / ST", "24.960 €"],
        ["UG", "TG", "24 ST", "Cosimo GmbH", "01.03.2026", "10 Jahre", "80,00 € / ST", "23.040 €"],
        ["", "", "", "", "", "", "", ""],
    ]
    return pd.DataFrame(rows)

def compute_table_stats(df6: pd.DataFrame, df5: pd.DataFrame):
    all_nm_pa = 0.0
    all_area = 0.0
    # column indices: Mietfl. = 2, NM p.a. = 7
    for df in (df6.iloc[1:], df5):  # in df6 row0 is header
        for v in df.iloc[:, 7].tolist():
            all_nm_pa += parse_euro_to_float(v)
        for v in df.iloc[:, 2].tolist():
            all_area += parse_area_to_float(v)
    avg_nm_m2 = 0.0
    if all_area > 0:
        avg_nm_m2 = all_nm_pa / all_area / 12.0
    return {"sum_nm_pa": all_nm_pa, "sum_area": all_area, "avg_nm_m2": avg_nm_m2}


# =========================
# AUTO POI LOGIC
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
    center = google_places_textsearch(f"{city} Stadtmitte", 6) or google_places_textsearch(f"{city} Zentrum", 6)
    hbf = google_places_textsearch(f"{city} Hauptbahnhof", 6) or google_places_nearby(origin_lat, origin_lng, "train_station", 40000, 10)
    airport = google_places_textsearch(f"Flughafen {city}", 6) or google_places_nearby(origin_lat, origin_lng, "airport", 100000, 10)

    center_pick = pick_nearest(origin_lat, origin_lng, center, 1, mode="driving")
    hbf_pick = pick_nearest(origin_lat, origin_lng, hbf, 1, mode="driving")
    airport_pick = pick_nearest(origin_lat, origin_lng, airport, 1, mode="driving")

    return {"center": center_pick[0] if center_pick else None,
            "hbf": hbf_pick[0] if hbf_pick else None,
            "airport": airport_pick[0] if airport_pick else None}

def build_micro_targets(origin_lat: float, origin_lng: float):
    opnv = []
    for t, rad, mx in [
        ("transit_station", 5000, 12),
        ("subway_station", 7000, 12),
        ("bus_station", 4000, 12),
        ("train_station", 7000, 12),
    ]:
        opnv += google_places_nearby(origin_lat, origin_lng, t, rad, mx)

    nah = google_places_nearby(origin_lat, origin_lng, "supermarket", 2500, 12)
    unis = google_places_nearby(origin_lat, origin_lng, "university", 15000, 12)

    highlights = []
    for t, rad, mx in [("tourist_attraction", 15000, 12), ("museum", 15000, 12), ("park", 12000, 12)]:
        highlights += google_places_nearby(origin_lat, origin_lng, t, rad, mx)

    return {
        "opnv": pick_nearest(origin_lat, origin_lng, opnv, 2, mode="walking"),
        "nah": pick_nearest(origin_lat, origin_lng, nah, 1, mode="walking"),
        "uni": pick_nearest(origin_lat, origin_lng, unis, 3, mode="driving"),
        "hi": pick_nearest(origin_lat, origin_lng, highlights, 2, mode="driving"),
    }

def macro_dist_text(city: str, macro_targets: dict):
    c = macro_targets.get("center")
    h = macro_targets.get("hbf")
    a = macro_targets.get("airport")

    # IMPORTANT: 3. Standort = nächster Flughafen
    center_name = (c.get("name") if c else (city + " Mitte"))
    hbf_name = (h.get("name") if h else (city + " Hauptbahnhof"))
    if a and a.get("name"):
        airport_name = f"Nächster Flughafen ({a.get('name')})"
    else:
        airport_name = "Nächster Flughafen"

    lines = []
    # Use a single tab -> relies on tab stops from the PPTX template
    lines.append(f"{center_name}\t{format_km_from_m(c.get('distance_m')) if c else ''}")
    lines.append(f"{hbf_name}\t{format_km_from_m(h.get('distance_m')) if h else ''}")
    lines.append(f"{airport_name}\t{format_km_from_m(a.get('distance_m')) if a else ''}")
    return "\n".join(lines)
def micro_textblock(address_one_line: str, micro_targets: dict):
    # Layout requirement: everything under each other; distance aligned to the right.
    # We output name + \t + distance and rely on the tab stops that are already defined in the PPTX template.
    lines = []
    lines.append(f"1   Projektstandort / {address_one_line}")
    lines.append("")
    lines.append("2 ÖPNV\tEntfernung")
    for p in micro_targets.get("opnv", []):
        lines.append(f"{one_line(p.get('name'))}\t{format_km_from_m(p.get('distance_m'))}")
    lines.append("")
    lines.append("Nahversorgung\tEntfernung")
    for p in micro_targets.get("nah", []):
        lines.append(f"{one_line(p.get('name'))}\t{format_km_from_m(p.get('distance_m'))}")
    lines.append("")
    lines.append("3 Universitäten (Uni) und Hochschule (HS)\tEntfernung")
    for p in micro_targets.get("uni", []):
        lines.append(f"{one_line(p.get('name'))}\t{format_km_from_m(p.get('distance_m'))}")
    lines.append("")
    lines.append("4 Highlights\tEntfernung")
    for p in micro_targets.get("hi", []):
        lines.append(f"{one_line(p.get('name'))}\t{format_km_from_m(p.get('distance_m'))}")
    return "\n".join(lines)



# =========================
# UI (minimal input)
# =========================
st.title("Exposé – Template exakt (Farben/Fonts bleiben wie in PPT)")

missing = []
if not OPENAI_API_KEY:
    missing.append("OPENAI_API_KEY")
if not GOOGLE_MAPS_API_KEY:
    missing.append("GOOGLE_MAPS_API_KEY")
if not MAPBOX_API_KEY:
    missing.append("MAPBOX_API_KEY")
if missing:
    st.error("Fehlende Keys: " + ", ".join(missing))

c1, c2 = st.columns([1, 1])
with c1:
    obj_title = st.text_input("Titel", value="Bürogebäude (Neubau)")
    obj_address = st.text_area("Adresse", value="Am Borsigturm 74\n13507 Berlin Tegel", height=90)
with c2:
    cover_img = st.file_uploader("Deckblatt-Bild (Seite 1 – Grafik 3)", type=["png", "jpg", "jpeg", "webp"])

st.subheader("Mapbox Luftbilder – Zoom & Vorschau (Localhost)")
with st.expander("Vorschau anzeigen und Zoom einstellen (wird auch im Export genutzt)", expanded=True):
    z1, z2 = st.columns(2)
    with z1:
        zoom_macro = st.slider("Zoom Makrolage-Karte (Seite 4)", min_value=8.0, max_value=14.0, value=10.5, step=0.1)
        zoom_micro = st.slider("Zoom Mikrolage-Karte (Seite 6)", min_value=11.0, max_value=18.0, value=13.2, step=0.1)
    with z2:
        zoom_flur = st.slider("Zoom Flurkarte (Seite 7 links)", min_value=14.0, max_value=20.0, value=17.0, step=0.1)
        zoom_luft = st.slider("Zoom Luftbild / Satellit (Seite 7 rechts)", min_value=14.0, max_value=20.0, value=17.0, step=0.1)

    show_preview = st.checkbox("Vorschau-Bilder anzeigen", value=True)
    if show_preview and obj_address.strip():
        try:
            _addr = obj_address.replace("\n", ", ")
            _lat, _lng, _geo = google_geocode(_addr)
            mk = [{"lat": _lat, "lng": _lng, "label": "1", "color": "e00518"}]
            mkj = __import__("json").dumps(mk, ensure_ascii=False)
            pcol1, pcol2 = st.columns(2)
            with pcol1:
                img1 = mapbox_static_cached(MAPBOX_STYLE_MAP, _lat, _lng, zoom_flur, 1000, 700, mkj)
                st.image(img1, caption="Flurkarte (links) – Vorschau", use_column_width=True)
            with pcol2:
                img2 = mapbox_static_cached(MAPBOX_STYLE_SAT, _lat, _lng, zoom_luft, 1000, 700, mkj)
                st.image(img2, caption="Luftbild / Satellit (rechts) – Vorschau", use_column_width=True)
        except Exception as _e:
            st.warning(f"Mapbox Vorschau nicht verfügbar: {_e}")

st.divider()

st.subheader("Seite 2 – Visualisierung (2 Bilder)")
p2a, p2b = st.columns(2)
with p2a:
    p2_img_1 = st.file_uploader("Bild links (Picture 2)", type=["png", "jpg", "jpeg", "webp"], key="p2l")
with p2b:
    p2_img_2 = st.file_uploader("Bild rechts (Grafik 100)", type=["png", "jpg", "jpeg", "webp"], key="p2r")

st.subheader("Seite 3 – Visualisierung (1 Bild)")
p3_img = st.file_uploader("Bild (Grafik 7)", type=["png", "jpg", "jpeg", "webp"], key="p3")

st.subheader("Seite 5 – Visualisierung / Umgebung (2 Bilder)")
p5a, p5b = st.columns(2)
with p5a:
    p5_img_1 = st.file_uploader("Links (Picture 4)", type=["png", "jpg", "jpeg", "webp"], key="p5l")
with p5b:
    p5_img_2 = st.file_uploader("Rechts (Picture 10)", type=["png", "jpg", "jpeg", "webp"], key="p5r")

st.subheader("Seite 8 – 5 Bilder auf einmal (Umgebung)")
env_multi = st.file_uploader("Bis zu 5 Bilder auswählen", type=["png", "jpg", "jpeg", "webp"], accept_multiple_files=True, key="env_multi")

st.subheader("Seite 9 – 2 Visualisierungen auf einmal")
vis_multi = st.file_uploader("Bis zu 2 Visualisierungen auswählen", type=["png", "jpg", "jpeg", "webp"], accept_multiple_files=True, key="vis_multi")

st.subheader("Grundrisse (dynamisch)")
floor_imgs = st.file_uploader("Grundriss-Bilder (mehrfach)", type=["png", "jpg", "jpeg", "webp"], accept_multiple_files=True)

st.divider()

st.subheader("Tabellen (alles live berechnet, Header editierbar)")
if "t6" not in st.session_state:
    st.session_state["t6"] = default_table6()
if "t5" not in st.session_state:
    st.session_state["t5"] = default_table5()

t6_edit = st.data_editor(st.session_state["t6"], use_container_width=True, num_rows="fixed")
t5_edit = st.data_editor(st.session_state["t5"], use_container_width=True, num_rows="fixed")
st.session_state["t6"] = t6_edit
st.session_state["t5"] = t5_edit

stats = compute_table_stats(t6_edit, t5_edit)
st.info(
    f"Auto-Summe: **{stats['sum_area']:,.0f} m²**, **{format_euro(stats['sum_nm_pa'])}**, "
    f"Ø **{stats['avg_nm_m2']:.2f} €/m²**"
)


# =========================
# AUTO BUILD (texts length-matched to template)
# =========================
def generate_text_like_template_len(template_len: int, system: str, base_prompt: str):
    target = clamp(int(template_len * 1.06), 650, 2600)  # fill noticeably more than template sample  # fill a bit more than template sample
    prompt = (
        f"{base_prompt}\n\n"
        f"Vorgabe: Schreibe ungefähr {target} Zeichen (±10%). "
        f"Der Text soll das Feld gut füllen, aber nicht überlaufen. "
        f"Keine Überschrift, keine Bulletpoints."
    )
    t1 = openai_generate(system, prompt)
    if not t1:
        return ""
    # if too short, regenerate once
    if len(t1) < int(target * 0.80):
        prompt2 = prompt + "\n\nDer Text ist zu kurz. Schreibe spürbar länger, gleicher Stil, aber weiterhin feldtauglich."
        t2 = openai_generate(system, prompt2)
        return t2.strip() if t2 else t1.strip()
    return t1.strip()

def build_all_auto(prs_template: Presentation, title: str, address: str, stats: dict, zooms: dict | None = None):
    addr = address.replace("\n", ", ")
    lat, lng, geo = google_geocode(addr)
    city = extract_city_from_geocode(geo) or ""

    macro_targets = build_macro_targets(city or "Stadt", lat, lng)
    micro_targets = build_micro_targets(lat, lng)

    macro_dist = macro_dist_text(city or "Stadt", macro_targets)
    micro_dist = micro_textblock(one_line(address), micro_targets)

    zooms = zooms or {}
    z_macro = float(zooms.get("macro", 10.5))
    z_micro = float(zooms.get("micro", 13.2))
    z_flur = float(zooms.get("flur", 17.0))
    z_luft = float(zooms.get("luft", 17.0))

    # Build maps sized to picture placeholders to keep quality/aspect
    def map_for_placeholder(slide_idx, pic_name, style, zoom, markers):
        slide = prs_template.slides[slide_idx]
        pic = None
        for sh in slide.shapes:
            if sh.name == pic_name and sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                pic = sh
                break
        # fallback sizes
        w, h = 1200, 800
        if pic is not None:
            # keep aspect, fit under 1280
            aspect = pic.width / pic.height if pic.height else 1.5
            long_side = 1200
            if aspect >= 1:
                w = long_side
                h = int(long_side / aspect)
            else:
                h = long_side
                w = int(long_side * aspect)
            w = clamp(w, 400, 1280)
            h = clamp(h, 300, 1280)
        return mapbox_static(style, lat, lng, zoom=zoom, width=w, height=h, markers=markers)

    macro_markers = [{"lat": lat, "lng": lng, "label": "1", "color": "e00518"}]
    if macro_targets.get("center"):
        macro_markers.append({"lat": macro_targets["center"]["lat"], "lng": macro_targets["center"]["lng"], "label": "2", "color": "111111"})
    if macro_targets.get("hbf"):
        macro_markers.append({"lat": macro_targets["hbf"]["lat"], "lng": macro_targets["hbf"]["lng"], "label": "3", "color": "111111"})
    if macro_targets.get("airport"):
        macro_markers.append({"lat": macro_targets["airport"]["lat"], "lng": macro_targets["airport"]["lng"], "label": "4", "color": "111111"})

    macro_map = map_for_placeholder(3, "Grafik 12", MAPBOX_STYLE_MAP, z_macro, macro_markers)
    micro_map = map_for_placeholder(5, "Grafik 4", MAPBOX_STYLE_MAP, z_micro, [{"lat": lat, "lng": lng, "label": "1", "color": "e00518"}])
    flur_img = map_for_placeholder(6, "Grafik 4", MAPBOX_STYLE_MAP, z_flur, [{"lat": lat, "lng": lng, "label": "1", "color": "e00518"}])
    luft_img = map_for_placeholder(6, "Grafik 5", MAPBOX_STYLE_SAT, z_luft, [{"lat": lat, "lng": lng, "label": "1", "color": "e00518"}])

    sys = "Du schreibst professionelle Exposé-Texte auf Deutsch, bankfähig, präzise, ohne Übertreibungen."
    facts = (
        f"Titel: {title}\n"
        f"Adresse: {one_line(address)}\n"
        f"Stadt: {city}\n"
        f"Gesamtmietfläche: {stats['sum_area']:.0f} m²\n"
        f"Jahresnettomiete: {format_euro(stats['sum_nm_pa'])}\n"
        f"Ø Nettomiete: {stats['avg_nm_m2']:.2f} €/m² (heuristisch)\n"
    )

    # Template lengths from actual template shapes
    s2_tf_len = get_text_length(find_shape(prs_template.slides[1], "Textfeld 3"))
    s4_tf_len = get_text_length(find_shape(prs_template.slides[3], "Textfeld 9"))
    s5_tf_len = get_text_length(find_shape(prs_template.slides[4], "Textfeld 5"))

    p2_text = generate_text_like_template_len(s2_tf_len, sys, "Erstelle eine ausführliche Vorhabensbeschreibung (2–3 Absätze) im professionellen Exposé-Stil. Beschreibe Objekt, Nutzung, Ziel der Entwicklung, Besonderheiten und Lagevorteile, ohne zu übertreiben.\n\n" + facts)
    p4_text = generate_text_like_template_len(s4_tf_len, sys, "Erstelle einen Makrolage-Text (1 Absatz).\n\n" + facts)
    p5_text = generate_text_like_template_len(s5_tf_len, sys, "Erstelle einen Mikrolage-Text (1 Absatz).\n\n" + facts)

    return {
        "p2_text": p2_text, "p4_text": p4_text, "p5_text": p5_text,
        "macro_dist": macro_dist, "micro_dist": micro_dist,
        "macro_map": macro_map, "micro_map": micro_map,
        "flur_img": flur_img, "luft_img": luft_img,
    }


# =========================
# EXPORT
# =========================
def build_pptx_bytes(zooms: dict | None = None):
    prs = Presentation(TEMPLATE_PATH)

    # auto content
    auto = build_all_auto(prs, obj_title, obj_address, stats, zooms=zooms)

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

    # Slide 1
    replace_text_preserve(find_shape(s1, "Textfeld 21"), obj_title)
    replace_text_preserve(find_shape(s1, "Textfeld 22"), obj_address)
    if cover_img is not None:
        replace_picture_by_name(s1, "Grafik 3", cover_img.read())

    # Slide 2
    if p2_img_1 is not None:
        replace_picture_by_name(s2, "Picture 2", p2_img_1.read())
    if p2_img_2 is not None:
        replace_picture_by_name(s2, "Grafik 100", p2_img_2.read())
    if auto["p2_text"]:
        replace_text_preserve(find_shape(s2, "Textfeld 3"), auto["p2_text"])
    add_label_overlay(s2, "Picture 2", "Visualisierung")
    add_label_overlay(s2, "Grafik 100", "Visualisierung")

    # Slide 3
    if p3_img is not None:
        replace_picture_by_name(s3, "Grafik 7", p3_img.read())
    add_label_overlay(s3, "Grafik 7", "Visualisierung")

    # Tables: preserve cell formatting
    t6 = find_table(s3, "Tabelle 6")
    # Tabelle 6 has 8x8; we write all rows incl header row
    for r in range(min(len(t6_edit), len(t6.rows))):
        for c in range(min(8, len(t6.columns))):
            set_cell_text_preserve(t6.cell(r, c), t6_edit.iloc[r, c])

    t5 = find_table(s3, "Tabelle 5")
    # first 4 rows editable
    for r in range(min(len(t5_edit), 4)):
        for c in range(min(8, len(t5.columns))):
            set_cell_text_preserve(t5.cell(r, c), t5_edit.iloc[r, c])
    # sum row at row 4
    set_cell_text_preserve(t5.cell(4, 0), "Summe")
    set_cell_text_preserve(t5.cell(4, 1), f"{stats['sum_area']:,.0f}".replace(",", ".") + " m²" if stats["sum_area"] else "")
    set_cell_text_preserve(t5.cell(4, 6), f"{stats['avg_nm_m2']:.2f}".replace(".", ",") + " € / m²" if stats["avg_nm_m2"] else "")
    set_cell_text_preserve(t5.cell(4, 7), format_euro(stats["sum_nm_pa"]) if stats["sum_nm_pa"] else "")

    # Slide 4
    if auto["p4_text"]:
        replace_text_preserve(find_shape(s4, "Textfeld 9"), auto["p4_text"])
        force_shape_bold(find_shape(s4, "Textfeld 9"), False)
    replace_text_preserve(find_shape(s4, "Textfeld 18"), auto["macro_dist"])
    replace_picture_by_name(s4, "Grafik 12", auto["macro_map"])

    # Slide 5
    if auto["p5_text"]:
        replace_text_preserve(find_shape(s5, "Textfeld 5"), auto["p5_text"])
    if p5_img_1 is not None:
        replace_picture_by_name(s5, "Picture 4", p5_img_1.read())
    if p5_img_2 is not None:
        replace_picture_by_name(s5, "Picture 10", p5_img_2.read())
    add_label_overlay(s5, "Picture 4", "Visualisierung")
    add_label_overlay(s5, "Picture 10", "Umgebung")

    # Slide 6
    replace_text_preserve(find_shape(s6, "Textfeld 6"), auto["micro_dist"])
    replace_picture_by_name(s6, "Grafik 4", auto["micro_map"])

    # Slide 7
    replace_picture_by_name(s7, "Grafik 4", auto["flur_img"])
    replace_picture_by_name(s7, "Grafik 5", auto["luft_img"])

    # Slide 8 (5 images in one upload)
    env_slots = ["Grafik 9", "Grafik 10", "Grafik 11", "Grafik 17", "Grafik 8"]
    env_files = env_multi or []
    for i, slot in enumerate(env_slots):
        if i < len(env_files):
            replace_picture_by_name(s8, slot, env_files[i].read())

    # Slide 9 (2 images in one upload)
    vis_slots = ["Grafik 12", "Grafik 11"]
    vis_files = vis_multi or []
    for i, slot in enumerate(vis_slots):
        if i < len(vis_files):
            replace_picture_by_name(s9, slot, vis_files[i].read())

    # Floor slides dynamic: template has slides 10-13 at indices 9..12, last slide index 13 stays
    base_floor = prs.slides[9]
    # remove original 10-13
    for idx in [12, 11, 10, 9]:
        remove_slide_by_index(prs, idx)

    if floor_imgs:
        for i, f in enumerate(floor_imgs):
            ns = duplicate_slide(prs, base_floor)
            move_last_slide_before_last(prs)

            # set title if found (keep style)
            for sh in ns.shapes:
                if sh.has_text_frame and "Grundriss" in (sh.text_frame.text or ""):
                    replace_text_preserve(sh, f"Grundriss – {i+1}")
                    break

            # replace first picture found on slide
            pic_name = None
            for sh in ns.shapes:
                if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                    pic_name = sh.name
                    break
            if pic_name:
                replace_picture_by_name(ns, pic_name, f.read())

    # Enforce Calibri everywhere (user requirement)
    apply_calibri_everywhere(prs)

    buf = io.BytesIO()
    prs.save(buf)
    buf.seek(0)
    return buf.getvalue()


st.divider()
filename = st.text_input("Dateiname", value="Expose_export.pptx")

if st.button("PPTX erstellen", type="primary", use_container_width=True):
    try:
        pptx_bytes = build_pptx_bytes(zooms={"macro": zoom_macro, "micro": zoom_micro, "flur": zoom_flur, "luft": zoom_luft})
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
