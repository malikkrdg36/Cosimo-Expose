# ============================================================
# COSIMO LOGIN GATE — SINGLE USER / PRODUCTIVE
# ============================================================
import streamlit as st
import time

LOGIN_USER = "cosimo"
LOGIN_PASS = "cs"

if "cosimo_logged_in" not in st.session_state:
    st.session_state.cosimo_logged_in = False
if "cosimo_failed" not in st.session_state:
    st.session_state.cosimo_failed = 0
if "cosimo_lock_until" not in st.session_state:
    st.session_state.cosimo_lock_until = 0.0


def cosimo_login():
    st.set_page_config(
        page_title="Cosimo Exposé Studio – Login",
        page_icon="🟥",
        layout="centered",
        initial_sidebar_state="collapsed",
    )

    # ✅ Helleres Login-Design (modern, Cosimo-Red bleibt)
    st.markdown(
        """
        <style>
        section[data-testid="stSidebar"] {display:none !important;}
        div[data-testid="collapsedControl"] {display:none !important;}

        .stApp{
            background: #EFEFEF;
        }
        .login-card{
            max-width:430px;
            margin:110px auto;
            padding:34px;
            border-radius:18px;
            background: linear-gradient(180deg,#FFFFFF 0%, #F6F6F6 100%);
            box-shadow: 0 22px 70px rgba(0,0,0,.12);
            border: 1px solid rgba(0,0,0,.06);
            text-align:center;
        }
        .login-title{
            color:#111;
            font-size:26px;
            font-weight:900;
            letter-spacing:-0.02em;
            margin-bottom:6px;
        }
        .login-sub{
            color:rgba(0,0,0,.55);
            font-size:13px;
            margin-bottom:22px;
        }

        .stTextInput label {color:#111 !important; font-weight:800 !important;}
        .stTextInput input{
            border-radius:14px !important;
            background:#FFFFFF !important;
            border: 1px solid rgba(0,0,0,.12) !important;
            font-weight:700;
            color:#111 !important;
        }
        .stTextInput input:focus{
            outline:none !important;
            border:1px solid rgba(224,5,24,.60) !important;
            box-shadow:0 0 0 4px rgba(224,5,24,.14) !important;
        }

        .stButton button{
            border-radius:14px !important;
            background:#E00518 !important;
            color:white !important;
            font-weight:900 !important;
            border: 1px solid rgba(224,5,24,.65) !important;
            padding:0.78rem 1rem !important;
            box-shadow:0 16px 45px rgba(224,5,24,.22);
        }
        .stButton button:hover{filter:brightness(1.03); transform:translateY(-1px);}
        </style>
        """,
        unsafe_allow_html=True,
    )

    now = time.time()
    if now < st.session_state.cosimo_lock_until:
        wait = int(st.session_state.cosimo_lock_until - now)
        st.error(f"⛔ Zu viele Fehlversuche – bitte {wait} Sekunden warten.")
        st.stop()

    st.markdown("<div class='login-card'>", unsafe_allow_html=True)
    st.markdown("<div class='login-title'>COSIMO</div>", unsafe_allow_html=True)
    st.markdown("<div class='login-sub'>Exposé Studio · Geschützter Zugang</div>", unsafe_allow_html=True)

    user = st.text_input("ID")
    pwd = st.text_input("Passwort", type="password")

    if st.button("LOGIN", use_container_width=True):
        if user == LOGIN_USER and pwd == LOGIN_PASS:
            st.session_state.cosimo_logged_in = True
            st.session_state.cosimo_failed = 0
            st.session_state.cosimo_lock_until = 0.0
            st.rerun()
        else:
            st.session_state.cosimo_failed += 1
            st.error("Falsche ID oder Passwort")

            if st.session_state.cosimo_failed >= 5:
                st.session_state.cosimo_lock_until = time.time() + 60
                st.session_state.cosimo_failed = 0
                st.error("⛔ 60 Sekunden gesperrt")

    st.markdown("</div>", unsafe_allow_html=True)
    st.stop()


if not st.session_state.cosimo_logged_in:
    cosimo_login()

# ============================================================
# app.py — Cosimo Exposé Studio (MERGED DESIGN) + PPTX Generator (GOOGLE-ONLY)
# ============================================================
import os
import re
import math
import requests
from io import BytesIO
from typing import List, Dict, Tuple, Optional
from datetime import datetime
from zoneinfo import ZoneInfo

from PIL import Image as PILImage
from PIL import ImageDraw, ImageFont

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn

from openai import OpenAI


# ============================================================
# ✅ LOCALHOST UI — HELLER + CLEAN (keine Debug-Infos)
# ============================================================
UI_BG = "#EFEFEF"
UI_CARD = "#FFFFFF"
UI_CARD_2 = "#F7F7F7"
UI_LINE = "rgba(0,0,0,0.08)"
UI_TEXT = "#111111"
UI_MUTED = "rgba(0,0,0,0.55)"
UI_ACC = "#E00518"

st.markdown(
    f"""
    <style>
      section[data-testid="stSidebar"] {{display:none !important;}}
      div[data-testid="collapsedControl"] {{display:none !important;}}

      html, body, [class*="css"] {{
        font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial !important;
      }}
      .stApp {{
        background: {UI_BG};
        color: {UI_TEXT};
      }}
      .block-container {{
        padding-top: 1.0rem !important;
        padding-bottom: 2.0rem !important;
        max-width: 1040px !important;
      }}

      .cos-shell {{
        border: 1px solid {UI_LINE};
        border-radius: 18px;
        background: linear-gradient(180deg, {UI_CARD} 0%, {UI_CARD_2} 100%);
        box-shadow: 0 18px 60px rgba(0,0,0,0.10);
        padding: 16px 16px;
      }}
      .cos-header {{
        display:flex; align-items:center; justify-content:space-between; gap:16px;
        padding: 6px 6px 2px 6px;
      }}
      .cos-title {{
        font-size: 22px; font-weight: 900; letter-spacing: -0.02em; margin:0; color:{UI_TEXT};
      }}
      .cos-sub {{
        margin-top: 4px; color: {UI_MUTED}; font-size: 13px;
      }}

      .stepbar {{
        display:flex; gap:10px; flex-wrap:wrap; margin-top: 14px; margin-bottom: 10px;
      }}
      .stepchip {{
        display:inline-flex; align-items:center; gap:10px;
        padding: 10px 12px;
        border-radius: 999px;
        border: 1px solid {UI_LINE};
        background: rgba(255,255,255,0.85);
        color: {UI_TEXT};
        font-weight: 850;
        user-select:none;
      }}
      .stepchip-active {{
        background: rgba(224,5,24,0.10);
        border: 1px solid rgba(224,5,24,0.28);
        box-shadow: 0 14px 35px rgba(224,5,24,0.10);
      }}
      .dot {{
        width:10px; height:10px; border-radius:999px; background:{UI_ACC};
        box-shadow: 0 0 0 4px rgba(224,5,24,0.10);
      }}

      .h2 {{
        font-weight: 900; font-size: 15px; margin: 0 0 8px 0; color: {UI_TEXT};
      }}
      .small-muted {{
        color:{UI_MUTED}; font-size: 12px;
      }}
      hr {{
        border: none; height: 1px;
        background: {UI_LINE};
        margin: 14px 0;
      }}

      .stButton > button,
      .stDownloadButton > button {{
        border-radius: 14px !important;
        border: 1px solid rgba(224,5,24,0.55) !important;
        background: {UI_ACC} !important;
        color: white !important;
        font-weight: 900 !important;
        padding: 0.78rem 1rem !important;
        box-shadow: 0 14px 35px rgba(224,5,24,0.16);
      }}
      .stButton > button:hover,
      .stDownloadButton > button:hover {{
        filter: brightness(1.03);
        transform: translateY(-1px);
      }}

      .stTextInput input, .stNumberInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {{
        border-radius: 14px !important;
        border: 1px solid rgba(0,0,0,0.12) !important;
        background: #FFFFFF !important;
        color: #111 !important;
        font-weight: 650 !important;
      }}
      .stTextInput label, .stNumberInput label, .stTextArea label, .stSelectbox label {{
        color: {UI_TEXT} !important;
        font-weight: 850 !important;
      }}
      .stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus {{
        outline: none !important;
        border: 1px solid rgba(224,5,24,0.70) !important;
        box-shadow: 0 0 0 4px rgba(224,5,24,0.14) !important;
      }}

      div[data-testid="stDataFrame"] {{
        border-radius: 14px;
        overflow: hidden;
        border: 1px solid rgba(0,0,0,0.08);
      }}

      .stCaption {{ color: {UI_MUTED} !important; }}
    </style>
    """,
    unsafe_allow_html=True,
)

COSIMO_RED_HEX = "#E00518"
NBSP = "\u00A0"

# ============================================================
# ENV / API
# ============================================================
if not os.getenv("OPENAI_API_KEY"):
    st.error("OPENAI_API_KEY ist nicht gesetzt.")
    st.stop()

GMAPS_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "").strip()
if not GMAPS_KEY:
    st.error("GOOGLE_MAPS_API_KEY ist nicht gesetzt.")
    st.stop()

client = OpenAI()

# ============================================================
# ✅ PPTX COLORS — ALLES HELLER (weniger dunkel)
# ============================================================
ACC_RED = RGBColor(224, 5, 24)       # #E00518
BG_LIGHT = RGBColor(245, 245, 245)   # sehr hell
SOFT_LIGHT = RGBColor(236, 236, 236)
TILE_LIGHT = RGBColor(255, 255, 255)
LINE_LIGHT = RGBColor(200, 200, 200)
TEXT_DARK = RGBColor(20, 20, 20)
TEXT_MUTED = RGBColor(90, 90, 90)
TABLE_HEADER = ACC_RED

PALETTE = {
    "BG": BG_LIGHT,
    "HEADER_BG": BG_LIGHT,
    "LINE": LINE_LIGHT,
    "TILE": TILE_LIGHT,
    "ACC": ACC_RED,
    "GREY": TEXT_MUTED,
    "SOFT": SOFT_LIGHT,
    "TEXT_DARK": TEXT_DARK,
}

# ============================================================
# ASSETS
# ============================================================
ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets") if "__file__" in globals() else "assets"

# ============================================================
# TRANSLATIONS
# ============================================================
T = {
    "de": {
        "status_as_of": "Stand",
        "slide_eckdaten_title": "Vorhabensbeschreibung / Eckdaten",
        "caption_visu": "Visualisierung nach Fertigstellung",
        "slide_macro_title": "Makrolage / Analyse",
        "slide_micro_title": "Mikrolage / Analyse",
        "plot_map_title": "Aktuelle Flurkarte",
        "gallery_construction": "Bilder aktueller Bautenstand",
        "gallery_visuals": "Visualisierungen",
        "floorplan_title": "Grundriss",
        "org_title": "Investor / Organigramm",
        "no_image": "Kein Bild vorhanden.",
        "foot_rented": "* vermietet",
        "foot_letting": "** derzeit in Vermietung",
        "hotel": "Hotel",
        "serviced": "Serviced Apartments",
        "retail": "Gewerbe",
        "parking": "Stellplätze",
        "tbl": ["Nutzung", "BGF (m²)", "NF (m²)", "Einheiten", "NM / Monat", "NM / Einheit", "NM / m²", "NME p.a."],
        "company": "Unternehmen",
        "nearby": "Umgebung / Distanzen",
        "legend_dist": "Legende: 1–6 entsprechen der Distanzliste.",
        "org_diag_missing": "Organigramm fehlt in /assets/organigramm.*",
        "map_unavailable": "Karte aktuell nicht verfügbar.",
        "map_403": "Google Maps: 403 (Billing/Restriktionen/Key)",
        "map_400": "Google Maps: 400 (Parameter/Size/Zoom)",
        "desc_title": "Vorhabensbeschreibung",
        "desc_title_en": "Project Description",
        "map_plain": "Karte ohne Markierung",
        "map_marked": "Karte mit Distanzen",
    },
    "en": {
        "status_as_of": "Status as of",
        "slide_eckdaten_title": "Project Description / Key Figures",
        "caption_visu": "Visualization after completion",
        "slide_macro_title": "Macro Location / Analysis",
        "slide_micro_title": "Micro Location / Analysis",
        "plot_map_title": "Current Cadastral Map",
        "gallery_construction": "Current Construction Status",
        "gallery_visuals": "Visualizations",
        "floorplan_title": "Floor plan",
        "org_title": "Investor / Org Chart",
        "no_image": "No image available.",
        "foot_rented": "* leased",
        "foot_letting": "** currently in letting",
        "hotel": "Hotel",
        "serviced": "Serviced Apartments",
        "retail": "Retail/Commercial",
        "parking": "Parking",
        "tbl": ["Use", "GFA (m²)", "Net (m²)", "Units", "Net / Month", "Net / Unit", "Net / m²", "Annual Net"],
        "company": "Company",
        "nearby": "Nearby / Distances",
        "legend_dist": "Legend: 1–6 correspond to the distance list.",
        "org_diag_missing": "Org chart missing in /assets/organigramm.*",
        "map_unavailable": "Map currently unavailable.",
        "map_403": "Google Maps: 403 (Billing/Restrictions/Key)",
        "map_400": "Google Maps: 400 (Params/Size/Zoom)",
        "desc_title": "Project Description",
        "desc_title_en": "Project Description",
        "map_plain": "Map without markers",
        "map_marked": "Map with distances",
    },
}

