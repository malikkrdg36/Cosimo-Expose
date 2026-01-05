# app.py — Cosimo Exposé Studio (LOGIN + Premium UI + PPTX im “PDF-Style” leicht dunkler)
# -----------------------------------------------------------------------------
# Start:
#   cd /Users/malik/Documents/expose_generator
#   streamlit run app.py
#
# ENV (required):
#   OPENAI_API_KEY
#   GOOGLE_MAPS_API_KEY
#
# Assets (same folder as app.py):
#   ./assets/logo.png (or .jpg/.jpeg)
#   ./assets/organigramm.png (or .jpg/.jpeg)
#   ./assets/ref1.png ... ref4.png (optional)

import os
import re
import math
import time
import requests
import streamlit as st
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
# PAGE CONFIG (only once!)
# ============================================================
st.set_page_config(
    page_title="Cosimo Exposé Studio",
    page_icon="🟥",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ============================================================
# LOGIN GATE — SINGLE USER
# ============================================================
LOGIN_USER = "cosimo"
LOGIN_PASS = "cs"

if "cosimo_logged_in" not in st.session_state:
    st.session_state.cosimo_logged_in = False
if "cosimo_failed" not in st.session_state:
    st.session_state.cosimo_failed = 0
if "cosimo_lock_until" not in st.session_state:
    st.session_state.cosimo_lock_until = 0.0


def cosimo_login():
    st.markdown(
        """
        <style>
        section[data-testid="stSidebar"] {display:none !important;}
        div[data-testid="collapsedControl"] {display:none !important;}
        .stApp { background:#5d5d5d; }

        .login-card{
          max-width:420px; margin:120px auto; padding:34px; border-radius:18px;
          background:linear-gradient(180deg,#6b6b6b,#727272);
          box-shadow:0 28px 80px rgba(0,0,0,.35);
          border:1px solid rgba(255,255,255,.14);
          text-align:center;
        }
        .login-title{ color:white; font-size:26px; font-weight:900; letter-spacing:-0.02em; margin-bottom:6px; }
        .login-sub{ color:rgba(255,255,255,.75); font-size:13px; margin-bottom:24px; }

        .stTextInput input{
          border-radius:14px !important;
          background:rgba(255,255,255,.95) !important;
          font-weight:700; color:#111;
        }
        .stButton button{
          border-radius:14px !important;
          background:#E00518 !important;
          color:white !important;
          font-weight:900 !important;
          border:1px solid rgba(224,5,24,.6) !important;
          padding:0.75rem 1rem !important;
          box-shadow:0 18px 45px rgba(224,5,24,.28);
        }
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
# ENV / API (no debug text)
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
# UI THEME (Premium: dark outer + light workspace 1 step darker than pure white)
# ============================================================
UI_BG = "#5d5d5d"          # outer background (requested)
UI_SHELL = "#ececec"       # one step darker than "hell"
UI_CARD = "#ffffff"
UI_LINE = "rgba(0,0,0,0.10)"
UI_TEXT = "#111111"
UI_MUTED = "rgba(0,0,0,0.60)"
UI_ACC = "#E00518"
UI_ACC_SOFT = "rgba(224,5,24,0.10)"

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
        padding-top: 1.1rem !important;
        padding-bottom: 2.2rem !important;
        max-width: 1180px !important;
      }}

      .cos-shell {{
        background: {UI_SHELL};
        border-radius: 18px;
        border: 1px solid rgba(255,255,255,0.10);
        box-shadow: 0 30px 90px rgba(0,0,0,0.30);
        padding: 18px 18px 14px 18px;
      }}

      .pdf-head {{
        display:flex; justify-content:space-between; align-items:flex-start;
        gap:16px; padding: 2px 6px 10px 6px;
      }}
      .pdf-title {{
        font-size: 26px; font-weight: 950; letter-spacing: -0.03em; margin:0; color:{UI_TEXT};
      }}
      .pdf-sub {{
        margin-top: 5px; font-size: 13px; color:{UI_MUTED};
      }}
      .pdf-rule {{
        height: 3px; width: 100%;
        background: {UI_ACC};
        border-radius: 99px;
        margin: 8px 0 14px 0;
        box-shadow: 0 8px 18px rgba(224,5,24,0.18);
      }}

      .stepbar {{
        display:flex; gap:10px; flex-wrap:wrap; margin: 8px 0 14px 0;
      }}
      .stepchip {{
        display:inline-flex; align-items:center; gap:10px;
        padding: 10px 14px;
        border-radius: 999px;
        border: 1px solid {UI_LINE};
        background: rgba(255,255,255,0.70);
        color: {UI_TEXT};
        font-weight: 900;
      }}
      .stepchip-active {{
        background: {UI_ACC_SOFT};
        border: 1px solid rgba(224,5,24,0.35);
      }}
      .dot {{
        width:10px; height:10px; border-radius:999px; background:{UI_ACC};
        box-shadow: 0 0 0 4px rgba(224,5,24,0.12);
      }}

      .card {{
        background: {UI_CARD};
        border: 1px solid {UI_LINE};
        border-radius: 14px;
        box-shadow: 0 12px 30px rgba(0,0,0,0.08);
        padding: 14px;
      }}
      .card-title {{
        font-weight: 950;
        font-size: 14px;
        margin: 0 0 10px 0;
        color: {UI_TEXT};
      }}
      .card-topline {{
        height: 4px;
        width: 100%;
        background: {UI_ACC};
        border-radius: 99px;
        margin: 0 0 12px 0;
      }}

      .stButton > button,
      .stDownloadButton > button {{
        border-radius: 14px !important;
        border: 1px solid rgba(224,5,24,0.55) !important;
        background: {UI_ACC} !important;
        color: white !important;
        font-weight: 950 !important;
        padding: 0.80rem 1rem !important;
        box-shadow: 0 16px 45px rgba(224,5,24,0.22);
      }}

      .stTextInput input, .stNumberInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {{
        border-radius: 14px !important;
        border: 1px solid rgba(0,0,0,0.12) !important;
        background: rgba(255,255,255,0.98) !important;
        color: #111 !important;
        font-weight: 650 !important;
      }}
      .stTextInput label, .stNumberInput label, .stTextArea label, .stSelectbox label {{
        color: {UI_TEXT} !important;
        font-weight: 850 !important;
      }}
      .stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus {{
        outline: none !important;
        border: 1px solid rgba(224,5,24,0.65) !important;
        box-shadow: 0 0 0 4px rgba(224,5,24,0.16) !important;
      }}

      div[data-testid="stDataFrame"] {{
        border-radius: 14px;
        overflow: hidden;
        border: 1px solid rgba(0,0,0,0.10);
        box-shadow: 0 12px 30px rgba(0,0,0,0.06);
        background: white;
      }}

      .small-muted {{ color:{UI_MUTED}; font-size: 12px; }}
      hr {{ border:none; height:1px; background:{UI_LINE}; margin:14px 0; }}
    </style>
    """,
    unsafe_allow_html=True,
)

NBSP = "\u00A0"

# ============================================================
# ASSETS
# ============================================================
ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets") if "__file__" in globals() else "assets"


def get_logo_path_ui() -> Optional[str]:
    for ext in ("png", "jpg", "jpeg"):
        p = os.path.join(ASSETS_DIR, f"logo.{ext}")
        if os.path.exists(p):
            return p
    return None


def to_png_bytes_from_path(path: str) -> Optional[BytesIO]:
    if not path or not os.path.exists(path):
        return None
    try:
        img = PILImage.open(path).convert("RGBA")
        buf = BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        return buf
    except Exception:
        return None


def build_logo_png() -> Optional[BytesIO]:
    for ext in ("png", "jpg", "jpeg"):
        p = os.path.join(ASSETS_DIR, f"logo.{ext}")
        b = to_png_bytes_from_path(p)
        if b:
            return b
    return None


def load_org_diagram() -> Optional[BytesIO]:
    for ext in ("png", "jpg", "jpeg"):
        p = os.path.join(ASSETS_DIR, f"organigramm.{ext}")
        b = to_png_bytes_from_path(p)
        if b:
            return b
    return None


def load_ref_images() -> List[BytesIO]:
    out: List[BytesIO] = []
    for i in range(1, 5):
        found = None
        for ext in ("png", "jpg", "jpeg"):
            p = os.path.join(ASSETS_DIR, f"ref{i}.{ext}")
            b = to_png_bytes_from_path(p)
            if b:
                found = b
                break
        if found:
            out.append(found)
    return out


# ============================================================
# SESSION HELPERS
# ============================================================
def ss_init(key, value):
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# TRANSLATIONS
# ============================================================
T = {
    "de": {
        "status_as_of": "Stand",
        "slide_cover": "Exposé",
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
        "legend_dist": "Legende: 1–6 entsprechen der Distanzliste.",
        "org_diag_missing": "Organigramm fehlt in /assets/organigramm.*",
        "map_unavailable": "Karte aktuell nicht verfügbar.",
        "map_403": "Google Maps: 403 (Billing/Restriktionen/Key)",
        "map_400": "Google Maps: 400 (Parameter/Size/Zoom)",
    },
    "en": {
        "status_as_of": "Status as of",
        "slide_cover": "Exposé",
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
        "legend_dist": "Legend: 1–6 correspond to the distance list.",
        "org_diag_missing": "Org chart missing in /assets/organigramm.*",
        "map_unavailable": "Map currently unavailable.",
        "map_403": "Google Maps: 403 (Billing/Restrictions/Key)",
        "map_400": "Google Maps: 400 (Params/Size/Zoom)",
    },
}

# Default values
ss_init("ppt_lang", "Deutsch")
LANG = "de" if st.session_state.ppt_lang == "Deutsch" else "en"


def t(key: str) -> str:
    return T[LANG].get(key, key)


# ============================================================
# FORMAT HELPERS
# ============================================================
def num_de(v: float, decimals=0, suffix="") -> str:
    fmt = f"{v:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")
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
    s = (s or "").strip().replace("ß", "ss")
    s = re.sub(r"[^\w\- ]+", "", s, flags=re.U)
    s = re.sub(r"\s+", "_", s).strip("_")
    return s or "Expose"