# ============================================================
# Helpers: language + formatting
# ============================================================
def t(key: str) -> str:
    return T[LANG].get(key, key)

def num_de(v: float, decimals=0, suffix="") -> str:
    fmt = f"{v:,.{decimals}f}"
    fmt = fmt.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{fmt}{suffix}"

def num_en(v: float, decimals=0, suffix="") -> str:
    return f"{v:,.{decimals}f}{suffix}"

def euro(v: float, decimals=0) -> str:
    suf = f"{NBSP}€"
    return (num_de(v, decimals, suf) if LANG == "de" else num_en(v, decimals, suf))

def area(v: float, decimals=0) -> str:
    suf = f"{NBSP}m²"
    return (num_de(v, decimals, suf) if LANG == "de" else num_en(v, decimals, suf))

def dist_fmt(meters: Optional[float]) -> str:
    if meters is None:
        return "—"
    if meters < 1000:
        return f"{int(round(meters))}{NBSP}m"
    km = meters / 1000.0
    return (f"{km:.1f}".replace(".", ",") + f"{NBSP}km") if LANG == "de" else (f"{km:.1f}{NBSP}km")

def sanitize_filename(s: str) -> str:
    s = (s or "").strip()
    s = s.replace("ß", "ss")
    s = re.sub(r"[^\w\- ]+", "", s, flags=re.U)
    s = re.sub(r"\s+", "_", s).strip("_")
    return s or "Expose"

def ellipsize(s: str, max_len: int) -> str:
    s = (s or "").strip()
    if len(s) <= max_len:
        return s
    return s[: max(0, max_len - 1)].rstrip() + "…"

# ============================================================
# IMAGE HELPERS
# ============================================================
def _remove_white_bg(img: PILImage.Image, threshold=245) -> PILImage.Image:
    img = img.convert("RGBA")
    px = img.getdata()
    new = []
    for r, g, b, a in px:
        if r >= threshold and g >= threshold and b >= threshold:
            new.append((r, g, b, 0))
        else:
            new.append((r, g, b, a))
    img.putdata(new)
    return img

def to_png_bytes_from_path(path: str, remove_white=False) -> Optional[BytesIO]:
    if not path or not os.path.exists(path):
        return None
    try:
        img = PILImage.open(path).convert("RGBA")
        if remove_white:
            img = _remove_white_bg(img, threshold=245)
        buf = BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        return buf
    except Exception:
        return None

def crop_to_aspect(img: PILImage.Image, target_w: int, target_h: int) -> PILImage.Image:
    target_ratio = target_w / target_h
    w, h = img.size
    current_ratio = w / h
    if current_ratio > target_ratio:
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    else:
        new_h = int(w / target_ratio)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))
    return img.resize((target_w, target_h), resample=PILImage.LANCZOS)

def image_fill_box_no_round(uploaded_or_buf, target_w=2600, target_h=1600) -> Optional[BytesIO]:
    if not uploaded_or_buf:
        return None
    try:
        if hasattr(uploaded_or_buf, "seek"):
            uploaded_or_buf.seek(0)
            img = PILImage.open(uploaded_or_buf).convert("RGBA")
        else:
            img = PILImage.open(uploaded_or_buf).convert("RGBA")
        img = crop_to_aspect(img, target_w, target_h)
        buf = BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        return buf
    except Exception:
        return None

def build_logo_png() -> Optional[BytesIO]:
    for ext in ("png", "jpg", "jpeg"):
        p = os.path.join(ASSETS_DIR, f"logo.{ext}")
        b = to_png_bytes_from_path(p, remove_white=False)
        if b:
            return b
    return None

def load_org_diagram() -> Optional[BytesIO]:
    for ext in ("png", "jpg", "jpeg"):
        p = os.path.join(ASSETS_DIR, f"organigramm.{ext}")
        b = to_png_bytes_from_path(p, remove_white=False)
        if b:
            return b
    return None

def load_ref_images() -> List[BytesIO]:
    out: List[BytesIO] = []
    for i in range(1, 5):
        found = None
        for ext in ("png", "jpg", "jpeg"):
            p = os.path.join(ASSETS_DIR, f"ref{i}.{ext}")
            b = to_png_bytes_from_path(p, remove_white=False)
            if b:
                found = b
                break
        if found:
            out.append(found)
    return out

# ============================================================
# AI TEXT
# ============================================================
def ai_text(prompt: str) -> str:
    sys = (
        "Du bist ein sachlicher Immobilienanalyst für Banken/Investoren. "
        "Keine Markdown-Formatierung, keine Sternchen, keine Bulletpoints. "
        "Klar, kompakt, ohne Wiederholungen. Keine erfundenen Zahlen/Fakten."
    ) if LANG == "de" else (
        "You are a factual real estate analyst writing for banks/investors. "
        "No markdown, no asterisks, no bullet points. Clear, compact, no repetition. "
        "Do not invent numbers or facts."
    )
    r = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.25,
        messages=[{"role": "system", "content": sys}, {"role": "user", "content": prompt}],
    )
    return (r.choices[0].message.content or "").strip()

def sanitize_ai(text: str, max_chars: int = 1600) -> str:
    t0 = text or ""
    t0 = re.sub(r"[#_>]+", "", t0)
    t0 = re.sub(r"^\s[-•]\s*", "", t0, flags=re.M)
    t0 = re.sub(r"\n{3,}", "\n\n", t0).strip()
    if max_chars and len(t0) > max_chars:
        t0 = t0[:max_chars].rstrip()
    return t0

# ============================================================
# CALCULATIONS
# ============================================================
def safe_div(a: float, b: float) -> float:
    return 0.0 if not b else float(a) / float(b)

def nme_from_units(units: int, nm_per_unit_month: float) -> float:
    return float(units) * float(nm_per_unit_month) * 12.0 if units and nm_per_unit_month else 0.0

def nme_from_area(area_m2: float, nm_per_m2_month: float) -> float:
    return float(area_m2) * float(nm_per_m2_month) * 12.0 if area_m2 and nm_per_m2_month else 0.0

def nme_from_parking(spots: int, nm_per_spot_month: float) -> float:
    return float(spots) * float(nm_per_spot_month) * 12.0 if spots and nm_per_spot_month else 0.0

# ============================================================
# ADDRESS HELPERS
# ============================================================
def include_house(where: str, show_house_on: List[str]) -> bool:
    return where in (show_house_on or [])

def build_address(street_name: str, house_no: str, include_house_flag: bool) -> str:
    if include_house_flag and str(house_no).strip():
        return f"{street_name.strip()}{NBSP}{house_no.strip()}"
    return street_name.strip()

def full_address_for_maps(street_name: str, house_no: str, city: str) -> str:
    street = f"{street_name.strip()} {house_no.strip()}".strip()
    return f"{street}, {city.strip()}"

# ============================================================
# GOOGLE MAPS HELPERS
# ============================================================
def gmaps_get(url, params, timeout=25):
    r = requests.get(url, params=params, timeout=timeout)
    if r.status_code != 200:
        raise RuntimeError(f"Google API HTTP {r.status_code}")
    return r.json()

def gmaps_lang_code() -> str:
    return "de" if LANG == "de" else "en"

def geocode(address: str) -> Tuple[float, float, str]:
    url = "https://maps.googleapis.com/maps/api/geocode/json"
    data = gmaps_get(url, {"address": address, "key": GMAPS_KEY, "language": gmaps_lang_code()})
    if data.get("status") != "OK":
        raise RuntimeError(f"Geocoding fehlgeschlagen: {data.get('status')}")
    res = data["results"][0]
    loc = res["geometry"]["location"]
    return float(loc["lat"]), float(loc["lng"]), res.get("formatted_address", address)

def places_nearby(lat: float, lng: float, place_type: str, radius: int, max_results: int):
    url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
    data = gmaps_get(
        url,
        {
            "location": f"{lat},{lng}",
            "radius": radius,
            "type": place_type,
            "language": gmaps_lang_code(),
            "key": GMAPS_KEY,
        },
    )
    if data.get("status") not in ("OK", "ZERO_RESULTS"):
        return []
    out = []
    for rr in data.get("results", [])[:max_results]:
        loc = rr.get("geometry", {}).get("location", {})
        out.append({"name": rr.get("name"), "lat": loc.get("lat"), "lng": loc.get("lng"), "types": rr.get("types", [])})
    return out

def distance_matrix(origin_lat: float, origin_lng: float, dests: List[Tuple[float, float]], mode="driving"):
    if not dests:
        return []
    url = "https://maps.googleapis.com/maps/api/distancematrix/json"
    destinations = "|".join([f"{d[0]},{d[1]}" for d in dests])
    data = gmaps_get(
        url,
        {
            "origins": f"{origin_lat},{origin_lng}",
            "destinations": destinations,
            "mode": mode,
            "units": "metric",
            "language": gmaps_lang_code(),
            "key": GMAPS_KEY,
        },
    )
    if data.get("status") != "OK":
        return [{"distance_m": None} for _ in dests]
    elements = data["rows"][0]["elements"]
    out = []
    for el in elements:
        if el.get("status") != "OK":
            out.append({"distance_m": None})
        else:
            out.append({"distance_m": float(el["distance"]["value"])})
    return out

def normalize_place_name(name: str) -> str:
    n = (name or "").strip()
    if LANG == "de":
        n = re.sub(r"\bCentral Station\b", "Hauptbahnhof", n, flags=re.I)
        n = re.sub(r"\bMain Station\b", "Hauptbahnhof", n, flags=re.I)
    return n

def label_from_types(types: List[str], fallback: str) -> str:
    tset = set(types or [])
    if "lodging" in tset:
        return "Hotel" if LANG == "de" else "Hotel"
    if "train_station" in tset or "transit_station" in tset:
        return "Bahnhof" if LANG == "de" else "Train station"
    if "airport" in tset:
        return "Flughafen" if LANG == "de" else "Airport"
    if "supermarket" in tset or "grocery_or_supermarket" in tset:
        return "Supermarkt" if LANG == "de" else "Supermarket"
    if "convention_center" in tset:
        return "Messe" if LANG == "de" else "Convention center"
    return fallback

def pick_pois_for_macro(lat: float, lng: float) -> List[Dict]:
    candidates = []
    candidates += [{"fallback_label": ("Bahnhof" if LANG == "de" else "Train station"), "p": p} for p in places_nearby(lat, lng, "train_station", 30000, 3)]
    candidates += [{"fallback_label": ("Flughafen" if LANG == "de" else "Airport"), "p": p} for p in places_nearby(lat, lng, "airport", 90000, 3)]
    candidates += [{"fallback_label": ("Messe" if LANG == "de" else "Convention center"), "p": p} for p in places_nearby(lat, lng, "convention_center", 90000, 3)]
    uniq, seen = [], set()
    for c in candidates:
        name = (c["p"].get("name") or "").strip().lower()
        if not name or name in seen:
            continue
        seen.add(name)
        uniq.append(c)
    dests = [(c["p"]["lat"], c["p"]["lng"]) for c in uniq if c["p"].get("lat") and c["p"].get("lng")]
    dists = distance_matrix(lat, lng, dests, mode="driving")
    enriched = []
    for i, c in enumerate(uniq):
        p = c["p"]
        label = label_from_types(p.get("types", []), c["fallback_label"])
        enriched.append(
            {"label": label, "name": normalize_place_name(p.get("name")), "lat": p.get("lat"), "lng": p.get("lng"), "distance_m": dists[i]["distance_m"] if i < len(dists) else None}
        )
    enriched.sort(key=lambda x: (x["distance_m"] is None, x["distance_m"] if x["distance_m"] is not None else 10**12))
    return enriched[:6]

def pick_pois_for_micro(lat: float, lng: float) -> List[Dict]:
    tr = places_nearby(lat, lng, "train_station", 7000, 4)
    su = places_nearby(lat, lng, "supermarket", 2500, 6)
    ho = places_nearby(lat, lng, "lodging", 6000, 6)

    def dist_list(pl, label: str, mode="walking"):
        dests = [(p["lat"], p["lng"]) for p in pl if p.get("lat") and p.get("lng")]
        d = distance_matrix(lat, lng, dests, mode=mode)
        out = []
        for i, p in enumerate(pl):
            real_label = label_from_types(p.get("types", []), label)
            out.append({"name": normalize_place_name(p["name"]), "lat": p.get("lat"), "lng": p.get("lng"), "distance_m": d[i]["distance_m"] if i < len(d) else None, "label": real_label})
        out.sort(key=lambda x: (x["distance_m"] is None, x["distance_m"] if x["distance_m"] is not None else 10**12))
        return out

    flat = []
    flat += dist_list(tr, ("Bahnhof" if LANG == "de" else "Train station"), "walking")
    flat += dist_list(su, ("Supermarkt" if LANG == "de" else "Supermarket"), "walking")
    flat += dist_list(ho, ("Hotel" if LANG == "de" else "Hotel"), "driving")
    flat.sort(key=lambda x: (x["distance_m"] is None, x["distance_m"] if x["distance_m"] is not None else 10**12))
    return flat[:6]

def gmaps_static_image(center: str, zoom: int, size="640x360", scale=2, maptype="hybrid") -> BytesIO:
    url = "https://maps.googleapis.com/maps/api/staticmap"
    zoom = int(max(0, min(21, int(zoom))))
    params = [
        ("center", center),
        ("zoom", str(zoom)),
        ("size", size),
        ("scale", str(scale)),
        ("maptype", maptype),
        ("language", gmaps_lang_code()),
        ("format", "png"),
        ("key", GMAPS_KEY),
    ]
    r = requests.get(url, params=params, timeout=25)
    if r.status_code == 403:
        raise RuntimeError(t("map_403"))
    if r.status_code == 400:
        raise RuntimeError(t("map_400"))
    if r.status_code != 200 or not r.content:
        raise RuntimeError(f"Static Maps Fehler (HTTP {r.status_code}).")
    return BytesIO(r.content)

def _make_map_placeholder_png(text: str, w: int = 1280, h: int = 720) -> BytesIO:
    img = PILImage.new("RGBA", (w, h), (236, 236, 236, 255))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("Arial.ttf", 42)
    except Exception:
        font = ImageFont.load_default()
    txt = (text or "").strip() or t("map_unavailable")
    words = txt.split()
    lines = []
    cur = ""
    for wd in words:
        test = (cur + " " + wd).strip()
        if len(test) > 34 and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = test
    if cur:
        lines.append(cur)
    lines = lines[:4]
    total_h = 0
    sizes = []
    for ln in lines:
        bbox = draw.textbbox((0, 0), ln, font=font)
        th = bbox[3] - bbox[1]
        sizes.append((bbox, th))
        total_h += th + 14
    total_h = max(1, total_h - 14)
    y = (h - total_h) // 2
    for i, ln in enumerate(lines):
        bbox, th = sizes[i]
        tw = bbox[2] - bbox[0]
        x = (w - tw) // 2
        draw.text((x, y), ln, fill=(90, 90, 90, 255), font=font)
        y += th + 14
    out = BytesIO()
    img.save(out, format="PNG")
    out.seek(0)
    return out

def _latlng_to_pixel(lat: float, lng: float, zoom: int) -> Tuple[float, float]:
    siny = math.sin(lat * math.pi / 180.0)
    siny = min(max(siny, -0.9999), 0.9999)
    scale = 256 * (2 ** zoom)
    x = (lng + 180.0) / 360.0 * scale
    y = (0.5 - math.log((1 + siny) / (1 - siny)) / (4 * math.pi)) * scale
    return x, y