def ellipsize(s: str, max_len: int) -> str:
    s = (s or "").strip()
    return s if len(s) <= max_len else s[: max(0, max_len - 1)].rstrip() + "…"


# ============================================================
# IMAGE HELPERS (no stretching)
# ============================================================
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


def image_fill_box(uploaded_or_buf, target_w=2600, target_h=1600) -> Optional[BytesIO]:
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


def sanitize_ai(text: str, max_chars: int = 1400) -> str:
    t0 = (text or "").strip()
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
    street_name = (street_name or "").strip()
    house_no = (house_no or "").strip()
    if include_house_flag and house_no:
        return f"{street_name}{NBSP}{house_no}"
    return street_name


def full_address_for_maps(street_name: str, house_no: str, city: str) -> str:
    street = f"{(street_name or '').strip()} {(house_no or '').strip()}".strip()
    return f"{street}, {(city or '').strip()}"


# ============================================================
# GOOGLE MAPS HELPERS (GOOGLE-only)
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


def normalize_place_name(name: str) -> str:
    n = (name or "").strip()
    if LANG == "de":
        n = re.sub(r"\bCentral Station\b", "Hauptbahnhof", n, flags=re.I)
        n = re.sub(r"\bMain Station\b", "Hauptbahnhof", n, flags=re.I)
    return n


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
            out.append({
                "name": normalize_place_name(p["name"]),
                "lat": p.get("lat"),
                "lng": p.get("lng"),
                "distance_m": d[i]["distance_m"] if i < len(d) else None,
                "label": label_from_types(p.get("types", []), label),
            })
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
    img = PILImage.new("RGBA", (w, h), (238, 238, 238, 255))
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
        draw.text((x, y), ln, fill=(120, 120, 120, 255), font=font)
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
        font = ImageFont.truetype("Arial.ttf", 34)
    except Exception:
        font = ImageFont.load_default()

    RED = project_color

    px, py = world_to_img(center_lat, center_lng)
    r_outer = 26
    r_inner = 9
    draw.ellipse((px - (r_outer + 8), py - (r_outer + 8), px + (r_outer + 8), py + (r_outer + 8)), fill=(255, 255, 255, 190))
    draw.ellipse((px - r_outer, py - r_outer, px + r_outer, py + r_outer), outline=RED, width=7)
    draw.ellipse((px - r_inner, py - r_inner, px + r_inner, py + r_inner), fill=RED)

    badge_r = 20
    for i, p in enumerate(pois[:6], start=1):
        plat, plng = p.get("lat"), p.get("lng")
        if plat is None or plng is None:
            continue
        x, y = world_to_img(plat, plng)
        draw.ellipse((x - (badge_r + 7), y - (badge_r + 7), x + (badge_r + 7), y + (badge_r + 7)), fill=(255, 255, 255, 210))
        draw.ellipse((x - badge_r, y - badge_r, x + badge_r, y + badge_r), fill=RED)
        txt = str(i)
        bbox = draw.textbbox((0, 0), txt, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text((x - tw / 2, y - th / 2 - 1), txt, fill=(255, 255, 255, 255), font=font)

    out = BytesIO()
    img.save(out, format="PNG")
    out.seek(0)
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


# ============================================================
# FIXED COMPANY DATA
# ============================================================
company_name = "Cosimo Investment Group GmbH"
company_street = "Stapeltor 8"
company_zip_city = "47051 Duisburg"
company_phone = "T +49 203 92960-0"
company_web = "www.cosimo-group.de"
company_email = "info@cosimo-group.de"
company_register = "Amtsgericht Duisburg · HRB 7035"
MANAGING_DIRECTOR_DE = "Geschäftsführer: Dipl.-Ing. Oral Coskun"
MANAGING_DIRECTOR_EN = "Managing Director: Dipl.-Ing. Oral Coskun"


def build_company_lines_for_businesscard(managing_director: str) -> List[str]:
    lines = []
    for x in (company_name, company_street, company_zip_city, company_phone, company_email, company_web, managing_director):
        if x:
            lines.append(x)
    return lines[:9]


# ============================================================
# UI — STEP NAV
# ============================================================
ss_init("step", 1)


def set_step(n: int):
    st.session_state.step = int(n)


# ============================================================
# DEFAULT INPUTS
# ============================================================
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

# Step 2 defaults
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

# Step 3 defaults
ss_init("deckbild", None)
ss_init("visu_imgs", [])
ss_init("flurkarte", None)
ss_init("bauten_imgs", [])
ss_init("floorplans", [])


# ============================================================
# TABLE BUILD (UI + PPTX)
# ============================================================
def table_headers_no_wrap() -> List[str]:
    hdr = list(t("tbl"))
    out = []
    for htxt in hdr:
        htxt = (htxt or "")
        htxt = htxt.replace(" (m²)", f"{NBSP}(m²)")
        htxt = htxt.replace(" / m²", f"{NBSP}/{NBSP}m²")
        out.append(htxt)
    return out


def build_table_rows_full() -> Tuple[List[List[str]], List[str], Dict[str, float]]:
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


# ============================================================
# UI — HEADER
# ============================================================
logo_path_ui = get_logo_path_ui()

st.markdown('<div class="cos-shell">', unsafe_allow_html=True)
hL, hR = st.columns([1.6, 0.4], gap="large")
with hL:
    st.markdown(
        f"""
        <div class="pdf-head">
          <div>
            <div class="pdf-title">Exposé Studio</div>
            <div class="pdf-sub">Localhost · Eingabe in 4 Schritten · Export als PowerPoint</div>
          </div>
        </div>
        <div class="pdf-rule"></div>
        """,
        unsafe_allow_html=True,
    )
with hR:
    if logo_path_ui:
        st.image(logo_path_ui, width=150)

# Step chips
st.markdown('<div class="stepbar">', unsafe_allow_html=True)
chips = [("1", "Adresse & Basis"), ("2", "Tabelle & Eckdaten"), ("3", "Bilder"), ("4", "Export")]
for idx, (n, label) in enumerate(chips, start=1):
    cls = "stepchip stepchip-active" if st.session_state.step == idx else "stepchip"
    st.markdown(f"""<div class="{cls}"><span class="dot"></span><span>{n}) {label}</span></div>""", unsafe_allow_html=True)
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
# STEP 1 — Adresse & Basis
# ============================================================
if st.session_state.step == 1:
    st.markdown("<div class='card'><div class='card-topline'></div><div class='card-title'>1) Adresse & Basis</div>", unsafe_allow_html=True)

    topA, topB = st.columns([1, 1], gap="large")
    with topA:
        st.session_state.ppt_lang = st.selectbox("Sprache der PowerPoint", ["Deutsch", "Englisch"], index=0 if st.session_state.ppt_lang == "Deutsch" else 1)
    with topB:
        st.session_state.expose_type = st.selectbox("Exposé-Typ", ["Intern", "Bank"], index=0 if st.session_state.expose_type == "Intern" else 1)

    # update language immediately
    LANG = "de" if st.session_state.ppt_lang == "Deutsch" else "en"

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

    st.markdown("<div class='small-muted'>Wenn fertig: oben auf <b>2) Tabelle</b> klicken.</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ensure LANG is always in sync
LANG = "de" if st.session_state.ppt_lang == "Deutsch" else "en"

# ============================================================
# STEP 2 — Nutzung/Eckdaten + Preview
# ============================================================
if st.session_state.step == 2:
    st.markdown("<div class='card'><div class='card-topline'></div><div class='card-title'>2) Nutzung / Eckdaten</div>", unsafe_allow_html=True)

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

    st.markdown("<div class='card'><div class='card-topline'></div><div class='card-title'>Preview: Tabelle / Rechnung</div>", unsafe_allow_html=True)
    st.markdown("<div class='small-muted'>Live-Preview aus deinen Eingaben (vor Export).</div>", unsafe_allow_html=True)

    rows, foot, totals = build_table_rows_full()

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

    st.markdown("<div class='small-muted' style='margin-top:10px;'>Wenn fertig: oben auf <b>3) Bilder</b> klicken.</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)  # preview card
    st.markdown("</div>", unsafe_allow_html=True)  # step card

# ============================================================
# STEP 3 — Uploads
# ============================================================
def thumbs_row(files, cols=6):
    files = [f for f in (files or []) if f]
    if not files:
        return
    grid = st.columns(cols, gap="small")
    for i, f in enumerate(files):
        with grid[i % cols]:
            st.image(f, use_container_width=True)


if st.session_state.step == 3:
    st.markdown("<div class='card'><div class='card-topline'></div><div class='card-title'>3) Bilder Upload</div>", unsafe_allow_html=True)

    upA, upB = st.columns([1.05, 1.0], gap="large")
    with upA:
        deckbild = st.file_uploader("Deckblatt-Bild", ["png", "jpg", "jpeg"], key="deck")
        if deckbild:
            thumbs_row([deckbild])

        visu_imgs = st.file_uploader("Visualisierungen (mehrere)", ["png", "jpg", "jpeg"], accept_multiple_files=True, key="visus")
        if visu_imgs:
            thumbs_row(visu_imgs)

        flurkarte = st.file_uploader("Flurkarte (optional)", ["png", "jpg", "jpeg"], key="flur")
        if flurkarte:
            thumbs_row([flurkarte])

    with upB:
        bauten_imgs = st.file_uploader("Bautenstand (bis 8 pro Folie)", ["png", "jpg", "jpeg"], accept_multiple_files=True, key="bau")
        if bauten_imgs:
            thumbs_row(bauten_imgs)

        floorplans = st.file_uploader("Grundrisse (mehrere) – pro Folie 1", ["png", "jpg", "jpeg"], accept_multiple_files=True, key="fp")
        if floorplans:
            thumbs_row(floorplans)

    st.session_state.deckbild = deckbild
    st.session_state.visu_imgs = visu_imgs or []
    st.session_state.flurkarte = flurkarte
    st.session_state.bauten_imgs = bauten_imgs or []
    st.session_state.floorplans = floorplans or []

    st.markdown("<div class='small-muted'>Tipp: Querformat wirkt am saubersten.</div>", unsafe_allow_html=True)
    st.markdown("<div class='small-muted' style='margin-top:10px;'>Wenn fertig: oben auf <b>4) Export</b> klicken.</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


# ============================================================
# PPTX THEME — “PDF-Style” light, one step darker than pure white
# ============================================================
ACC_RED = RGBColor(224, 5, 24)          # #E00518
BG = RGBColor(242, 242, 242)            # slightly darker than white
CARD = RGBColor(255, 255, 255)
LINE = RGBColor(216, 216, 216)
TEXT = RGBColor(20, 20, 20)
MUTED = RGBColor(110, 110, 110)

TBL_HEAD = RGBColor(45, 45, 45)
TBL_A = RGBColor(255, 255, 255)
TBL_B = RGBColor(248, 248, 248)

PALETTE = {"BG": BG, "CARD": CARD, "LINE": LINE, "ACC": ACC_RED, "TEXT": TEXT, "MUTED": MUTED,
           "TBL_HEAD": TBL_HEAD, "TBL_A": TBL_A, "TBL_B": TBL_B}

# ============================================================
# PPTX PRIMITIVES
# ============================================================
def set_bg(slide, color: RGBColor):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_textbox(slide, x, y, w, h, text, size=12, bold=False, color=RGBColor(20, 20, 20),
                align=PP_ALIGN.LEFT, leading=1.10, pad=8, v_anchor=MSO_ANCHOR.TOP):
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


def add_text_autofit(slide, x, y, w, h, text, start_size=12, min_size=7.0, color=RGBColor(20, 20, 20),
                     bold=False, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.TOP):
    size = float(start_size)
    while size >= float(min_size):
        chars_per_line = int((w * 12.0) * (11.0 / size))
        est_lines = _estimate_lines(text or "", max(10, chars_per_line))
        needed_h = est_lines * ((size / 72.0) * 1.14) + 0.20
        if needed_h <= h:
            break
        size -= 0.5
    return add_textbox(slide, x, y, w, h, text, size=size, bold=bold, color=color, align=align, v_anchor=v_anchor)


def add_picture(slide, img_buf: Optional[BytesIO], x, y, w, h, placeholder_text=None):
    if not img_buf:
        if placeholder_text:
            add_textbox(slide, x, y, w, h, placeholder_text, size=12, color=PALETTE["MUTED"], align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
        return None
    return slide.shapes.add_picture(img_buf, Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def add_logo(slide, logo_png: Optional[BytesIO], slide_w=13.333, x_override=None, y_override=None, w_override=None, h_override=None):
    if not logo_png:
        return
    logo_w = w_override if w_override else 2.05
    logo_h = h_override if h_override else 0.72
    x = x_override if x_override is not None else (slide_w - 0.70 - logo_w)
    y = y_override if y_override is not None else 0.30
    slide.shapes.add_picture(logo_png, Inches(x), Inches(y), width=Inches(logo_w), height=Inches(logo_h))


def red_rule(slide, x, y, w, h=0.07):
    rr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    rr.fill.solid()
    rr.fill.fore_color.rgb = PALETTE["ACC"]
    rr.line.fill.background()
    return rr


def card(slide, x, y, w, h, fill, line, rounded=True, shadow=True):
    shp = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.color.rgb = line
    shp.line.width = Pt(1)
    if shadow:
        try:
            sh = shp.shadow
            sh.inherit = False
            sh.visible = True
            sh.blur_radius = Pt(10)
            sh.distance = Pt(3)
            sh.direction = 45
            sh.transparency = 0.65
        except Exception:
            pass
    return shp


def _set_cell_border(cell, color="DADADA", width="12700"):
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


def add_table(slide, x, y, w, h, rows: List[List[str]]):
    n_rows = len(rows)
    n_cols = max(len(r) for r in rows)
    tbl = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(h)).table

    props = [0.18, 0.12, 0.12, 0.09, 0.13, 0.12, 0.12, 0.12]
    for i in range(n_cols):
        p = props[i] if i < len(props) else 1.0 / n_cols
        tbl.columns[i].width = Inches(w * p)

    tbl.rows[0].height = Pt(19)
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
            run.font.color.rgb = RGBColor(255, 255, 255) if r == 0 else PALETTE["TEXT"]

            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = PALETTE["TBL_HEAD"]
            else:
                cell.fill.fore_color.rgb = PALETTE["TBL_A"] if (r % 2 == 1) else PALETTE["TBL_B"]
            _set_cell_border(cell, color="DADADA", width="12700")
    return tbl


def header_pdf(slide, title_txt: str, subtitle_txt: str = ""):
    W = 13.333
    set_bg(slide, PALETTE["BG"])
    add_textbox(slide, 0.70, 0.35, 9.80, 0.55, title_txt, size=26, bold=True, color=PALETTE["TEXT"])
    if subtitle_txt:
        add_textbox(slide, 0.70, 0.92, 9.80, 0.30, subtitle_txt, size=12, bold=False, color=PALETTE["MUTED"])
    add_logo(slide, build_logo_png(), slide_w=W, x_override=W - 0.70 - 2.05, y_override=0.30, w_override=2.05, h_override=0.72)
    red_rule(slide, 0.55, 1.28, W - 1.10, h=0.07)


def kpi_row_4(slide, tiles, x0, y0, w, h):
    gap = 0.18
    cw = (w - 3 * gap) / 4
    for i in range(4):
        x = x0 + i * (cw + gap)
        card(slide, x, y0, cw, h, fill=PALETTE["CARD"], line=PALETTE["LINE"], rounded=True, shadow=True)
        red_rule(slide, x + 0.10, y0 + 0.10, cw - 0.20, h=0.06)
        label, value = tiles[i]
        add_textbox(slide, x + 0.16, y0 + 0.30, cw - 0.32, 0.30, label, size=11, bold=True, color=PALETTE["MUTED"])
        add_textbox(slide, x + 0.16, y0 + 0.62, cw - 0.32, h - 0.74, value, size=22, bold=True, color=PALETTE["TEXT"])


def draw_poi_list(slide, x, y, w, h, pois: List[Dict]):
    card(slide, x, y, w, h, fill=PALETTE["CARD"], line=PALETTE["LINE"], rounded=True, shadow=False)
    pad = 0.14
    inner_x, inner_y = x + pad, y + pad
    inner_w, inner_h = w - 2 * pad, h - 2 * pad

    items = (pois or [])[:6]
    if not items:
        add_textbox(slide, inner_x, inner_y, inner_w, inner_h, ("Keine Standorte gefunden" if LANG == "de" else "No locations found"),
                    size=11, color=PALETTE["MUTED"], align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
        return

    gapy = 0.06
    n = len(items)
    row_h = (inner_h - gapy * (n - 1)) / n
    dist_col_w = min(1.10, inner_w * 0.36)
    name_col_w = inner_w - dist_col_w

    for i, p in enumerate(items):
        cy = inner_y + i * (row_h + gapy)
        # row
        card(slide, inner_x, cy, inner_w, row_h, fill=RGBColor(250, 250, 250), line=PALETTE["LINE"], rounded=True, shadow=False)
        rr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(inner_x), Inches(cy), Inches(0.05), Inches(row_h))
        rr.fill.solid()
        rr.fill.fore_color.rgb = PALETTE["ACC"]
        rr.line.fill.background()

        name = ellipsize((p.get("name") or "").strip() or "—", 44)
        label = ellipsize((p.get("label") or "").strip(), 32)
        d = dist_fmt(p.get("distance_m"))

        add_textbox(slide, inner_x + 0.10, cy + 0.10, name_col_w - 0.12, row_h * 0.55, name,
                    size=10.8, bold=True, color=PALETTE["TEXT"], v_anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(slide, inner_x + 0.10 + name_col_w, cy + 0.10, dist_col_w - 0.16, row_h * 0.55, d,
                    size=10.2, bold=True, color=PALETTE["TEXT"], align=PP_ALIGN.RIGHT, v_anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(slide, inner_x + 0.10, cy + row_h * 0.55, inner_w - 0.20, row_h * 0.45, label,
                    size=9.2, bold=False, color=PALETTE["MUTED"], v_anchor=MSO_ANCHOR.MIDDLE)


# ============================================================
# PPTX CONTENT TEXTS
# ============================================================
def build_project_description_text() -> str:
    addr = f"{st.session_state.street_name} {st.session_state.house_no}, {st.session_state.city} ({st.session_state.district})".strip()
    facts = {
        "Adresse": addr,
        "Projektart": st.session_state.projektart,
        "Nutzungen": ", ".join([x for x, ok in [
            ("Hotel", st.session_state.use_hotel),
            ("Serviced Apartments", st.session_state.use_serviced),
            ("EG-Gewerbe", st.session_state.use_eg_gewerbe),
            ("Tiefgarage/Stellplätze", st.session_state.use_tg),
        ] if ok]) or "—",
        "Hotel Zimmer": int(st.session_state.hotel_units) if st.session_state.use_hotel else 0,
        "Serviced Einheiten": int(st.session_state.serv_units) if st.session_state.use_serviced else 0,
        "EG Nutzfläche": float(st.session_state.eg_nf) if st.session_state.use_eg_gewerbe else 0.0,
        "BGF gesamt": float((st.session_state.hotel_bgf if st.session_state.use_hotel else 0) + (st.session_state.serv_bgf if st.session_state.use_serviced else 0) + (st.session_state.eg_bgf if st.session_state.use_eg_gewerbe else 0)),
        "NF gesamt": float((st.session_state.hotel_nf if st.session_state.use_hotel else 0) + (st.session_state.serv_nf if st.session_state.use_serviced else 0) + (st.session_state.eg_nf if st.session_state.use_eg_gewerbe else 0)),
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
    return sanitize_ai(ai_text(prompt), max_chars=900)


def build_company_about_text_extra() -> str:
    managing_director = MANAGING_DIRECTOR_DE if LANG == "de" else MANAGING_DIRECTOR_EN
    facts = {
        "Unternehmen": company_name,
        "Sitz": company_zip_city,
        "Register": company_register,
        "Geschäftsführer": managing_director,
        "Website": company_web,
        "Exposé-Typ": st.session_state.expose_type,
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
def uniq_by_content(upload_list):
    seen = set()
    out = []
    for u in upload_list or []:
        key = (getattr(u, "name", ""), getattr(u, "size", None))
        if key in seen:
            continue
        seen.add(key)
        out.append(u)
    return out


def build_pptx() -> Tuple[BytesIO, str]:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    W, H = 13.333, 7.5

    nowb = datetime.now(ZoneInfo("Europe/Berlin"))
    stand_val = nowb.strftime("%d.%m.%Y") if LANG == "de" else nowb.strftime("%d %b %Y")

    logo_png = build_logo_png()

    # buffers from session
    deckbild = st.session_state.get("deckbild", None)
    visu_imgs = st.session_state.get("visu_imgs", [])
    flurkarte = st.session_state.get("flurkarte", None)
    bauten_imgs = st.session_state.get("bauten_imgs", [])
    floorplans = st.session_state.get("floorplans", [])

    deck_buf = image_fill_box(deckbild, 3200, 2100) if deckbild else None
    visu_list_uploads = uniq_by_content([u for u in (visu_imgs or []) if u])
    ek_visus = visu_list_uploads[:2]
    all_visus = visu_list_uploads[:]

    managing_director = MANAGING_DIRECTOR_DE if LANG == "de" else MANAGING_DIRECTOR_EN

    # KPIs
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

    # ---------------------------
    # Slide 1 — Cover (PDF-like)
    # ---------------------------
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    header_pdf(s1, st.session_state.projektart, f"{st.session_state.city}")

    # main image card
    card(s1, 0.70, 1.55, W - 1.40, 4.55, fill=PALETTE["CARD"], line=PALETTE["LINE"], rounded=True, shadow=True)
    add_picture(s1, deck_buf, 0.80, 1.65, W - 1.60, 4.35, placeholder_text=t("no_image"))

    # bottom left address card
    addr = build_address(st.session_state.street_name, st.session_state.house_no, include_house("Deckblatt", st.session_state.show_house_on))
    card(s1, 0.70, 6.20, 6.60, 1.05, fill=PALETTE["CARD"], line=PALETTE["LINE"], rounded=True, shadow=True)
    rr = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.70), Inches(6.20), Inches(0.05), Inches(1.05))
    rr.fill.solid(); rr.fill.fore_color.rgb = PALETTE["ACC"]; rr.line.fill.background()
    add_textbox(s1, 0.85, 6.30, 6.30, 0.35, addr, size=13, bold=True, color=PALETTE["TEXT"], v_anchor=MSO_ANCHOR.MIDDLE)
    add_textbox(s1, 0.85, 6.58, 6.30, 0.30, f"{st.session_state.district} · {st.session_state.city}", size=11, color=PALETTE["MUTED"], v_anchor=MSO_ANCHOR.MIDDLE)
    add_textbox(s1, 0.85, 6.83, 6.30, 0.25, f"{t('status_as_of')}: {stand_val}", size=10, color=PALETTE["MUTED"], v_anchor=MSO_ANCHOR.MIDDLE)

    # bottom right company card
    lines = build_company_lines_for_businesscard(managing_director)
    card(s1, W - 0.70 - 5.10, 6.20, 5.10, 1.05, fill=PALETTE["CARD"], line=PALETTE["LINE"], rounded=True, shadow=True)
    rr2 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(W - 0.70 - 5.10), Inches(6.20), Inches(0.05), Inches(1.05))
    rr2.fill.solid(); rr2.fill.fore_color.rgb = PALETTE["ACC"]; rr2.line.fill.background()
    add_textbox(s1, W - 0.70 - 4.90, 6.30, 4.80, 0.25, t("company"), size=10.5, bold=True, color=PALETTE["MUTED"], v_anchor=MSO_ANCHOR.MIDDLE)
    add_text_autofit(s1, W - 0.70 - 4.90, 6.50, 4.80, 0.70, "\n".join(lines), start_size=11.0, min_size=8.2, color=PALETTE["TEXT"])

    # ---------------------------
    # Slide 2 — Eckdaten (KPI row + table + 2 visuals)
    # ---------------------------
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    header_pdf(
        s2,
        t("slide_eckdaten_title"),
        f"{st.session_state.city} · {build_address(st.session_state.street_name, st.session_state.house_no, include_house('Eckdaten', st.session_state.show_house_on))}",
    )

    kpi_row_4(
        s2,
        [
            ("BGF", area(sum_bgf, 0) if sum_bgf else "—"),
            ("Nutzfläche" if LANG == "de" else "Net Area", area(sum_nf, 0) if sum_nf else "—"),
            ("NM / Monat" if LANG == "de" else "Net / Month", euro(total_month, 0) if total_month else "—"),
            ("NME p.a." if LANG == "de" else "Annual Net", euro(total_year, 0) if total_year else "—"),
        ],
        x0=0.70, y0=1.50, w=W - 1.40, h=1.30
    )

    # description card
    card(s2, 0.70, 2.95, 5.90, 2.05, fill=PALETTE["CARD"], line=PALETTE["LINE"], rounded=True, shadow=True)
    rr = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.70), Inches(2.95), Inches(0.05), Inches(2.05))
    rr.fill.solid(); rr.fill.fore_color.rgb = PALETTE["ACC"]; rr.line.fill.background()
    add_textbox(s2, 0.85, 3.05, 5.60, 0.30, ("Vorhabensbeschreibung" if LANG == "de" else "Project Description"),
                size=11.5, bold=True, color=PALETTE["MUTED"], v_anchor=MSO_ANCHOR.MIDDLE)
    desc_text = build_project_description_text()
    add_text_autofit(s2, 0.85, 3.35, 5.60, 1.55, desc_text, start_size=10.2, min_size=7.6, color=PALETTE["TEXT"])

    # table card
    rows, foot, _totals = build_table_rows_full()
    card(s2, 6.75, 2.95, W - 6.75 - 0.70, 2.65, fill=PALETTE["CARD"], line=PALETTE["LINE"], rounded=True, shadow=True)
    add_table(s2, 6.85, 3.05, W - 6.85 - 0.80, 2.45, rows)
    if foot:
        add_textbox(s2, 6.85, 5.62, W - 6.85 - 0.80, 0.25, " · ".join(foot), size=9.2, color=PALETTE["MUTED"], v_anchor=MSO_ANCHOR.MIDDLE)

    # visuals card (2)
    card(s2, 0.70, 5.85, W - 1.40, 1.40, fill=PALETTE["CARD"], line=PALETTE["LINE"], rounded=True, shadow=True)
    add_textbox(s2, 0.85, 5.92, W - 1.70, 0.25, t("caption_visu"), size=9.4, color=PALETTE["MUTED"], v_anchor=MSO_ANCHOR.MIDDLE)
    v1 = deck_buf
    v2 = image_fill_box(ek_visus[0], 3000, 1700) if len(ek_visus) >= 1 else None
    if v2 is None and len(ek_visus) >= 2:
        v2 = image_fill_box(ek_visus[1], 3000, 1700)

    inner_x = 0.85
    inner_y = 6.15
    inner_w = W - 1.70
    inner_h = 1.02
    gap = 0.18
    each_w = (inner_w - gap) / 2
    add_picture(s2, v1, inner_x, inner_y, each_w, inner_h, placeholder_text=t("no_image"))
    add_picture(s2, v2, inner_x + each_w + gap, inner_y, each_w, inner_h, placeholder_text=t("no_image"))

    # ---------------------------
    # Slide 3/4 — Macro / Micro (text + list + map)
    # ---------------------------
    lat, lng, _ = geocode(full_address_for_maps(st.session_state.street_name, st.session_state.house_no, st.session_state.city))
    macro_pois = pick_pois_for_macro(lat, lng)
    micro_pois = pick_pois_for_micro(lat, lng)

    def slide_location(title, subtitle, zoom, pois, prompt_txt):
        s = prs.slides.add_slide(prs.slide_layouts[6])
        header_pdf(s, title, subtitle)

        # left: text + list
        card(s, 0.70, 1.55, 5.90, 5.70, fill=PALETTE["CARD"], line=PALETTE["LINE"], rounded=True, shadow=True)
        rr = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.70), Inches(1.55), Inches(0.05), Inches(5.70))
        rr.fill.solid(); rr.fill.fore_color.rgb = PALETTE["ACC"]; rr.line.fill.background()

        txt = sanitize_ai(ai_text(prompt_txt), max_chars=1600)
        add_text_autofit(s, 0.85, 1.70, 5.60, 2.70, txt, start_size=10.0, min_size=7.2, color=PALETTE["TEXT"])
        draw_poi_list(s, 0.85, 4.55, 5.60, 2.30, pois)
        add_textbox(s, 0.85, 6.90, 5.60, 0.25, t("legend_dist"), size=9.0, color=PALETTE["MUTED"], v_anchor=MSO_ANCHOR.MIDDLE)

        # right: map
        card(s, 6.75, 1.55, W - 6.75 - 0.70, 5.70, fill=PALETTE["CARD"], line=PALETTE["LINE"], rounded=True, shadow=True)
        mp = try_build_map_with_fallback(lat, lng, zoom=zoom, pois=pois)
        add_picture(s, mp, 6.85, 1.65, W - 6.85 - 0.80, 5.50)

    macro_prompt = (
        f"Erstelle einen bankentauglichen Zusatztext zur Makrolage (120–170 Wörter) "
        f"für {build_address(st.session_state.street_name, st.session_state.house_no, True)}, {st.session_state.city}. "
        f"Fokus: Einbindung in Stadt/Region, überregionale Anbindung (Straße/Schiene), Umfeld. Keine erfundenen Zahlen."
    ) if LANG == "de" else (
        f"Write a bank-ready macro location text (120–170 words) for "
        f"{build_address(st.session_state.street_name, st.session_state.house_no, True)}, {st.session_state.city}. "
        f"Focus: regional context, connectivity (road/rail), surroundings. No invented numbers."
    )

    micro_prompt = (
        f"Erstelle einen bankentauglichen Zusatztext zur Mikrolage (120–170 Wörter) "
        f"für {build_address(st.session_state.street_name, st.session_state.house_no, True)}, {st.session_state.city} ({st.session_state.district}). "
        f"Fokus: Nahversorgung, ÖPNV, Umfeld, Nutzungsqualität. Keine erfundenen Zahlen."
    ) if LANG == "de" else (
        f"Write a bank-ready micro location text (120–170 words) for "
        f"{build_address(st.session_state.street_name, st.session_state.house_no, True)}, {st.session_state.city} ({st.session_state.district}). "
        f"Focus: amenities, transit, neighborhood quality. No invented numbers."
    )

    slide_location(
        t("slide_macro_title"),
        f"{st.session_state.city} · {build_address(st.session_state.street_name, st.session_state.house_no, include_house('Makro', st.session_state.show_house_on))}",
        zoom=14, pois=macro_pois, prompt_txt=macro_prompt
    )
    slide_location(
        t("slide_micro_title"),
        f"{st.session_state.city} · {build_address(st.session_state.street_name, st.session_state.house_no, include_house('Mikro', st.session_state.show_house_on))}",
        zoom=17, pois=micro_pois, prompt_txt=micro_prompt
    )

    # ---------------------------
    # Flurkarte
    # ---------------------------
    if flurkarte:
        s5 = prs.slides.add_slide(prs.slide_layouts[6])
        header_pdf(s5, t("plot_map_title"),
                   f"{st.session_state.city} · {build_address(st.session_state.street_name, st.session_state.house_no, include_house('Flurkarte', st.session_state.show_house_on))}")
        card(s5, 0.70, 1.55, W - 1.40, 5.70, fill=PALETTE["CARD"], line=PALETTE["LINE"], rounded=True, shadow=True)
        pic = image_fill_box(flurkarte, 3600, 2200)
        add_picture(s5, pic, 0.80, 1.65, W - 1.60, 5.50)

    # ---------------------------
    # Galleries (Bauten / Visuals)
    # ---------------------------
    def gallery_fullwidth(title_txt: str, uploads: List):
        if not uploads:
            return
        imgs = [u for u in uploads if u]
        while imgs:
            s = prs.slides.add_slide(prs.slide_layouts[6])
            header_pdf(s, title_txt, f"{st.session_state.city} · {st.session_state.projektart}")

            card(s, 0.70, 1.55, W - 1.40, 5.70, fill=PALETTE["CARD"], line=PALETTE["LINE"], rounded=True, shadow=True)

            batch = imgs[:8]
            imgs = imgs[8:]
            n = len(batch)
            x0, y0 = 0.80, 1.65
            area_w, area_h = W - 1.60, 5.50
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
                pic = image_fill_box(batch[i], 2800, 1600)
                add_picture(s, pic, x, y, cell_w, cell_h, placeholder_text=t("no_image"))

    if bauten_imgs:
        gallery_fullwidth(t("gallery_construction"), bauten_imgs)

    visu_buffers: List = []
    if deck_buf:
        visu_buffers.append(deck_buf)
    for u in all_visus:
        b = image_fill_box(u, 2800, 1600)
        if b:
            visu_buffers.append(b)
    if visu_buffers:
        gallery_fullwidth(t("gallery_visuals"), visu_buffers)

    # ---------------------------
    # Floorplans
    # ---------------------------
    if floorplans:
        for fp in floorplans:
            s = prs.slides.add_slide(prs.slide_layouts[6])
            header_pdf(s, t("floorplan_title"),
                       f"{st.session_state.city} · {build_address(st.session_state.street_name, st.session_state.house_no, include_house('Grundriss', st.session_state.show_house_on))}")
            card(s, 0.70, 1.55, W - 1.40, 5.70, fill=PALETTE["CARD"], line=PALETTE["LINE"], rounded=True, shadow=True)
            pic = image_fill_box(fp, 3600, 2200)
            add_picture(s, pic, 0.80, 1.65, W - 1.60, 5.50, placeholder_text=t("no_image"))

    # ---------------------------
    # Last slide — Investor / Organigramm
    # ---------------------------
    s_last = prs.slides.add_slide(prs.slide_layouts[6])
    header_pdf(s_last, t("org_title"), company_name)

    org_left_text_de = (
        "Cosimo Investment Group GmbH ist ein inhabergeführtes Familienunternehmen mit Sitz in Duisburg "
        "und seit 1995 im deutschen Immobilienmarkt tätig. Hauptgesellschafter und Geschäftsführer "
        "ist Herr Dipl.-Ing. Oral Coskun.\n\n"
        "Der Tätigkeitsschwerpunkt liegt im Ankauf, der Planung, Projektentwicklung, baulichen Umsetzung "
        "sowie der mittel- bis langfristigen Bestandshaltung von Wohn- und Gewerbeimmobilien."
    )
    org_left_text_en = (
        "Cosimo Investment Group GmbH is an owner-managed family company headquartered in Duisburg and has been "
        "active in the German real estate market since 1995. The main shareholder and managing director "
        "is Mr. Dipl.-Ing. Oral Coskun.\n\n"
        "Core activities cover acquisitions, planning, project development, construction execution, and "
        "the medium- to long-term holding of residential and commercial real estate."
    )
    org_text_base = org_left_text_de if LANG == "de" else org_left_text_en
    org_text_extra = build_company_about_text_extra()
    org_text = (org_text_base + "\n\n" + org_text_extra).strip()

    org_diagram_buf = load_org_diagram()
    ref_imgs_bufs = load_ref_images()

    # 2 columns top
    card(s_last, 0.70, 1.55, (W - 1.60 - 0.25) / 2, 3.40, fill=PALETTE["CARD"], line=PALETTE["LINE"], rounded=True, shadow=True)
    card(s_last, 0.70 + (W - 1.60 - 0.25) / 2 + 0.25, 1.55, (W - 1.60 - 0.25) / 2, 3.40, fill=PALETTE["CARD"], line=PALETTE["LINE"], rounded=True, shadow=True)

    add_text_autofit(s_last, 0.80, 1.65, (W - 1.60 - 0.25) / 2 - 0.20, 3.20, org_text,
                     start_size=10.0, min_size=7.2, color=PALETTE["TEXT"])

    if org_diagram_buf:
        pic = image_fill_box(org_diagram_buf, 3000, 1800)
        add_picture(s_last, pic, 0.70 + (W - 1.60 - 0.25) / 2 + 0.35, 1.65,
                    (W - 1.60 - 0.25) / 2 - 0.20, 3.20)
    else:
        add_textbox(s_last, 0.70 + (W - 1.60 - 0.25) / 2 + 0.35, 1.65, (W - 1.60 - 0.25) / 2 - 0.20, 3.20,
                    t("org_diag_missing"), size=12, color=PALETTE["MUTED"], align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)

    # 4 cards bottom (refs)
    y0 = 5.15
    h0 = 2.10
    gap = 0.18
    cw = (W - 1.40 - 3 * gap) / 4
    for i in range(4):
        x = 0.70 + i * (cw + gap)
        card(s_last, x, y0, cw, h0, fill=PALETTE["CARD"], line=PALETTE["LINE"], rounded=True, shadow=True)
        img_buf = ref_imgs_bufs[i] if i < len(ref_imgs_bufs) else None
        if img_buf:
            pic = image_fill_box(img_buf, 2400, 1500)
            add_picture(s_last, pic, x + 0.10, y0 + 0.10, cw - 0.20, h0 - 0.20)
        else:
            add_textbox(s_last, x + 0.10, y0 + 0.10, cw - 0.20, h0 - 0.20, t("no_image"),
                        size=10.5, color=PALETTE["MUTED"], align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)

    out = BytesIO()
    prs.save(out)
    out.seek(0)
    fname = f"Expose_{sanitize_filename(st.session_state.street_name)}_PDFStyle.pptx"
    return out, fname


# ============================================================
# STEP 4 — Export
# ============================================================
if st.session_state.step == 4:
    st.markdown("<div class='card'><div class='card-topline'></div><div class='card-title'>4) Export</div>", unsafe_allow_html=True)
    st.markdown("<div class='small-muted'>Erstellt die PowerPoint im PDF-Style (hell, aber 1 Stufe dunkler) und bietet Download an.</div>", unsafe_allow_html=True)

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

    st.markdown("<div class='small-muted'>Hinweis: Wenn Karten nicht verfügbar sind, wird automatisch ein Platzhalterbild genutzt.</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)  # end shell