# ✅ Marker-Overlay: Zahlen größer + sauber zentriert + Circle größer
def overlay_markers_on_static_map(
    base_img_bytes: BytesIO,
    center_lat: float,
    center_lng: float,
    zoom: int,
    pois: List[Dict],
    project_color=(224, 5, 24, 255),
) -> BytesIO:
    base_img_bytes.seek(0)
    img = PILImage.open(base_img_bytes).convert("RGBA")
    W, H = img.size
    cx, cy = _latlng_to_pixel(center_lat, center_lng, zoom)
    tlx = cx - W / 2.0
    tly = cy - H / 2.0

    def world_to_img(lat, lng):
        xw, yw = _latlng_to_pixel(lat, lng, zoom)
        return (xw - tlx, yw - tly)

    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("Arial.ttf", 40)
    except Exception:
        font = ImageFont.load_default()

    RED = project_color

    # Project marker (center)
    px, py = world_to_img(center_lat, center_lng)
    r_outer = 28
    r_inner = 10
    draw.ellipse((px - (r_outer + 10), py - (r_outer + 10), px + (r_outer + 10), py + (r_outer + 10)), fill=(255, 255, 255, 210))
    draw.ellipse((px - r_outer, py - r_outer, px + r_outer, py + r_outer), outline=RED, width=8)
    draw.ellipse((px - r_inner, py - r_inner, px + r_inner, py + r_inner), fill=RED)

    badge_r = 24
    for i, p in enumerate(pois[:6], start=1):
        plat, plng = p.get("lat"), p.get("lng")
        if plat is None or plng is None:
            continue
        x, y = world_to_img(plat, plng)

        # outer white halo
        draw.ellipse((x - (badge_r + 9), y - (badge_r + 9), x + (badge_r + 9), y + (badge_r + 9)), fill=(255, 255, 255, 235))
        # red circle
        draw.ellipse((x - badge_r, y - badge_r, x + badge_r, y + badge_r), fill=RED)

        txt = str(i)
        bbox = draw.textbbox((0, 0), txt, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text((x - tw / 2, y - th / 2), txt, fill=(255, 255, 255, 255), font=font)

    out = BytesIO()
    img.save(out, format="PNG")
    out.seek(0)
    return out

# ============================================================
# PPTX PRIMITIVES
# ============================================================
def _estimate_lines(text: str, chars_per_line: int) -> int:
    if not text:
        return 1
    lines = 0
    for para in text.split("\n"):
        para = para.strip()
        if not para:
            lines += 1
            continue
        lines += max(1, math.ceil(len(para) / max(1, chars_per_line)))
    return max(1, lines)

def add_textbox(
    slide, x, y, w, h, text, size=12, bold=False, color=RGBColor(20, 20, 20),
    align=PP_ALIGN.LEFT, leading=1.10, pad=8, v_anchor=MSO_ANCHOR.TOP
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Pt(pad)
    tf.margin_right = Pt(pad)
    tf.margin_top = Pt(6)
    tf.margin_bottom = Pt(6)
    tf.vertical_anchor = v_anchor

    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = leading

    run = p.add_run()
    run.text = text or ""
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb

def add_text_autofit(
    slide, x, y, w, h, text, start_size=12, min_size=7.0, color=RGBColor(20, 20, 20),
    bold=False, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.TOP
):
    size = float(start_size)
    while size >= float(min_size):
        chars_per_line = int((w * 12.0) * (11.0 / size))
        est_lines = _estimate_lines(text or "", max(10, chars_per_line))
        needed_h = est_lines * ((size / 72.0) * 1.14) + 0.20
        if needed_h <= h:
            break
        size -= 0.5
    return add_textbox(slide, x, y, w, h, text, size=size, bold=bold, color=color, align=align, v_anchor=v_anchor)

def add_textbox_compact(
    slide, x, y, w, h, text, size=10.0, bold=False, color=RGBColor(20, 20, 20),
    align=PP_ALIGN.LEFT, leading=1.05, pad_lr=3, pad_tb=1, v_anchor=MSO_ANCHOR.MIDDLE
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Pt(pad_lr)
    tf.margin_right = Pt(pad_lr)
    tf.margin_top = Pt(pad_tb)
    tf.margin_bottom = Pt(pad_tb)
    tf.vertical_anchor = v_anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = leading
    run = p.add_run()
    run.text = text or ""
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb

def add_text_autofit_compact(
    slide, x, y, w, h, text, start_size=9.4, min_size=6.6, color=RGBColor(20, 20, 20),
    bold=False, align=PP_ALIGN.LEFT
):
    size = float(start_size)
    while size >= float(min_size):
        chars_per_line = int((w * 12.0) * (11.0 / size))
        est_lines = _estimate_lines(text or "", max(12, chars_per_line))
        needed_h = est_lines * ((size / 72.0) * 1.12) + 0.10
        if needed_h <= h:
            break
        size -= 0.35
    return add_textbox_compact(
        slide, x, y, w, h, text, size=size, bold=bold, color=color, align=align,
        leading=1.05, pad_lr=3, pad_tb=1, v_anchor=MSO_ANCHOR.MIDDLE
    )

def rect(slide, x, y, w, h, fill: RGBColor, line: Optional[RGBColor] = None, lw=1.0):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
    shp.line.width = Pt(lw)
    return shp

def set_bg(slide, color: RGBColor):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_picture(slide, img_buf: Optional[BytesIO], x, y, w, h, placeholder_text=None, placeholder_color=RGBColor(110, 110, 110)):
    if not img_buf:
        if placeholder_text:
            add_textbox(slide, x, y, w, h, placeholder_text, size=12, color=placeholder_color, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
        return None
    return slide.shapes.add_picture(img_buf, Inches(x), Inches(y), width=Inches(w), height=Inches(h))

def add_logo(slide, logo_png: Optional[BytesIO], slide_w=13.333, x_override=None, y_override=None, w_override=None, h_override=None):
    if not logo_png:
        return
    logo_w = w_override if w_override else 1.60
    logo_h = h_override if h_override else 0.65
    x = x_override if x_override is not None else (slide_w - 0.55 - logo_w)
    y = y_override if y_override is not None else 0.18
    slide.shapes.add_picture(logo_png, Inches(x), Inches(y), width=Inches(logo_w), height=Inches(logo_h))

def _set_shape_fill_transparency(shape, alpha: float):
    """
    alpha: 0.0 = opaque, 1.0 = fully transparent
    """
    try:
        a = int(max(0.0, min(1.0, float(alpha))) * 100000)
        spPr = shape._element.spPr
        rgb = None
        try:
            rgb = shape.fill.fore_color.rgb  # type: ignore
        except Exception:
            rgb = None
        rgb_hex = "FFFFFF"
        if rgb is not None:
            rgb_hex = f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"

        solidFill = spPr.find(qn("a:solidFill"))
        if solidFill is None:
            solidFill = OxmlElement("a:solidFill")
            spPr.insert(0, solidFill)
        srgbClr = solidFill.find(qn("a:srgbClr"))
        if srgbClr is None:
            srgbClr = OxmlElement("a:srgbClr")
            solidFill.append(srgbClr)
        srgbClr.set("val", rgb_hex)

        alpha_el = srgbClr.find(qn("a:alpha"))
        if alpha_el is None:
            alpha_el = OxmlElement("a:alpha")
            srgbClr.append(alpha_el)
        alpha_el.set("val", str(100000 - a))
    except Exception:
        pass

def add_3d_value(
    slide, x, y, w, h, text, size=28,
    main=RGBColor(20, 20, 20), shadow=RGBColor(210, 210, 210),
    dx=0.02, dy=0.02, bold=False, align=PP_ALIGN.LEFT
):
    add_textbox(slide, x + dx, y + dy, w, h, text, size=size, bold=bold, color=shadow, align=align, v_anchor=MSO_ANCHOR.TOP)
    add_textbox(slide, x, y, w, h, text, size=size, bold=bold, color=main, align=align, v_anchor=MSO_ANCHOR.TOP)

# ============================================================
# PPTX TABLE BORDER
# ============================================================
def _set_cell_border(cell, color="C8C8C8", width="12700"):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    for edge in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        ln = tcPr.find(qn(edge))
        if ln is None:
            ln = OxmlElement(edge)
            tcPr.append(ln)
        ln.set("w", width)
        ln.set("cap", "flat")
        ln.set("cmpd", "sng")
        ln.set("algn", "ctr")
        solidFill = ln.find(qn("a:solidFill"))
        if solidFill is None:
            solidFill = OxmlElement("a:solidFill")
            ln.append(solidFill)
        srgbClr = solidFill.find(qn("a:srgbClr"))
        if srgbClr is None:
            srgbClr = OxmlElement("a:srgbClr")
            solidFill.append(srgbClr)
        srgbClr.set("val", color)
        prstDash = ln.find(qn("a:prstDash"))
        if prstDash is None:
            prstDash = OxmlElement("a:prstDash")
            ln.append(prstDash)
        prstDash.set("val", "solid")

def add_table(
    slide, x, y, w, h, rows: List[List[str]],
    header_fill=TABLE_HEADER, header_text=RGBColor(255, 255, 255),
    zebra_a=RGBColor(255, 255, 255), zebra_b=RGBColor(248, 248, 248),
    text_color=RGBColor(20, 20, 20), border_hex="D0D0D0"
):
    n_rows = len(rows)
    n_cols = max(len(r) for r in rows)
    tbl = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(h)).table

    props = [0.18, 0.12, 0.12, 0.09, 0.13, 0.12, 0.12, 0.12]
    for i in range(n_cols):
        p = props[i] if i < len(props) else 1.0 / n_cols
        tbl.columns[i].width = Inches(w * p)

    tbl.rows[0].height = Pt(18)
    for r in range(1, n_rows):
        tbl.rows[r].height = Pt(16)

    for r in range(n_rows):
        for c in range(n_cols):
            cell = tbl.cell(r, c)
            tf = cell.text_frame
            tf.clear()
            tf.word_wrap = False
            tf.margin_left = Pt(4)
            tf.margin_right = Pt(4)
            tf.margin_top = Pt(2)
            tf.margin_bottom = Pt(2)
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE

            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.RIGHT
            run = p.add_run()
            run.text = str(rows[r][c]) if c < len(rows[r]) else ""
            run.font.size = Pt(8.2 if r == 0 else 8.4)
            is_total = (rows[r][0] in ("Summe", "Total")) if r < len(rows) else False
            run.font.bold = True if (r == 0 or is_total) else False
            run.font.color.rgb = header_text if r == 0 else text_color

            cell.fill.solid()
            cell.fill.fore_color.rgb = header_fill if r == 0 else (zebra_a if (r % 2 == 0) else zebra_b)
            _set_cell_border(cell, color=border_hex, width="12700")
    return tbl

# ============================================================
# PPTX — DISTANCE LIST
# ============================================================
def draw_poi_list_vertical(slide, x, y, w, h, pois: List[Dict], palette):
    LINEC = palette["LINE"]
    TILE = palette["TILE"]
    SOFT = palette["SOFT"]
    GREY = palette["GREY"]
    TEXT = palette["TEXT_DARK"]
    ACC = palette["ACC"]

    rect(slide, x, y, w, h, fill=SOFT, line=LINEC, lw=1)
    pad = 0.10
    inner_x, inner_y = x + pad, y + pad
    inner_w, inner_h = w - 2 * pad, h - 2 * pad

    items = (pois or [])[:6]
    if not items:
        rect(slide, inner_x, inner_y, inner_w, inner_h, fill=TILE, line=LINEC, lw=1)
        add_textbox_compact(slide, inner_x, inner_y, inner_w, inner_h,
                            ("Keine Standorte gefunden" if LANG == "de" else "No locations found"),
                            size=10.0, color=GREY, align=PP_ALIGN.CENTER)
        return

    gapy = 0.06
    n = len(items)
    row_h = (inner_h - gapy * (n - 1)) / n
    if row_h < 0.58 and n > 1:
        gapy = 0.04
        row_h = (inner_h - gapy * (n - 1)) / n

    dist_col_w = min(1.10, inner_w * 0.36)
    name_col_w = inner_w - dist_col_w

    for i, p in enumerate(items):
        cy = inner_y + i * (row_h + gapy)
        rect(slide, inner_x, cy, inner_w, row_h, fill=TILE, line=LINEC, lw=1)
        rect(slide, inner_x, cy, 0.045, row_h, fill=ACC, line=ACC, lw=0)

        name = ellipsize((p.get("name") or "").strip() or "—", 44)
        label = ellipsize((p.get("label") or "").strip(), 32)
        d = dist_fmt(p.get("distance_m"))

        top_h = row_h * 0.60
        bot_h = row_h - top_h

        add_text_autofit_compact(
            slide, inner_x + 0.075, cy + 0.01, name_col_w - 0.11, top_h - 0.02,
            name, start_size=9.0, min_size=6.8, color=TEXT, bold=True, align=PP_ALIGN.LEFT
        )
        add_text_autofit_compact(
            slide, inner_x + 0.075 + name_col_w, cy + 0.01, dist_col_w - 0.12, top_h - 0.02,
            d, start_size=8.8, min_size=6.8, color=TEXT, bold=False, align=PP_ALIGN.RIGHT
        )
        add_text_autofit_compact(
            slide, inner_x + 0.075, cy + top_h, inner_w - 0.15, bot_h,
            label, start_size=7.9, min_size=6.5, color=GREY, bold=False, align=PP_ALIGN.LEFT
        )

# ============================================================
# UI: small logo
# ============================================================
def get_logo_path_ui() -> Optional[str]:
    for ext in ("png", "jpg", "jpeg"):
        p = os.path.join(ASSETS_DIR, f"logo.{ext}")
        if os.path.exists(p):
            return p
    return None

# ============================================================
# Step navigation
# ============================================================
if "step" not in st.session_state:
    st.session_state.step = 1

def set_step(n: int):
    st.session_state.step = int(n)

# ============================================================
# Fixed company data
# ============================================================
company_name = "Cosimo Investment Group GmbH"
company_street = "Stapeltor 8"
company_zip_city = "47051 Duisburg"
company_phone = "T +49 203 92960-0"
company_web = "www.cosimo-group.de"
company_email = "info@cosimo-group.de"
company_register = "Amtsgericht Duisburg · HRB 7035"

# ============================================================
# Header shell
# ============================================================
logo_path_ui = get_logo_path_ui()

st.markdown('<div class="cos-shell">', unsafe_allow_html=True)
hL, hR = st.columns([1.55, 0.45], gap="large")
with hL:
    st.markdown('<div class="cos-header">', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div>
          <div class="cos-title">Cosimo Exposé Studio</div>
          <div class="cos-sub">Eingabe in 4 Schritten · Export als PPTX</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

with hR:
    if logo_path_ui:
        st.image(logo_path_ui, width=120)
    else:
        st.caption("Logo fehlt in assets/")

# Step chips row + buttons
st.markdown('<div class="stepbar">', unsafe_allow_html=True)
chips = [
    ("1", "Adresse & Basis"),
    ("2", "Tabelle & Eckdaten"),
    ("3", "Bilder"),
    ("4", "Export"),
]
for idx, (n, label) in enumerate(chips, start=1):
    cls = "stepchip stepchip-active" if st.session_state.step == idx else "stepchip"
    st.markdown(
        f"""<div class="{cls}"><span class="dot"></span><span>{n}) {label}</span></div>""",
        unsafe_allow_html=True,
    )
st.markdown("</div>", unsafe_allow_html=True)

nav = st.columns(4, gap="small")
with nav[0]:
    if st.button("1) Adresse", use_container_width=True):
        set_step(1)
with nav[1]:
    if st.button("2) Tabelle", use_container_width=True):
        set_step(2)
with nav[2]:
    if st.button("3) Bilder", use_container_width=True):
        set_step(3)
with nav[3]:
    if st.button("4) Export", use_container_width=True):
        set_step(4)

st.markdown("<hr/>", unsafe_allow_html=True)

# ============================================================
# Step 1 — Adresse & Basis
# ============================================================
def ss_init(key, value):
    if key not in st.session_state:
        st.session_state[key] = value

ss_init("ppt_lang", "Deutsch")
ss_init("expose_type", "Bank")
ss_init("street_name", "Babelsberger Straße")
ss_init("house_no", "30/32")
ss_init("city", "Potsdam")
ss_init("district", "Stadtmitte")
ss_init("projektart", "Neubau Hotel und Apartments")
ss_init(
    "show_house_on",
    ["Deckblatt", "Eckdaten", "Makro", "Mikro", "Flurkarte", "Visualisierungen", "Grundriss"],
)

if st.session_state.step == 1:
    st.markdown("<div class='h2'>1) Adresse & Basis</div>", unsafe_allow_html=True)
    topA, topB = st.columns([1, 1], gap="large")
    with topA:
        st.session_state.ppt_lang = st.selectbox("Sprache der PowerPoint", ["Deutsch", "Englisch"], index=0 if st.session_state.ppt_lang == "Deutsch" else 1)
    with topB:
        st.session_state.expose_type = st.selectbox("Exposé-Typ", ["Intern", "Bank"], index=0 if st.session_state.expose_type == "Intern" else 1)

    a1, a2, a3, a4 = st.columns([1.35, 0.65, 1.0, 1.0], gap="large")
    with a1:
        st.session_state.street_name = st.text_input("Straße (ohne Hausnummer)", value=st.session_state.street_name)
    with a2:
        st.session_state.house_no = st.text_input("Hausnummer", value=st.session_state.house_no)
    with a3:
        st.session_state.city = st.text_input("Stadt", value=st.session_state.city)
    with a4:
        st.session_state.district = st.text_input("Stadtteil/Bezirk", value=st.session_state.district)

    st.session_state.projektart = st.text_input("Projektart (Titel)", value=st.session_state.projektart)

    st.session_state.show_house_on = st.multiselect(
        "Hausnummer anzeigen auf…",
        ["Deckblatt", "Eckdaten", "Makro", "Mikro", "Flurkarte", "Visualisierungen", "Grundriss"],
        default=st.session_state.show_house_on,
    )

    st.markdown("<div class='small-muted'>Wenn fertig: klicke oben auf <b>2) Tabelle</b>.</div>", unsafe_allow_html=True)

# ============================================================
# Step 2 — Tabelle + Preview
# ============================================================
ss_init("use_hotel", True)
ss_init("hotel_bgf", 7391.0)
ss_init("hotel_units", 208)
ss_init("hotel_nf", 6302.0)
ss_init("hotel_rent_per", 660.0)

ss_init("use_serviced", True)
ss_init("serv_bgf", 4333.0)
ss_init("serv_units", 114)
ss_init("serv_nf", 3557.0)
ss_init("serv_rent_per", 860.0)

ss_init("use_eg_gewerbe", True)
ss_init("eg_bgf", 170.0)
ss_init("eg_units", 1)
ss_init("eg_nf", 150.0)
ss_init("eg_rent_per_m2", 15.0)

ss_init("use_tg", True)
ss_init("tg_hotel", 82)
ss_init("tg_serv", 50)
ss_init("tg_eg", 29)
ss_init("tg_rent_per", 90.0)

ss_init("note_hotel_rented", True)
ss_init("note_serv_rented", True)
ss_init("note_eg_in_letting", True)

def table_headers_no_wrap() -> List[str]:
    hdr = list(t("tbl"))
    out = []
    for htxt in hdr:
        htxt = (htxt or "")
        htxt = htxt.replace(" (m²)", f"{NBSP}(m²)")
        htxt = htxt.replace(" (m2)", f"{NBSP}(m²)")
        htxt = htxt.replace(" / m²", f"{NBSP}/{NBSP}m²")
        htxt = htxt.replace(" / m2", f"{NBSP}/{NBSP}m²")
        out.append(htxt)
    return out

def build_table_rows_full_ui() -> Tuple[List[List[str]], List[str], Dict[str, float]]:
    sum_bgf = (st.session_state.hotel_bgf if st.session_state.use_hotel else 0) + (st.session_state.serv_bgf if st.session_state.use_serviced else 0) + (st.session_state.eg_bgf if st.session_state.use_eg_gewerbe else 0)
    sum_nf = (st.session_state.hotel_nf if st.session_state.use_hotel else 0) + (st.session_state.serv_nf if st.session_state.use_serviced else 0) + (st.session_state.eg_nf if st.session_state.use_eg_gewerbe else 0)

    tg_total = (st.session_state.tg_hotel + st.session_state.tg_serv + st.session_state.tg_eg) if st.session_state.use_tg else 0

    total_month = 0.0
    total_year = 0.0

    if st.session_state.use_hotel:
        total_month += float(st.session_state.hotel_units) * float(st.session_state.hotel_rent_per) if st.session_state.hotel_units and st.session_state.hotel_rent_per else 0.0
        total_year += nme_from_units(st.session_state.hotel_units, st.session_state.hotel_rent_per)
    if st.session_state.use_serviced:
        total_month += float(st.session_state.serv_units) * float(st.session_state.serv_rent_per) if st.session_state.serv_units and st.session_state.serv_rent_per else 0.0
        total_year += nme_from_units(st.session_state.serv_units, st.session_state.serv_rent_per)
    if st.session_state.use_eg_gewerbe:
        total_month += float(st.session_state.eg_nf) * float(st.session_state.eg_rent_per_m2) if st.session_state.eg_nf and st.session_state.eg_rent_per_m2 else 0.0
        total_year += nme_from_area(st.session_state.eg_nf, st.session_state.eg_rent_per_m2)
    if st.session_state.use_tg:
        total_month += float(tg_total) * float(st.session_state.tg_rent_per) if tg_total and st.session_state.tg_rent_per else 0.0
        total_year += nme_from_parking(tg_total, st.session_state.tg_rent_per)

    foot = []
    rows = [table_headers_no_wrap()]

    if st.session_state.use_hotel:
        nm_month = float(st.session_state.hotel_units) * float(st.session_state.hotel_rent_per) if st.session_state.hotel_units and st.session_state.hotel_rent_per else 0.0
        nme_pa = nme_from_units(st.session_state.hotel_units, st.session_state.hotel_rent_per)
        nm_per_unit = float(st.session_state.hotel_rent_per) if st.session_state.hotel_rent_per else 0.0
        nm_per_m2 = safe_div(nm_month, float(st.session_state.hotel_nf)) if st.session_state.hotel_nf else 0.0
        label = t("hotel") + ("*" if st.session_state.note_hotel_rented else "")
        rows.append([label, area(st.session_state.hotel_bgf, 0) if st.session_state.hotel_bgf else "—",
                     area(st.session_state.hotel_nf, 0) if st.session_state.hotel_nf else "—",
                     str(st.session_state.hotel_units) if st.session_state.hotel_units else "—",
                     euro(nm_month, 0) if nm_month else "—",
                     euro(nm_per_unit, 0) if nm_per_unit else "—",
                     euro(nm_per_m2, 2) if nm_per_m2 else "—",
                     euro(nme_pa, 0) if nme_pa else "—"])

    if st.session_state.use_serviced:
        nm_month = float(st.session_state.serv_units) * float(st.session_state.serv_rent_per) if st.session_state.serv_units and st.session_state.serv_rent_per else 0.0
        nme_pa = nme_from_units(st.session_state.serv_units, st.session_state.serv_rent_per)
        nm_per_unit = float(st.session_state.serv_rent_per) if st.session_state.serv_rent_per else 0.0
        nm_per_m2 = safe_div(nm_month, float(st.session_state.serv_nf)) if st.session_state.serv_nf else 0.0
        label = t("serviced") + ("*" if st.session_state.note_serv_rented else "")
        rows.append([label, area(st.session_state.serv_bgf, 0) if st.session_state.serv_bgf else "—",
                     area(st.session_state.serv_nf, 0) if st.session_state.serv_nf else "—",
                     str(st.session_state.serv_units) if st.session_state.serv_units else "—",
                     euro(nm_month, 0) if nm_month else "—",
                     euro(nm_per_unit, 0) if nm_per_unit else "—",
                     euro(nm_per_m2, 2) if nm_per_m2 else "—",
                     euro(nme_pa, 0) if nme_pa else "—"])

    if st.session_state.use_eg_gewerbe:
        nm_month = float(st.session_state.eg_nf) * float(st.session_state.eg_rent_per_m2) if st.session_state.eg_nf and st.session_state.eg_rent_per_m2 else 0.0
        nme_pa = nme_from_area(st.session_state.eg_nf, st.session_state.eg_rent_per_m2)
        nm_per_unit = safe_div(nm_month, float(st.session_state.eg_units)) if st.session_state.eg_units else 0.0
        nm_per_m2 = float(st.session_state.eg_rent_per_m2) if st.session_state.eg_rent_per_m2 else 0.0
        label = t("retail") + ("**" if st.session_state.note_eg_in_letting else "")
        rows.append([label, area(st.session_state.eg_bgf, 0) if st.session_state.eg_bgf else "—",
                     area(st.session_state.eg_nf, 0) if st.session_state.eg_nf else "—",
                     str(st.session_state.eg_units) if st.session_state.eg_units else "—",
                     euro(nm_month, 0) if nm_month else "—",
                     euro(nm_per_unit, 0) if nm_per_unit else "—",
                     euro(nm_per_m2, 2) if nm_per_m2 else "—",
                     euro(nme_pa, 0) if nme_pa else "—"])

    if st.session_state.use_tg:
        def add_parking_row(name: str, spots: int):
            nm_month = float(spots) * float(st.session_state.tg_rent_per) if spots and st.session_state.tg_rent_per else 0.0
            nme_pa = nme_from_parking(spots, st.session_state.tg_rent_per)
            rows.append([f"{t('parking')} ({name})", "—", "—",
                         str(spots) if spots else "—",
                         euro(nm_month, 0) if nm_month else "—",
                         euro(st.session_state.tg_rent_per, 0) if st.session_state.tg_rent_per else "—",
                         "—",
                         euro(nme_pa, 0) if nme_pa else "—"])
        add_parking_row("Hotel", st.session_state.tg_hotel)
        add_parking_row("Serviced", st.session_state.tg_serv)
        add_parking_row("EG/sonst.", st.session_state.tg_eg)

    nm_per_m2_total = safe_div(total_month, sum_nf) if sum_nf else 0.0
    rows.append([
        ("Summe" if LANG == "de" else "Total"),
        area(sum_bgf, 0) if sum_bgf else "—",
        area(sum_nf, 0) if sum_nf else "—",
        "",
        euro(total_month, 0) if total_month else "—",
        "",
        euro(nm_per_m2_total, 2) if nm_per_m2_total else "—",
        euro(total_year, 0) if total_year else "—",
    ])

    if (st.session_state.note_hotel_rented and st.session_state.use_hotel) or (st.session_state.note_serv_rented and st.session_state.use_serviced):
        foot.append(T[LANG]["foot_rented"])
    if st.session_state.note_eg_in_letting and st.session_state.use_eg_gewerbe:
        foot.append(T[LANG]["foot_letting"])

    totals = {"sum_bgf": sum_bgf, "sum_nf": sum_nf, "total_month": total_month, "total_year": total_year, "tg_total": float(tg_total)}
    return rows, foot, totals

if st.session_state.step == 2:
    st.markdown("<div class='h2'>2) Nutzung / Eckdaten</div>", unsafe_allow_html=True)

    u1, u2, u3, u4 = st.columns(4, gap="large")

    with u1:
        st.session_state.use_hotel = st.checkbox("Hotel", value=st.session_state.use_hotel)
        st.session_state.hotel_bgf = st.number_input("Hotel BGF (m²)", 0.0, value=float(st.session_state.hotel_bgf))
        st.session_state.hotel_units = st.number_input("Hotel Einheiten (Zimmer)", 0, value=int(st.session_state.hotel_units))
        st.session_state.hotel_nf = st.number_input("Hotel Nutzfläche (m²)", 0.0, value=float(st.session_state.hotel_nf))
        st.session_state.hotel_rent_per = st.number_input("Hotel NM pro Zimmer/Monat (€)", 0.0, value=float(st.session_state.hotel_rent_per))

    with u2:
        st.session_state.use_serviced = st.checkbox("Serviced Apartments", value=st.session_state.use_serviced)
        st.session_state.serv_bgf = st.number_input("Serv. App. BGF (m²)", 0.0, value=float(st.session_state.serv_bgf))
        st.session_state.serv_units = st.number_input("Serv. App. Einheiten", 0, value=int(st.session_state.serv_units))
        st.session_state.serv_nf = st.number_input("Serv. App. Nutzfläche (m²)", 0.0, value=float(st.session_state.serv_nf))
        st.session_state.serv_rent_per = st.number_input("Serv. App. NM pro Einheit/Monat (€)", 0.0, value=float(st.session_state.serv_rent_per))

    with u3:
        st.session_state.use_eg_gewerbe = st.checkbox("EG-Gewerbe", value=st.session_state.use_eg_gewerbe)
        st.session_state.eg_bgf = st.number_input("EG BGF (m²)", 0.0, value=float(st.session_state.eg_bgf))
        st.session_state.eg_units = st.number_input("EG Einheiten (EH)", 0, value=int(st.session_state.eg_units))
        st.session_state.eg_nf = st.number_input("EG Nutzfläche (m²)", 0.0, value=float(st.session_state.eg_nf))
        st.session_state.eg_rent_per_m2 = st.number_input("EG NM pro m²/Monat (€)", 0.0, value=float(st.session_state.eg_rent_per_m2))

    with u4:
        st.session_state.use_tg = st.checkbox("Tiefgarage / Stellplätze", value=st.session_state.use_tg)
        st.session_state.tg_hotel = st.number_input("TG Plätze (Hotel)", 0, value=int(st.session_state.tg_hotel))
        st.session_state.tg_serv = st.number_input("TG Plätze (Serv. App.)", 0, value=int(st.session_state.tg_serv))
        st.session_state.tg_eg = st.number_input("TG Plätze (EG/sonst.)", 0, value=int(st.session_state.tg_eg))
        st.session_state.tg_rent_per = st.number_input("Stellplatz-Miete pro Platz/Monat (€)", 0.0, value=float(st.session_state.tg_rent_per))

    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown("<div class='h2'>Preview: Tabelle / Rechnung</div>", unsafe_allow_html=True)
    st.markdown("<div class='small-muted'>Die Tabelle wird live aus deinen Eingaben erzeugt – so siehst du alles, bevor du exportierst.</div>", unsafe_allow_html=True)

    rows, foot, totals = build_table_rows_full_ui()

    k1, k2, k3, k4 = st.columns(4, gap="large")
    with k1:
        st.metric("BGF", area(totals["sum_bgf"], 0) if totals["sum_bgf"] else "—")
    with k2:
        st.metric("Nutzfläche", area(totals["sum_nf"], 0) if totals["sum_nf"] else "—")
    with k3:
        st.metric("NM / Monat", euro(totals["total_month"], 0) if totals["total_month"] else "—")
    with k4:
        st.metric("NME p.a.", euro(totals["total_year"], 0) if totals["total_year"] else "—")

    header = rows[0]
    body = rows[1:]
    table_as_dicts = [dict(zip(header, r + [""] * (len(header) - len(r)))) for r in body]
    st.dataframe(table_as_dicts, use_container_width=True, hide_index=True)

    if foot:
        st.markdown(f"<div class='small-muted'>Fußnote: {' · '.join(foot)}</div>", unsafe_allow_html=True)

    st.markdown("<div class='small-muted' style='margin-top:10px;'>Wenn fertig: klicke oben auf <b>3) Bilder</b>.</div>", unsafe_allow_html=True)

# ============================================================
# Step 3 — Uploads
# ============================================================
def thumbs_row(files, cols=6, label: str = ""):
    files = [f for f in (files or []) if f]
    if not files:
        return
    if label:
        st.markdown(f"<div class='small-muted' style='margin-top:8px;'>{label}</div>", unsafe_allow_html=True)
    grid = st.columns(cols, gap="small")
    for i, f in enumerate(files):
        with grid[i % cols]:
            st.image(f, use_container_width=True)

ss_init("deckbild", None)
ss_init("visu_imgs", [])
ss_init("flurkarte", None)
ss_init("bauten_imgs", [])
ss_init("floorplans", [])

if st.session_state.step == 3:
    st.markdown("<div class='h2'>3) Bilder Upload</div>", unsafe_allow_html=True)

    upA, upB = st.columns([1.05, 1.0], gap="large")
    with upA:
        deckbild = st.file_uploader("Deckblatt-Bild", ["png", "jpg", "jpeg"], key="deck")
        if deckbild:
            thumbs_row([deckbild], cols=6, label="Deckblatt (Upload)")

        visu_imgs = st.file_uploader(
            "Visualisierungen (mehrere) – automatische Verteilung",
            ["png", "jpg", "jpeg"],
            accept_multiple_files=True,
            key="visus",
        )
        if visu_imgs:
            thumbs_row(visu_imgs, cols=6, label="Visualisierungen (Upload)")

        flurkarte = st.file_uploader("Flurkarte (optional)", ["png", "jpg", "jpeg"], key="flur")
        if flurkarte:
            thumbs_row([flurkarte], cols=6, label="Flurkarte (Upload)")

    with upB:
        bauten_imgs = st.file_uploader(
            "Bautenstand (bis 8 pro Folie)",
            ["png", "jpg", "jpeg"],
            accept_multiple_files=True,
            key="bau",
        )
        if bauten_imgs:
            thumbs_row(bauten_imgs, cols=6, label="Bautenstand (Upload)")

        floorplans = st.file_uploader(
            "Grundrisse (mehrere) – pro Folie 1",
            ["png", "jpg", "jpeg"],
            accept_multiple_files=True,
            key="fp",
        )
        if floorplans:
            thumbs_row(floorplans, cols=6, label="Grundrisse (Upload)")

    st.session_state.deckbild = deckbild
    st.session_state.visu_imgs = visu_imgs or []
    st.session_state.flurkarte = flurkarte
    st.session_state.bauten_imgs = bauten_imgs or []
    st.session_state.floorplans = floorplans or []

    st.markdown("<div class='small-muted' style='margin-top:10px;'>Wenn fertig: klicke oben auf <b>4) Export</b>.</div>", unsafe_allow_html=True)

# ============================================================
# PPTX BUILD — HELPERS
# ============================================================
def build_company_lines_for_businesscard(managing_director: str) -> List[str]:
    lines = []
    if company_name:
        lines.append(company_name)
    if company_street:
        lines.append(company_street)
    if company_zip_city:
        lines.append(company_zip_city)
    if company_phone:
        lines.append(company_phone)
    if company_email:
        lines.append(company_email)
    if company_web:
        lines.append(company_web)
    if managing_director:
        lines.append(managing_director)
    return lines[:9]

def uniq_by_content(upload_list):
    seen = set()
    out = []
    for u in upload_list or []:
        try:
            key = (getattr(u, "name", ""), getattr(u, "size", None))
        except Exception:
            key = (id(u), None)
        if key in seen:
            continue
        seen.add(key)
        out.append(u)
    return out

def try_build_map_with_fallback(lat: float, lng: float, zoom: int, pois: List[Dict]) -> BytesIO:
    try:
        base = gmaps_static_image(center=f"{lat},{lng}", zoom=zoom, maptype="hybrid")
        return overlay_markers_on_static_map(base, lat, lng, zoom, pois, project_color=(224, 5, 24, 255))
    except Exception as e:
        msg = str(e)
        if "403" in msg:
            msg = t("map_403")
        elif "400" in msg:
            msg = t("map_400")
        else:
            msg = f"{t('map_unavailable')} ({msg})"
        return _make_map_placeholder_png(msg, w=1280, h=720)

def build_project_description_text(
    street_name: str, house_no: str, city: str, district: str, projektart: str,
    use_hotel: bool, use_serviced: bool, use_eg_gewerbe: bool, use_tg: bool,
    hotel_units: int, serv_units: int, eg_nf: float,
    hotel_bgf: float, serv_bgf: float, eg_bgf: float,
    hotel_nf: float, serv_nf: float
) -> str:
    addr = f"{street_name} {house_no}, {city} ({district})".strip()
    facts = {
        "Adresse": addr,
        "Projektart": projektart,
        "Nutzungen": ", ".join([x for x, ok in [
            ("Hotel", use_hotel),
            ("Serviced Apartments", use_serviced),
            ("EG-Gewerbe", use_eg_gewerbe),
            ("Tiefgarage/Stellplätze", use_tg),
        ] if ok]) or "—",
        "Hotel Zimmer": int(hotel_units) if use_hotel else 0,
        "Serviced Einheiten": int(serv_units) if use_serviced else 0,
        "EG Nutzfläche (m2)": float(eg_nf) if use_eg_gewerbe else 0.0,
        "BGF gesamt (m2)": float((hotel_bgf if use_hotel else 0) + (serv_bgf if use_serviced else 0) + (eg_bgf if use_eg_gewerbe else 0)),
        "NF gesamt (m2)": float((hotel_nf if use_hotel else 0) + (serv_nf if use_serviced else 0) + (eg_nf if use_eg_gewerbe else 0)),
    }
    if LANG == "de":
        prompt = (
            "Schreibe einen professionellen, bankfähigen Fließtext (1 kurzer Absatz, max. 95–120 Wörter) "
            "für die Exposé-Seite „Vorhabensbeschreibung / Eckdaten“. "
            "Nutze ausschließlich die Daten. Erfinde nichts. Keine Bulletpoints, keine Sternchen.\n\n"
            f"Daten:\n{facts}\n\n"
            "Hinweis: Falls Werte fehlen/0 sind, formuliere neutral ohne Zahlen."
        )
    else:
        prompt = (
            "Write a professional, bank-ready narrative (1 short paragraph, max 95–120 words) "
            "for the exposé page “Project Description / Key Figures”. "
            "Use only the provided data. Do not invent anything. No bullet points, no asterisks.\n\n"
            f"Data:\n{facts}\n\n"
            "Note: If values are missing/0, keep the wording neutral without numbers."
        )
    return sanitize_ai(ai_text(prompt), max_chars=850)

def build_company_about_text_extra(expose_type: str, managing_director: str) -> str:
    facts = {
        "Unternehmen": company_name,
        "Sitz": company_zip_city,
        "Register": company_register,
        "Geschäftsführer": managing_director,
        "Website": company_web,
        "Exposé-Typ": expose_type,
    }
    if LANG == "de":
        prompt = (
            "Schreibe einen kurzen, bankfähigen Zusatzabsatz (max. 70–90 Wörter) "
            "zur Unternehmensbeschreibung. Keine Bulletpoints. Keine erfundenen Zahlen. "
            "Neutral, seriös, passend für ein Immobilien-Exposé.\n\n"
            f"Daten:\n{facts}"
        )
    else:
        prompt = (
            "Write a short, bank-ready extra paragraph (max 70–90 words) "
            "for the company description. No bullet points. Do not invent numbers. "
            "Neutral, professional, suitable for a real estate exposé.\n\n"
            f"Data:\n{facts}"
        )
    return sanitize_ai(ai_text(prompt), max_chars=900)

# ============================================================
# PPTX BUILD
# ============================================================
def build_pptx() -> Tuple[BytesIO, str]:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    W, H = 13.333, 7.5

    BG = PALETTE["BG"]
    LINEC = PALETTE["LINE"]
    ACC = PALETTE["ACC"]
    GREY = PALETTE["GREY"]
    SOFT = PALETTE["SOFT"]
    TEXT = PALETTE["TEXT_DARK"]
    TILE = PALETTE["TILE"]

    logo_png = build_logo_png()

    nowb = datetime.now(ZoneInfo("Europe/Berlin"))
    stand_val = nowb.strftime("%d.%m.%Y") if LANG == "de" else nowb.strftime("%d %b %Y")

    # Layout constants
    D2_LEFT_BAR_W = 0.18
    D2_TOP_H = 1.05
    D2_CONTENT_X = D2_LEFT_BAR_W + 0.22  # minimal mehr Luft links

    RIGHT_MARGIN = 0.35
    CONTENT_W = W - D2_CONTENT_X - RIGHT_MARGIN

    def header2(slide, title_txt: str, subtitle_txt: str = ""):
        set_bg(slide, BG)
        rect(slide, 0, 0, D2_LEFT_BAR_W, H, fill=ACC, line=ACC, lw=0)
        rect(slide, D2_LEFT_BAR_W, 0, W - D2_LEFT_BAR_W, D2_TOP_H, fill=BG, line=LINEC, lw=1)

        # ✅ Titel etwas schmaler, damit unten mehr Raum wirkt
        add_textbox(slide, D2_CONTENT_X, 0.18, 8.75, 0.52, title_txt, size=21.0, bold=True, color=TEXT)
        if subtitle_txt:
            add_textbox(slide, D2_CONTENT_X, 0.70, 8.75, 0.30, subtitle_txt, size=11.0, color=GREY)

        add_logo(slide, logo_png, slide_w=W, x_override=W - 0.55 - 2.00, y_override=0.22, w_override=2.00, h_override=0.70)

    # ✅ KPI: 4 nebeneinander (1x4)
    def kpi_row_1x4(slide, tiles: List[Tuple[str, str]], x0, y0, w, h):
        gapx = 0.20
        cell_w = (w - gapx * 3) / 4
        for i in range(4):
            x = x0 + i * (cell_w + gapx)
            rect(slide, x, y0, cell_w, h, fill=TILE, line=LINEC, lw=1)
            rect(slide, x, y0, 0.08, h, fill=ACC, line=ACC, lw=0)
            label, value = tiles[i] if i < len(tiles) else ("", "—")
            add_textbox(slide, x + 0.18, y0 + 0.14, cell_w - 0.30, 0.30, label, size=10.6, color=GREY, bold=True, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE)
            add_3d_value(slide, x + 0.18, y0 + 0.42, cell_w - 0.30, h - 0.55, value, size=24, main=TEXT, shadow=RGBColor(220, 220, 220), dx=0.02, dy=0.02, bold=False, align=PP_ALIGN.LEFT)

    def company_businesscard_overlay(slide, x, y, w, h, lines: List[str]):
        card = rect(slide, x, y, w, h, fill=TILE, line=LINEC, lw=1)
        _set_shape_fill_transparency(card, alpha=0.12)
        rect(slide, x, y, 0.08, h, fill=ACC, line=ACC, lw=0)
        add_textbox(slide, x + 0.16, y + 0.14, w - 0.26, 0.28, t("company"), size=11.0, bold=True, color=TEXT)
        add_text_autofit(slide, x + 0.16, y + 0.44, w - 0.26, h - 0.56, "\n".join(lines), start_size=11.0, min_size=8.2, color=TEXT, align=PP_ALIGN.LEFT)

    # buffers from session
    deckbild = st.session_state.get("deckbild", None)
    visu_imgs = st.session_state.get("visu_imgs", [])
    flurkarte = st.session_state.get("flurkarte", None)
    bauten_imgs = st.session_state.get("bauten_imgs", [])
    floorplans = st.session_state.get("floorplans", [])

    deck_buf = image_fill_box_no_round(deckbild, 3200, 2100) if deckbild else None
    visu_list_uploads = uniq_by_content([u for u in (visu_imgs or []) if u])
    all_visus = visu_list_uploads[:]

    managing_director = "Geschäftsführer: Dipl.-Ing. Oral Coskun" if LANG == "de" else "Managing Director: Dipl.-Ing. Oral Coskun"

    # KPIs totals
    sum_bgf = (st.session_state.hotel_bgf if st.session_state.use_hotel else 0) + (st.session_state.serv_bgf if st.session_state.use_serviced else 0) + (st.session_state.eg_bgf if st.session_state.use_eg_gewerbe else 0)
    sum_nf = (st.session_state.hotel_nf if st.session_state.use_hotel else 0) + (st.session_state.serv_nf if st.session_state.use_serviced else 0) + (st.session_state.eg_nf if st.session_state.use_eg_gewerbe else 0)
    tg_total = (st.session_state.tg_hotel + st.session_state.tg_serv + st.session_state.tg_eg) if st.session_state.use_tg else 0

    total_month = 0.0
    total_year = 0.0
    if st.session_state.use_hotel:
        total_month += float(st.session_state.hotel_units) * float(st.session_state.hotel_rent_per) if st.session_state.hotel_units and st.session_state.hotel_rent_per else 0.0
        total_year += nme_from_units(st.session_state.hotel_units, st.session_state.hotel_rent_per)
    if st.session_state.use_serviced:
        total_month += float(st.session_state.serv_units) * float(st.session_state.serv_rent_per) if st.session_state.serv_units and st.session_state.serv_rent_per else 0.0
        total_year += nme_from_units(st.session_state.serv_units, st.session_state.serv_rent_per)
    if st.session_state.use_eg_gewerbe:
        total_month += float(st.session_state.eg_nf) * float(st.session_state.eg_rent_per_m2) if st.session_state.eg_nf and st.session_state.eg_rent_per_m2 else 0.0
        total_year += nme_from_area(st.session_state.eg_nf, st.session_state.eg_rent_per_m2)
    if st.session_state.use_tg:
        total_month += float(tg_total) * float(st.session_state.tg_rent_per) if tg_total and st.session_state.tg_rent_per else 0.0
        total_year += nme_from_parking(tg_total, st.session_state.tg_rent_per)

    # ========================================================
    # Slide 1 — Deckblatt (heller)
    # ========================================================
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    header2(s1, st.session_state.projektart, f"{st.session_state.city}")

    rect(s1, D2_CONTENT_X, 1.25, CONTENT_W, 6.00, fill=SOFT, line=LINEC, lw=1)
    add_picture(
        s1, deck_buf,
        D2_CONTENT_X + 0.10, 1.35,
        CONTENT_W - 0.20, 5.80,
        placeholder_text=t("no_image"), placeholder_color=GREY
    )

    info_w, info_h = 5.20, 1.18
    info_x, info_y = D2_CONTENT_X + 0.25, 5.90
    addr_box = rect(s1, info_x, info_y, info_w, info_h, fill=TILE, line=LINEC, lw=1)
    _set_shape_fill_transparency(addr_box, alpha=0.10)
    rect(s1, info_x, info_y, 0.08, info_h, fill=ACC, line=ACC, lw=0)

    addr_deck = build_address(st.session_state.street_name, st.session_state.house_no, include_house("Deckblatt", st.session_state.show_house_on))
    add_textbox(s1, info_x + 0.24, info_y + 0.12, info_w - 0.34, 0.42, addr_deck, size=13.0, bold=True, color=TEXT)
    add_textbox(s1, info_x + 0.24, info_y + 0.52, info_w - 0.34, 0.30, f"{st.session_state.district} · {st.session_state.city}", size=10.8, color=GREY)
    add_textbox(s1, info_x + 0.24, info_y + 0.82, info_w - 0.34, 0.26, f"{t('status_as_of')}: {stand_val}", size=10.2, color=GREY)

    company_businesscard_overlay(
        s1,
        D2_CONTENT_X + CONTENT_W - 3.55, 1.35,
        3.55, 2.25,
        build_company_lines_for_businesscard(managing_director)
    )

    # ========================================================
    # Slide 2 — Eckdaten (✅ KPIs nebeneinander + darunter Tabelle/Text/Bilder groß)
    # ========================================================
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    header2(
        s2,
        t("slide_eckdaten_title"),
        f"{st.session_state.city} · {build_address(st.session_state.street_name, st.session_state.house_no, include_house('Eckdaten', st.session_state.show_house_on))}",
    )

    TOP_Y = 1.28
    GRID_H = 6.05
    PAD = 0.12
    GAP_X = 0.22
    GAP_Y = 0.18

    full_x = D2_CONTENT_X
    full_w = CONTENT_W

    # KPI row
    kpi_h = 1.28
    rect(s2, full_x, TOP_Y, full_w, kpi_h, fill=SOFT, line=LINEC, lw=1)

    kpi_row_1x4(
        s2,
        [
            ("BGF", area(sum_bgf, 0) if sum_bgf else "—"),
            ("Nutzfläche" if LANG == "de" else "Net Area", area(sum_nf, 0) if sum_nf else "—"),
            ("NM / Monat" if LANG == "de" else "Net / Month", euro(total_month, 0) if total_month else "—"),
            ("NME p.a." if LANG == "de" else "Annual Net", euro(total_year, 0) if total_year else "—"),
        ],
        x0=full_x + PAD, y0=TOP_Y + PAD, w=full_w - 2 * PAD, h=kpi_h - 2 * PAD
    )

    # Below KPIs: 2 columns (links: Text+Tabelle, rechts: Bilder groß)
    below_y = TOP_Y + kpi_h + GAP_Y
    below_h = GRID_H - kpi_h - GAP_Y

    left_w = 7.15
    right_w = full_w - left_w - GAP_X
    left_x = full_x
    right_x = full_x + left_w + GAP_X

    rect(s2, left_x, below_y, left_w, below_h, fill=SOFT, line=LINEC, lw=1)
    rect(s2, right_x, below_y, right_w, below_h, fill=SOFT, line=LINEC, lw=1)

    # Left top: Description
    desc_h = 1.55
    desc_x = left_x + PAD
    desc_y = below_y + PAD
    desc_w = left_w - 2 * PAD

    rect(s2, desc_x, desc_y, desc_w, desc_h, fill=TILE, line=LINEC, lw=1)
    rect(s2, desc_x, desc_y, 0.08, desc_h, fill=ACC, line=ACC, lw=0)

    add_textbox(
        s2, desc_x + 0.16, desc_y + 0.12, desc_w - 0.26, 0.28,
        (t("desc_title") if LANG == "de" else t("desc_title_en")),
        size=11.2, bold=True, color=TEXT, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE
    )

    desc_text = build_project_description_text(
        st.session_state.street_name, st.session_state.house_no, st.session_state.city, st.session_state.district,
        st.session_state.projektart,
        st.session_state.use_hotel, st.session_state.use_serviced, st.session_state.use_eg_gewerbe, st.session_state.use_tg,
        st.session_state.hotel_units, st.session_state.serv_units, st.session_state.eg_nf,
        st.session_state.hotel_bgf, st.session_state.serv_bgf, st.session_state.eg_bgf,
        st.session_state.hotel_nf, st.session_state.serv_nf
    )

    # ✅ Blocksatz
    add_text_autofit(
        s2, desc_x + 0.16, desc_y + 0.44, desc_w - 0.26, desc_h - 0.56,
        desc_text, start_size=9.6, min_size=7.8, color=TEXT, align=PP_ALIGN.JUSTIFY, v_anchor=MSO_ANCHOR.TOP
    )

    # Left bottom: Table (größer)
    rows, foot, _tot = build_table_rows_full_ui()

    table_x = left_x + PAD
    table_y = desc_y + desc_h + GAP_Y
    table_w = left_w - 2 * PAD
    table_h = below_h - (table_y - below_y) - PAD - 0.22  # Raum für Fußnote

    rect(s2, table_x, table_y, table_w, table_h, fill=TILE, line=LINEC, lw=1)
    add_table(
        s2,
        x=table_x + 0.06, y=table_y + 0.06,
        w=table_w - 0.12, h=table_h - 0.12,
        rows=rows,
        header_fill=ACC_RED, header_text=RGBColor(255, 255, 255),
        zebra_a=RGBColor(255, 255, 255), zebra_b=RGBColor(248, 248, 248),
        text_color=RGBColor(20, 20, 20), border_hex="D0D0D0"
    )

    if foot:
        add_textbox(
            s2, table_x, table_y + table_h + 0.06, table_w, 0.22,
            " · ".join(foot),
            size=9.0, color=GREY, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE, pad=6
        )

    # Right: Images bigger (Deckblatt + 1 Visualisierung)
    img_pad = PAD
    inner_rx = right_x + img_pad
    inner_ry = below_y + img_pad
    inner_rw = right_w - 2 * img_pad
    inner_rh = below_h - 2 * img_pad
    img_gap = 0.18
    each_h = (inner_rh - img_gap) / 2

    rect(s2, inner_rx, inner_ry, inner_rw, each_h, fill=TILE, line=LINEC, lw=1)
    add_textbox(s2, inner_rx + 0.12, inner_ry + 0.10, inner_rw - 0.24, 0.22,
                ("Deckblatt" if LANG == "de" else "Cover"), size=9.2, color=GREY, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE)
    add_picture(s2, deck_buf, inner_rx + 0.06, inner_ry + 0.36, inner_rw - 0.12, each_h - 0.42,
                placeholder_text=t("no_image"), placeholder_color=GREY)

    v2 = image_fill_box_no_round(all_visus[0], 3200, 1800) if len(all_visus) >= 1 else None
    rect(s2, inner_rx, inner_ry + each_h + img_gap, inner_rw, each_h, fill=TILE, line=LINEC, lw=1)
    add_textbox(s2, inner_rx + 0.12, inner_ry + each_h + img_gap + 0.10, inner_rw - 0.24, 0.22,
                t("caption_visu"), size=9.2, color=GREY, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE)
    add_picture(s2, v2, inner_rx + 0.06, inner_ry + each_h + img_gap + 0.36, inner_rw - 0.12, each_h - 0.42,
                placeholder_text=t("no_image"), placeholder_color=GREY)

    # ========================================================
    # Slide 3/4 — Macro/Micro
    # ========================================================
    lat, lng, _ = geocode(full_address_for_maps(st.session_state.street_name, st.session_state.house_no, st.session_state.city))
    macro_pois = pick_pois_for_macro(lat, lng)
    micro_pois = pick_pois_for_micro(lat, lng)

    def info_left_map_right(slide, title_txt, sub_txt, zoom, pois, prompt_txt):
        header2(slide, title_txt, sub_txt)

        left_w = 5.85
        gap_x = 0.22
        right_x = D2_CONTENT_X + left_w + gap_x
        right_w = CONTENT_W - left_w - gap_x

        # left column
        rect(slide, D2_CONTENT_X, 1.35, left_w, 5.90, fill=SOFT, line=LINEC, lw=1)
        rect(slide, D2_CONTENT_X + 0.14, 1.53, left_w - 0.28, 2.92, fill=TILE, line=LINEC, lw=1)

        txt = sanitize_ai(ai_text(prompt_txt), max_chars=1600)
        # ✅ Blocksatz
        add_text_autofit(slide, D2_CONTENT_X + 0.26, 1.64, left_w - 0.52, 2.70, txt,
                         start_size=9.6, min_size=7.0, color=TEXT, align=PP_ALIGN.JUSTIFY)

        list_x = D2_CONTENT_X + 0.14
        list_y = 4.62
        list_w = left_w - 0.28
        legend_h = 0.22
        legend_gap = 0.05
        list_h = 2.63 - (legend_h + legend_gap)
        rect(slide, list_x, list_y, list_w, list_h, fill=TILE, line=LINEC, lw=1)
        draw_poi_list_vertical(slide, list_x, list_y, list_w, list_h, pois, PALETTE)
        add_textbox(slide, list_x, list_y + list_h + legend_gap, list_w, legend_h,
                    t("legend_dist"), size=8.6, color=GREY, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE, pad=6)

        # right map (standard: 1 map)
        rect(slide, right_x, 1.35, right_w, 5.90, fill=SOFT, line=LINEC, lw=1)
        mp = try_build_map_with_fallback(lat, lng, zoom=zoom, pois=pois)
        add_picture(slide, mp, right_x + 0.10, 1.45, right_w - 0.20, 5.70)

    # Macro slide (✅ weiter weg -> Berlin/City erkennbarer: Zoom runter)
    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    macro_prompt = (
        f"Erstelle einen bankentauglichen Zusatztext zur Makrolage (120–170 Wörter) "
        f"für {build_address(st.session_state.street_name, st.session_state.house_no, True)}, {st.session_state.city}. "
        f"Fokus: Einbindung in Stadt/Region, überregionale Anbindung (Straße/Schiene), Umfeld. Keine erfundenen Zahlen."
    ) if LANG == "de" else (
        f"Write a bank-ready macro location text (120–170 words) for "
        f"{build_address(st.session_state.street_name, st.session_state.house_no, True)}, {st.session_state.city}. "
        f"Focus: regional context, connectivity (road/rail), surroundings. No invented numbers."
    )
    info_left_map_right(
        s3,
        t("slide_macro_title"),
        f"{st.session_state.city} · {build_address(st.session_state.street_name, st.session_state.house_no, include_house('Makro', st.session_state.show_house_on))}",
        zoom=12,  # ✅ weiter weg
        pois=macro_pois,
        prompt_txt=macro_prompt
    )

    # Micro slide (✅ zusätzliches Bild ohne Distanzmarkierung, gleiche Höhe)
    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    header2(
        s4,
        t("slide_micro_title"),
        f"{st.session_state.city} · {build_address(st.session_state.street_name, st.session_state.house_no, include_house('Mikro', st.session_state.show_house_on))}",
    )

    left_w = 5.85
    gap_x = 0.22
    right_x = D2_CONTENT_X + left_w + gap_x
    right_w = CONTENT_W - left_w - gap_x

    # left
    rect(s4, D2_CONTENT_X, 1.35, left_w, 5.90, fill=SOFT, line=LINEC, lw=1)
    rect(s4, D2_CONTENT_X + 0.14, 1.53, left_w - 0.28, 2.92, fill=TILE, line=LINEC, lw=1)

    micro_prompt = (
        f"Erstelle einen bankentauglichen Zusatztext zur Mikrolage (120–170 Wörter) "
        f"für {build_address(st.session_state.street_name, st.session_state.house_no, True)}, {st.session_state.city} ({st.session_state.district}). "
        f"Fokus: Nahversorgung, ÖPNV, Umfeld, Nutzungsqualität. Keine erfundenen Zahlen."
    ) if LANG == "de" else (
        f"Write a bank-ready micro location text (120–170 words) for "
        f"{build_address(st.session_state.street_name, st.session_state.house_no, True)}, {st.session_state.city} ({st.session_state.district}). "
        f"Focus: amenities, transit, neighborhood quality. No invented numbers."
    )
    txt = sanitize_ai(ai_text(micro_prompt), max_chars=1600)
    add_text_autofit(s4, D2_CONTENT_X + 0.26, 1.64, left_w - 0.52, 2.70, txt,
                     start_size=9.6, min_size=7.0, color=TEXT, align=PP_ALIGN.JUSTIFY)

    list_x = D2_CONTENT_X + 0.14
    list_y = 4.62
    list_w = left_w - 0.28
    legend_h = 0.22
    legend_gap = 0.05
    list_h = 2.63 - (legend_h + legend_gap)
    rect(s4, list_x, list_y, list_w, list_h, fill=TILE, line=LINEC, lw=1)
    draw_poi_list_vertical(s4, list_x, list_y, list_w, list_h, micro_pois, PALETTE)
    add_textbox(s4, list_x, list_y + list_h + legend_gap, list_w, legend_h,
                t("legend_dist"), size=8.6, color=GREY, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE, pad=6)

    # right: two maps side-by-side (marked + plain), SAME HEIGHT as before
    rect(s4, right_x, 1.35, right_w, 5.90, fill=SOFT, line=LINEC, lw=1)

    zoom_micro = 17
    map_h = 5.70
    map_y = 1.45
    map_x = right_x + 0.10
    map_w = right_w - 0.20
    map_gap = 0.14
    each_w = (map_w - map_gap) / 2

    # left map: marked
    marked = try_build_map_with_fallback(lat, lng, zoom=zoom_micro, pois=micro_pois)
    rect(s4, map_x, map_y, each_w, map_h, fill=TILE, line=LINEC, lw=1)
    add_textbox(s4, map_x + 0.10, map_y + 0.08, each_w - 0.20, 0.22, t("map_marked"), size=9.0, color=GREY, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE)
    add_picture(s4, marked, map_x + 0.06, map_y + 0.34, each_w - 0.12, map_h - 0.40)

    # right map: plain (no markers)
    try:
        plain = gmaps_static_image(center=f"{lat},{lng}", zoom=zoom_micro, maptype="hybrid")
    except Exception as e:
        plain = _make_map_placeholder_png(f"{t('map_unavailable')} ({e})", w=1280, h=720)

    rect(s4, map_x + each_w + map_gap, map_y, each_w, map_h, fill=TILE, line=LINEC, lw=1)
    add_textbox(s4, map_x + each_w + map_gap + 0.10, map_y + 0.08, each_w - 0.20, 0.22, t("map_plain"), size=9.0, color=GREY, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE)
    add_picture(s4, plain, map_x + each_w + map_gap + 0.06, map_y + 0.34, each_w - 0.12, map_h - 0.40)

    # ========================================================
    # Flurkarte
    # ========================================================
    if flurkarte:
        s5 = prs.slides.add_slide(prs.slide_layouts[6])
        header2(s5, t("plot_map_title"), f"{st.session_state.city} · {build_address(st.session_state.street_name, st.session_state.house_no, include_house('Flurkarte', st.session_state.show_house_on))}")
        rect(s5, D2_CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
        pic = image_fill_box_no_round(flurkarte, 3600, 2200)
        add_picture(s5, pic, D2_CONTENT_X + 0.10, 1.45, CONTENT_W - 0.20, 5.70)

    # ========================================================
    # Galleries
    # ========================================================
    def gallery_construction(title_txt: str, uploads: List):
        if not uploads:
            return
        imgs = [u for u in uploads if u]
        while imgs:
            s = prs.slides.add_slide(prs.slide_layouts[6])
            header2(s, title_txt, f"{st.session_state.city} · {st.session_state.projektart}")
            rect(s, D2_CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)

            batch = imgs[:8]
            imgs = imgs[8:]
            n = len(batch)
            x0, y0 = D2_CONTENT_X + 0.10, 1.45
            area_w, area_h = CONTENT_W - 0.20, 5.70
            gapg = 0.18

            if n <= 3:
                cols, rowsN = n, 1
            elif n == 4:
                cols, rowsN = 2, 2
            elif n in (5, 6):
                cols, rowsN = 3, 2
            else:
                cols, rowsN = 4, 2

            cell_w = (area_w - gapg * (cols - 1)) / cols
            cell_h = (area_h - gapg * (rowsN - 1)) / rowsN

            for i in range(n):
                r = i // cols
                c = i % cols
                if r == rowsN - 1:
                    last_row_count = n - (cols * (rowsN - 1))
                    shift = (((cols - last_row_count) * (cell_w + gapg)) / 2.0) if last_row_count < cols else 0.0
                else:
                    shift = 0.0
                x = x0 + c * (cell_w + gapg) + shift
                y = y0 + r * (cell_h + gapg)
                rect(s, x, y, cell_w, cell_h, fill=TILE, line=LINEC, lw=1)
                pic = image_fill_box_no_round(batch[i], 2800, 1600)
                add_picture(s, pic, x + 0.06, y + 0.06, cell_w - 0.12, cell_h - 0.12)

    # ✅ Visualisierung: Deckblatt-Bild größer sichtbar (Hero)
    def gallery_visuals_hero(title_txt: str, deck: Optional[BytesIO], uploads: List):
        vis = []
        if deck:
            vis.append(deck)
        for u in uploads or []:
            if u:
                b = image_fill_box_no_round(u, 2800, 1600)
                if b:
                    vis.append(b)
        if not vis:
            return

        # First slide: Hero deck (groß) + grid unten
        s = prs.slides.add_slide(prs.slide_layouts[6])
        header2(s, title_txt, f"{st.session_state.city} · {st.session_state.projektart}")
        rect(s, D2_CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)

        x0, y0 = D2_CONTENT_X + 0.10, 1.45
        area_w, area_h = CONTENT_W - 0.20, 5.70
        hero_h = 3.25
        gapg = 0.18

        hero = vis[0]
        rect(s, x0, y0, area_w, hero_h, fill=TILE, line=LINEC, lw=1)
        add_picture(s, hero, x0 + 0.06, y0 + 0.06, area_w - 0.12, hero_h - 0.12,
                    placeholder_text=t("no_image"), placeholder_color=GREY)

        rest = vis[1:7]  # up to 6 more on first slide
        if rest:
            grid_y = y0 + hero_h + gapg
            grid_h = area_h - hero_h - gapg
            cols = 3 if len(rest) >= 3 else len(rest)
            rowsN = 2 if len(rest) > cols else 1
            cell_w = (area_w - gapg * (cols - 1)) / cols
            cell_h = (grid_h - gapg * (rowsN - 1)) / rowsN

            for i, buf in enumerate(rest):
                r = i // cols
                c = i % cols
                x = x0 + c * (cell_w + gapg)
                y = grid_y + r * (cell_h + gapg)
                rect(s, x, y, cell_w, cell_h, fill=TILE, line=LINEC, lw=1)
                add_picture(s, buf, x + 0.06, y + 0.06, cell_w - 0.12, cell_h - 0.12)

        # Remaining visuals in normal grid slides
        remaining = vis[7:]
        while remaining:
            sN = prs.slides.add_slide(prs.slide_layouts[6])
            header2(sN, title_txt, f"{st.session_state.city} · {st.session_state.projektart}")
            rect(sN, D2_CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)

            batch = remaining[:8]
            remaining = remaining[8:]
            n = len(batch)
            x0b, y0b = D2_CONTENT_X + 0.10, 1.45
            area_wb, area_hb = CONTENT_W - 0.20, 5.70
            gapb = 0.18

            if n <= 3:
                cols, rowsN = n, 1
            elif n == 4:
                cols, rowsN = 2, 2
            elif n in (5, 6):
                cols, rowsN = 3, 2
            else:
                cols, rowsN = 4, 2

            cell_w = (area_wb - gapb * (cols - 1)) / cols
            cell_h = (area_hb - gapb * (rowsN - 1)) / rowsN

            for i in range(n):
                r = i // cols
                c = i % cols
                x = x0b + c * (cell_w + gapb)
                y = y0b + r * (cell_h + gapb)
                rect(sN, x, y, cell_w, cell_h, fill=TILE, line=LINEC, lw=1)
                add_picture(sN, batch[i], x + 0.06, y + 0.06, cell_w - 0.12, cell_h - 0.12)

    if bauten_imgs:
        gallery_construction(t("gallery_construction"), bauten_imgs)

    if deck_buf or all_visus:
        gallery_visuals_hero(t("gallery_visuals"), deck_buf, all_visus)

    # Floorplans
    if floorplans:
        for fp in floorplans:
            s = prs.slides.add_slide(prs.slide_layouts[6])
            header2(s, t("floorplan_title"), f"{st.session_state.city} · {build_address(st.session_state.street_name, st.session_state.house_no, include_house('Grundriss', st.session_state.show_house_on))}")
            rect(s, D2_CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
            rect(s, D2_CONTENT_X + 0.10, 1.45, CONTENT_W - 0.20, 5.70, fill=TILE, line=LINEC, lw=1)
            pic = image_fill_box_no_round(fp, 3600, 2200)
            add_picture(s, pic, D2_CONTENT_X + 0.16, 1.51, CONTENT_W - 0.32, 5.58)

    # Last slide
    def header_last(slide, title_txt: str, subtitle_txt: str = ""):
        set_bg(slide, BG)
        rect(slide, 0, 0, D2_LEFT_BAR_W, H, fill=ACC, line=ACC, lw=0)
        rect(slide, D2_LEFT_BAR_W, 0, W - D2_LEFT_BAR_W, D2_TOP_H, fill=BG, line=LINEC, lw=1)
        add_textbox(slide, D2_CONTENT_X, 0.18, 8.75, 0.52, title_txt, size=19.5, bold=True, color=TEXT)
        if subtitle_txt:
            add_textbox(slide, D2_CONTENT_X, 0.70, 8.75, 0.30, subtitle_txt, size=11.0, color=GREY)
        add_logo(slide, logo_png, slide_w=W, x_override=W - 0.55 - 2.00, y_override=0.22, w_override=2.00, h_override=0.70)

    org_left_text_de = (
        "Cosimo Investment Group GmbH ist ein inhabergeführtes Familienunternehmen mit Sitz in Duisburg "
        "und seit 1995 erfolgreich im deutschen Immobilienmarkt tätig. Hauptgesellschafter und Geschäftsführer "
        "ist Herr Dipl.-Ing. Oral Coskun.\n\n"
        "Der Tätigkeitsschwerpunkt der Unternehmensgruppe liegt im Ankauf, der Planung, Projektentwicklung, "
        "baulichen Umsetzung sowie der mittel- bis langfristigen Bestandshaltung von Wohn- und Gewerbeimmobilien. "
        "Ergänzend erfolgt der Verkauf ausgewählter Projekte nach Fertigstellung.\n\n"
        "Die Cosimo Group deckt wesentliche Wertschöpfungsstufen gruppenintern ab – von der Projektentwicklung "
        "und Ingenieurleistung über die Bauausführung bis hin zum Asset- und Property-Management."
    )
    org_left_text_en = (
        "Cosimo Investment Group GmbH is an owner-managed family company headquartered in Duisburg and has been "
        "successfully active in the German real estate market since 1995. The main shareholder and managing director "
        "is Mr. Dipl.-Ing. Oral Coskun.\n\n"
        "The group’s core activities cover acquisitions, planning, project development, construction execution, and "
        "the medium- to long-term holding of residential and commercial real estate.\n\n"
        "Cosimo Group covers key stages of the value chain in-house – from development and engineering services to "
        "construction and asset/property management."
    )

    org_text_base = org_left_text_de if LANG == "de" else org_left_text_en
    org_text_extra = build_company_about_text_extra(st.session_state.expose_type, managing_director)
    org_text = (org_text_base + "\n\n" + org_text_extra).strip()

    org_diagram_buf = load_org_diagram()
    ref_imgs_bufs = load_ref_images()

    s_last = prs.slides.add_slide(prs.slide_layouts[6])
    header_last(s_last, t("org_title"), f"{company_name}")

    M = 0.70
    full_w = W - 2 * M
    content_y = 1.30
    content_h = 6.05
    top_y = content_y
    top_h = 3.55
    gapc = 0.24
    col_w = (full_w - gapc) / 2
    left_x = M
    right_x = M + col_w + gapc

    rect(s_last, left_x, top_y, col_w, top_h, fill=SOFT, line=LINEC, lw=1)
    rect(s_last, right_x, top_y, col_w, top_h, fill=SOFT, line=LINEC, lw=1)

    pad_in = 0.14
    add_text_autofit(
        s_last,
        left_x + pad_in, top_y + pad_in,
        col_w - 2 * pad_in, top_h - 2 * pad_in,
        org_text,
        start_size=10.0, min_size=7.0, color=TEXT, align=PP_ALIGN.JUSTIFY  # ✅ Blocksatz
    )

    if org_diagram_buf:
        dimg = image_fill_box_no_round(org_diagram_buf, 3000, 1800)
        inner_pad = 0.10
        rect(s_last, right_x + inner_pad, top_y + inner_pad, col_w - 2 * inner_pad, top_h - 2 * inner_pad, fill=TILE, line=LINEC, lw=1)
        add_picture(s_last, dimg, right_x + inner_pad + 0.05, top_y + inner_pad + 0.05, col_w - 2 * inner_pad - 0.10, top_h - 2 * inner_pad - 0.10)
    else:
        add_textbox(s_last, right_x + pad_in, top_y + (top_h / 2) - 0.25, col_w - 2 * pad_in, 0.5,
                    t("org_diag_missing"), size=12.0, color=GREY, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)

    ref_y = top_y + top_h + 0.22
    ref_h = (content_y + content_h) - ref_y
    ref_x = M
    ref_w = full_w
    gap2 = 0.22
    card_w = (ref_w - 3 * gap2) / 4
    card_h = ref_h

    for i in range(4):
        x = ref_x + i * (card_w + gap2)
        y = ref_y
        rect(s_last, x, y, card_w, card_h, fill=SOFT, line=LINEC, lw=1)
        pad_card = 0.12
        rect(s_last, x + pad_card, y + pad_card, card_w - 2 * pad_card, card_h - 2 * pad_card, fill=TILE, line=LINEC, lw=1)
        img_buf = ref_imgs_bufs[i] if i < len(ref_imgs_bufs) else None
        if img_buf:
            pic = image_fill_box_no_round(img_buf, 2400, 1500)
            pad_img = 0.05
            add_picture(s_last, pic, x + pad_card + pad_img, y + pad_card + pad_img, (card_w - 2 * pad_card) - 2 * pad_img, (card_h - 2 * pad_card) - 2 * pad_img)
        else:
            add_textbox(s_last, x + pad_card, y + (card_h / 2) - 0.2, card_w - 2 * pad_card, 0.4,
                        t("no_image"), size=10.5, color=GREY, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)

    out = BytesIO()
    prs.save(out)
    out.seek(0)
    fname = f"Expose_{sanitize_filename(st.session_state.street_name)}_Merged.pptx"
    return out, fname

# ============================================================
# Step 4 — Export
# ============================================================
LANG = "de" if st.session_state.ppt_lang == "Deutsch" else "en"

if st.session_state.step == 4:
    st.markdown("<div class='h2'>4) Export</div>", unsafe_allow_html=True)
    st.markdown("<div class='small-muted'>Erstellt die PowerPoint und bietet sie direkt als Download an.</div>", unsafe_allow_html=True)

    cL, cR = st.columns([1.2, 1.0], gap="large")
    with cL:
        if st.button("📥 PowerPoint erstellen", use_container_width=True):
            try:
                pptx_bytes, fname = build_pptx()
                st.success("PPTX erstellt.")
                st.download_button(
                    "⬇️ Exposé (PPTX) herunterladen",
                    pptx_bytes,
                    file_name=fname,
                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                    use_container_width=True,
                )
            except Exception as e:
                st.error(f"Erstellung fehlgeschlagen: {e}")

    with cR:
        st.markdown(
            "<div class='small-muted'>Hinweis: Inhalte werden aus deinen Eingaben erzeugt. "
            "Wenn Karten nicht verfügbar sind, wird automatisch ein Platzhalterbild genutzt.</div>",
            unsafe_allow_html=True,
        )

st.markdown("</div>", unsafe_allow_html=True)
