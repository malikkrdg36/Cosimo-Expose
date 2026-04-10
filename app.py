# ============================================================
# COSIMO LOGIN GATE - SINGLE USER / PRODUCTIVE
# ============================================================
import os
import base64
import streamlit as st
import time
import uuid

LOGIN_USER = "cosimo"
LOGIN_PASS = "cs"

if "cosimo_logged_in" not in st.session_state:
    st.session_state.cosimo_logged_in = False
if "cosimo_failed" not in st.session_state:
    st.session_state.cosimo_failed = 0
if "cosimo_lock_until" not in st.session_state:
    st.session_state.cosimo_lock_until = 0.0

# set_page_config muss als ALLERERSTES Streamlit-Kommando aufgerufen werden
if not st.session_state.cosimo_logged_in:
    st.set_page_config(
        page_title="Cosimo Expos Studio - Login",
        page_icon="",
        layout="centered",
        initial_sidebar_state="collapsed",
    )
else:
    st.set_page_config(
        page_title="Cosimo Expos Studio",
        page_icon="",
        layout="wide",
        initial_sidebar_state="collapsed",
    )


def cosimo_login():
    try:
        assets_dir = os.path.join(os.path.dirname(__file__), "assets")
    except NameError:
        assets_dir = "assets"
    login_logo_path = None
    for ext in ("png", "jpg", "jpeg"):
        p = os.path.join(assets_dir, f"logo.{ext}")
        if os.path.exists(p):
            login_logo_path = p
            break

    st.markdown(
        """
        <style>
        section[data-testid="stSidebar"] {display:none !important;}
        div[data-testid="collapsedControl"] {display:none !important;}
        .stApp{ background: #EFF1F4; }
        .login-card{
            max-width:460px; margin:100px auto; padding:34px 32px 30px 32px;
            border-radius:20px; background: #FFFFFF;
            box-shadow: 0 26px 80px rgba(0,0,0,.10);
            border: 1px solid rgba(0,0,0,.08); text-align:center;
        }
        .login-logo-wrap img{
            display:block; margin:0 auto 10px auto;
            max-width:260px; width:100%; height:auto;
        }
        .login-sub{ color:rgba(0,0,0,.55); font-size:13px; margin:8px 0 18px 0; }
        .login-micro{ color:rgba(0,0,0,.48); font-size:12px; margin:0 0 16px 0; }
        .stTextInput label {color:#111 !important; font-weight:800 !important;}
        .stTextInput input{
            border-radius:12px !important; background:#FFFFFF !important;
            border: 1px solid rgba(0,0,0,.14) !important;
            font-weight:700; color:#111 !important; padding:0.58rem 0.75rem !important;
        }
        .stTextInput input:focus{
            outline:none !important;
            border:1px solid rgba(224,5,24,.60) !important;
            box-shadow:0 0 0 4px rgba(224,5,24,.14) !important;
        }
        .stButton button{
            border-radius:12px !important; background:#E00518 !important;
            color:white !important; font-weight:900 !important;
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
        st.error(f"Zu viele Fehlversuche - bitte {wait} Sekunden warten.")
        st.stop()

    st.markdown("<div class='login-card'>", unsafe_allow_html=True)

    if login_logo_path:
        try:
            with open(login_logo_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")
            ext = os.path.splitext(login_logo_path)[1].lstrip(".").lower()
            st.markdown(
                f"<div class='login-logo-wrap'><img src='data:image/{ext};base64,{b64}' alt='Logo'></div>",
                unsafe_allow_html=True,
            )
        except Exception:
            st.image(login_logo_path, width=240)

    st.markdown(
        """
        <div class="login-sub">Expos Studio - Geschützter Zugang</div>
        <div class="login-micro">Bitte melden Sie sich mit Ihren Zugangsdaten an.</div>
        """,
        unsafe_allow_html=True,
    )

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
                st.error("60 Sekunden gesperrt")

    st.markdown("</div>", unsafe_allow_html=True)
    st.stop()


if not st.session_state.cosimo_logged_in:
    cosimo_login()

# ============================================================
# app.py - Cosimo Expos Studio (DEUTSCH) + PPTX Generator
# ============================================================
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
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn

from openai import OpenAI

# ============================================================
#  LOCALHOST UI
# ============================================================
UI_BG = "#F6F7F9"
UI_CARD = "#FFFFFF"
UI_CARD_2 = "#FBFBFD"
UI_LINE = "rgba(0,0,0,0.06)"
UI_TEXT = "#121212"
UI_MUTED = "rgba(0,0,0,0.55)"
UI_ACC = "#E00518"
UI_HEAD = "#EEF0F4"

st.markdown(
    f"""
    <style>
      section[data-testid="stSidebar"] {{display:none !important;}}
      div[data-testid="collapsedControl"] {{display:none !important;}}
      html, body, [class*="css"] {{
        font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial !important;
      }}
      .stApp {{ background: {UI_BG}; color: {UI_TEXT}; }}
      .block-container {{
        padding-top: 0.55rem !important; padding-bottom: 1rem !important;
        padding-left: 0.75rem !important; padding-right: 0.75rem !important;
        max-width: 1240px !important;
      }}
      .cos-shell {{
        border: 1px solid {UI_LINE}; border-radius: 20px; background: {UI_CARD};
        box-shadow: 0 18px 60px rgba(0,0,0,0.08); padding: 14px 14px 6px 14px;
      }}
      .cos-header {{
        display:flex; align-items:center; justify-content:space-between; gap:16px;
        padding: 14px 16px; border-radius: 16px; background: {UI_HEAD};
        border: 1px solid {UI_LINE};
      }}
      .cos-title {{ font-size: 22px; font-weight: 900; letter-spacing: -0.02em; margin:0; color:{UI_TEXT}; }}
      .cos-sub {{ margin-top: 4px; color: rgba(0,0,0,0.62); font-size: 12.5px; }}
      .cos-card {{
        border: 1px solid {UI_LINE}; border-radius: 16px; background: {UI_CARD};
        padding: 16px; box-shadow: 0 8px 24px rgba(0,0,0,0.04); margin-bottom: 14px;
      }}
      .cos-card-title {{ font-weight: 900; font-size: 14px; margin: 0 0 6px 0; color: {UI_TEXT}; }}
      .cos-card-desc {{ color:{UI_MUTED}; font-size: 12px; margin-bottom: 12px; }}
      .h2 {{ font-weight: 900; font-size: 16px; margin: 0 0 10px 0; color: {UI_TEXT}; }}
      .small-muted {{ color:{UI_MUTED}; font-size: 12px; }}
      hr {{ display:none; }}
      .cos-divider {{ height:1px; background:{UI_LINE}; margin:12px 0; border-radius:999px; }}
      .stButton > button, .stDownloadButton > button {{
        border-radius: 12px !important; border: 1px solid rgba(224,5,24,0.55) !important;
        background: {UI_ACC} !important; color: white !important; font-weight: 800 !important;
        padding: 0.70rem 0.95rem !important; box-shadow: 0 12px 30px rgba(224,5,24,0.16);
      }}
      .stButton > button:hover, .stDownloadButton > button:hover {{
        filter: brightness(1.03); transform: translateY(-1px);
      }}
      .stTextInput input, .stNumberInput input, .stTextArea textarea,
      .stSelectbox div[data-baseweb="select"] > div {{
        border-radius: 12px !important; border: 1px solid rgba(0,0,0,0.12) !important;
        background: #FFFFFF !important; color: #111 !important; font-weight: 650 !important;
      }}
      .stTextInput label, .stNumberInput label, .stTextArea label, .stSelectbox label {{
        color: {UI_TEXT} !important; font-weight: 850 !important;
      }}
      .stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus {{
        outline: none !important; border: 1px solid rgba(224,5,24,0.70) !important;
        box-shadow: 0 0 0 4px rgba(224,5,24,0.14) !important;
      }}
      div[data-testid="stDataFrame"] {{
        border-radius: 16px; overflow: hidden; border: 1px solid rgba(0,0,0,0.08);
      }}
      .stCaption {{ color: {UI_MUTED} !important; }}
      body, .stApp {{ color: #111 !important; }}
      .stMarkdown p, .stMarkdown span, .stMarkdown div {{ color: #111 !important; }}
      .stTextInput label, .stNumberInput label, .stTextArea label, .stSelectbox label,
      .stCheckbox label, .stRadio label, .stSlider label {{ color: #111 !important; }}
    </style>
    """,
    unsafe_allow_html=True,
)

NBSP = "\u00A0"

# ============================================================
# ENV / API
# ============================================================
def get_secret(name: str) -> str:
    v = ""
    try:
        v = str(st.secrets.get(name, "")).strip()
    except Exception:
        v = ""
    if not v:
        v = (os.getenv(name) or "").strip()
    return v

def get_mapbox_token() -> str:
    for key in ("MAPBOX_ACCESS_TOKEN", "MAPBOX_API_KEY", "MAPBOX_TOKEN"):
        token = ""
        try:
            token = str(st.secrets.get(key, "")).strip()
        except Exception:
            token = ""
        if not token:
            token = (os.getenv(key) or "").strip()
        if token:
            return token
    return ""

def get_mapbox_3d_token() -> str:
    token = ""
    try:
        token = st.secrets.get("MAPBOX_ACCESS_TOKEN") or st.secrets.get("MAPBOX_API_KEY") or ""
    except Exception:
        token = ""
    return str(token).strip()

OPENAI_KEY = get_secret("OPENAI_API_KEY")
if not OPENAI_KEY:
    st.error("OPENAI_API_KEY ist nicht gesetzt. (Settings → Secrets oder ENV)")
    st.stop()

GMAPS_KEY = get_secret("GOOGLE_MAPS_API_KEY")
if not GMAPS_KEY:
    st.error("GOOGLE_MAPS_API_KEY ist nicht gesetzt. (Settings → Secrets oder ENV)")
    st.stop()

MAPBOX_KEY = get_mapbox_token()
MAPBOX_3D_TOKEN = get_mapbox_3d_token()
MAPBOX_3D_STYLE = "mapbox/satellite-streets-v12"

client = OpenAI(api_key=OPENAI_KEY)

# ============================================================
#  PPTX COLORS – exakt nach Muster-PPTX
# ============================================================
ACC_RED      = RGBColor(224, 5, 24)       # #E00518
DARK_GREY    = RGBColor(68, 68, 68)       # Deckblatt rechts oben
MID_GREY     = RGBColor(230, 230, 230)    # Deckblatt rechts unten  (hellgrau)
WHITE        = RGBColor(255, 255, 255)
SLIDE_BG     = RGBColor(245, 245, 245)    # Folienhintergrund #F5F5F5
TABLE_HEADER = RGBColor(68, 68, 68)       # Tabellenkopf dunkelgrau
TABLE_SUBHDR = RGBColor(100, 100, 100)    # Zwischen-Header
TABLE_ZEBRA  = RGBColor(248, 248, 248)
TEXT_DARK    = RGBColor(20, 20, 20)
TEXT_MUTED   = RGBColor(100, 100, 100)
TEXT_WHITE   = RGBColor(255, 255, 255)
LINE_COLOR   = RGBColor(210, 210, 210)
SOFT_FILL    = RGBColor(237, 237, 237)

# ============================================================
# ASSETS
# ============================================================
try:
    ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
except NameError:
    ASSETS_DIR = "assets"

# ============================================================
# Helpers: formatting
# ============================================================
def num_de(v: float, decimals=0, suffix="") -> str:
    fmt = f"{v:,.{decimals}f}"
    fmt = fmt.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{fmt}{suffix}"

def euro(v: float, decimals=0) -> str:
    return num_de(v, decimals, f"{NBSP}€")

def area(v: float, decimals=0) -> str:
    return num_de(v, decimals, f"{NBSP}m²")

def dist_fmt(meters: Optional[float]) -> str:
    if meters is None:
        return "-"
    if meters < 1000:
        return f"{int(round(meters))}{NBSP}m"
    return f"{meters/1000:.1f}".replace(".", ",") + f"{NBSP}km"

def sanitize_filename(s: str) -> str:
    s = (s or "").strip().replace("ß", "ss")
    s = re.sub(r"[^\w\- ]+", "", s, flags=re.U)
    s = re.sub(r"\s+", "_", s).strip("_")
    return s or "Expose"

def ellipsize(s: str, max_len: int) -> str:
    s = (s or "").strip()
    return s if len(s) <= max_len else s[:max(0, max_len - 1)].rstrip() + "..."

def safe_div(a: float, b: float) -> float:
    return 0.0 if not b else float(a) / float(b)

def ratio_str(v: float) -> str:
    if v <= 0:
        return "-"
    return f"{v:.2f}".replace(".", ",")

# ============================================================
# IMAGE HELPERS
# ============================================================
def _remove_white_bg(img: PILImage.Image, threshold=245) -> PILImage.Image:
    img = img.convert("RGBA")
    px = img.getdata()
    new = [(r, g, b, 0) if (r >= threshold and g >= threshold and b >= threshold) else (r, g, b, a)
           for r, g, b, a in px]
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

def compute_crop(sw: int, sh: int, tw: int, th: int) -> Tuple[int, int, int, int]:
    if sw <= 0 or sh <= 0 or tw <= 0 or th <= 0:
        return (0, 0, max(1, sw), max(1, sh))
    if sw / sh > tw / th:
        nw = int(round(sh * tw / th))
        l = int((sw - nw) / 2)
        return (l, 0, l + nw, sh)
    nh = int(round(sw * th / tw))
    t = int((sh - nh) / 2)
    return (0, t, sw, t + nh)

def fit_image_cover(src, target_w: int, target_h: int) -> Optional[BytesIO]:
    if not src:
        return None
    try:
        if hasattr(src, "seek"):
            src.seek(0)
        img = PILImage.open(src).convert("RGBA")
        box = compute_crop(img.width, img.height, target_w, target_h)
        img = img.crop(box).resize((target_w, target_h), resample=PILImage.LANCZOS)
        buf = BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        return buf
    except Exception:
        return None

def fit_image_contain(src, target_w: int, target_h: int) -> Optional[BytesIO]:
    if not src:
        return None
    try:
        if hasattr(src, "seek"):
            src.seek(0)
        img = PILImage.open(src).convert("RGBA")
        scale = min(target_w / img.width, target_h / img.height)
        nw = max(1, int(round(img.width * scale)))
        nh = max(1, int(round(img.height * scale)))
        resized = img.resize((nw, nh), resample=PILImage.LANCZOS)
        canvas = PILImage.new("RGBA", (target_w, target_h), (255, 255, 255, 255))
        canvas.paste(resized, (int((target_w - nw) / 2), int((target_h - nh) / 2)),
                     resized if resized.mode == "RGBA" else None)
        buf = BytesIO()
        canvas.save(buf, format="PNG")
        buf.seek(0)
        return buf
    except Exception:
        return None

def build_logo_png() -> Optional[BytesIO]:
    for ext in ("png", "jpg", "jpeg"):
        b = to_png_bytes_from_path(os.path.join(ASSETS_DIR, f"logo.{ext}"), remove_white=False)
        if b:
            return b
    return None

def load_background_png() -> Optional[BytesIO]:
    return to_png_bytes_from_path(os.path.join(ASSETS_DIR, "background.png"), remove_white=False)

def load_unternehmensstruktur() -> Optional[BytesIO]:
    for ext in ("png", "jpg", "jpeg"):
        b = to_png_bytes_from_path(os.path.join(ASSETS_DIR, f"Unternehmensstruktur.{ext}"), remove_white=False)
        if b:
            return b
    # Fallback: organigramm.*
    for ext in ("png", "jpg", "jpeg"):
        b = to_png_bytes_from_path(os.path.join(ASSETS_DIR, f"organigramm.{ext}"), remove_white=False)
        if b:
            return b
    return None

def load_ref_images() -> List[BytesIO]:
    out: List[BytesIO] = []
    for i in range(1, 5):
        for ext in ("png", "jpg", "jpeg"):
            b = to_png_bytes_from_path(os.path.join(ASSETS_DIR, f"ref{i}.{ext}"), remove_white=False)
            if b:
                out.append(b)
                break
    return out

# ============================================================
# AI TEXT
# ============================================================
def ai_text(prompt: str) -> str:
    sys_msg = (
        "Du bist ein sachlicher Immobilienanalyst für Banken/Investoren. "
        "Keine Markdown-Formatierung, keine Sternchen, keine Bulletpoints. "
        "Klar, kompakt, ohne Wiederholungen. Keine erfundenen Zahlen/Fakten."
    )
    r = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.25,
        messages=[{"role": "system", "content": sys_msg}, {"role": "user", "content": prompt}],
    )
    return (r.choices[0].message.content or "").strip()

def sanitize_ai(text: str, max_chars: int = 1600) -> str:
    t = re.sub(r"[#_>]+", "", text or "")
    t = re.sub(r"^\s[-]\s*", "", t, flags=re.M)
    t = re.sub(r"\n{3,}", "\n\n", t).strip()
    return t[:max_chars].rstrip() if max_chars and len(t) > max_chars else t

# ============================================================
# ADDRESS HELPERS
# ============================================================
def full_address_for_maps(street_full: str, city: str) -> str:
    return f"{(street_full or '').strip()}, {(city or '').strip()}".strip().strip(",")

def format_suggestion(description: str) -> str:
    raw = (description or "").strip()
    if not raw:
        return raw
    cleaned = re.sub(r",?\s*Deutschland\s*$", "", raw, flags=re.I).strip()
    cleaned = re.sub(r"\s*,\s*", ", ", cleaned).strip(" ,")
    parts = [p.strip() for p in cleaned.split(",") if p.strip()]
    if not parts:
        return raw
    zip_part = next((p for p in parts if re.search(r"\b\d{5}\b", p)), "")
    if zip_part:
        return f"{parts[0]}, {zip_part}".strip(" ,")
    if len(parts) >= 2:
        return f"{parts[0]}, {parts[1]}".strip(" ,")
    return parts[0]

def parse_address_components(components: List[Dict]) -> Dict[str, str]:
    def pick(type_name: str) -> str:
        for comp in components or []:
            if type_name in (comp.get("types") or []):
                return (comp.get("long_name") or "").strip()
        return ""
    route = pick("route")
    number = pick("street_number")
    locality = pick("locality") or pick("postal_town") or pick("administrative_area_level_3")
    postal_code = pick("postal_code")
    district = pick("sublocality_level_1") or pick("sublocality") or pick("neighborhood")
    return {
        "street_full": f"{route} {number}".strip(),
        "city": locality,
        "district": district,
        "zip": postal_code,
    }

# ============================================================
# GOOGLE / MAPBOX HELPERS
# ============================================================
def gmaps_get(url, params, timeout=25):
    r = requests.get(url, params=params, timeout=timeout)
    if r.status_code != 200:
        raise RuntimeError(f"Google API HTTP {r.status_code}")
    return r.json()

def geocode(address: str) -> Tuple[float, float, str]:
    data = gmaps_get("https://maps.googleapis.com/maps/api/geocode/json",
                     {"address": address, "key": GMAPS_KEY, "language": "de"})
    if data.get("status") != "OK":
        raise RuntimeError(f"Geocoding fehlgeschlagen: {data.get('status')}")
    res = data["results"][0]
    loc = res["geometry"]["location"]
    return float(loc["lat"]), float(loc["lng"]), res.get("formatted_address", address)

def places_autocomplete(query: str, sessiontoken: str) -> List[Dict[str, str]]:
    if not query:
        return []
    params = {"input": query, "key": GMAPS_KEY, "language": "de",
              "components": "country:de", "types": "address"}
    if sessiontoken:
        params["sessiontoken"] = sessiontoken
    try:
        data = gmaps_get("https://maps.googleapis.com/maps/api/place/autocomplete/json", params)
    except Exception:
        return []
    if data.get("status") not in ("OK", "ZERO_RESULTS"):
        return []
    return [{"description": p.get("description", ""), "place_id": p.get("place_id", "")}
            for p in data.get("predictions", [])]

def place_details(place_id: str, sessiontoken: str) -> Dict:
    if not place_id:
        return {}
    params = {"place_id": place_id, "key": GMAPS_KEY, "language": "de",
              "fields": "geometry,address_component,formatted_address"}
    if sessiontoken:
        params["sessiontoken"] = sessiontoken
    data = gmaps_get("https://maps.googleapis.com/maps/api/place/details/json", params)
    if data.get("status") != "OK":
        raise RuntimeError(f"Place Details fehlgeschlagen: {data.get('status')}")
    return data.get("result", {}) or {}

def resolve_location_for_maps() -> Tuple[float, float, str]:
    place_id = (st.session_state.get("place_id") or "").strip()
    if place_id:
        cache = st.session_state.get("place_details_cache", {})
        details = cache.get(place_id)
        if not details:
            details = place_details(place_id, st.session_state.get("places_sessiontoken", ""))
            cache[place_id] = details
            st.session_state.place_details_cache = cache
        loc = (details.get("geometry") or {}).get("location") or {}
        if "lat" not in loc or "lng" not in loc:
            raise RuntimeError("Place Details ohne Koordinaten.")
        return float(loc["lat"]), float(loc["lng"]), details.get("formatted_address", "")
    return geocode(full_address_for_maps(st.session_state.street_full, st.session_state.city))

def places_nearby(lat: float, lng: float, place_type: str, radius: int, max_results: int):
    data = gmaps_get(
        "https://maps.googleapis.com/maps/api/place/nearbysearch/json",
        {"location": f"{lat},{lng}", "radius": radius, "type": place_type,
         "language": "de", "key": GMAPS_KEY},
    )
    if data.get("status") not in ("OK", "ZERO_RESULTS"):
        return []
    out = []
    for rr in data.get("results", [])[:max_results]:
        loc = rr.get("geometry", {}).get("location", {})
        out.append({"name": rr.get("name"), "lat": loc.get("lat"), "lng": loc.get("lng"),
                    "types": rr.get("types", [])})
    return out

def distance_matrix(origin_lat: float, origin_lng: float, dests: List[Tuple[float, float]], mode="driving"):
    if not dests:
        return []
    destinations = "|".join([f"{d[0]},{d[1]}" for d in dests])
    data = gmaps_get(
        "https://maps.googleapis.com/maps/api/distancematrix/json",
        {"origins": f"{origin_lat},{origin_lng}", "destinations": destinations,
         "mode": mode, "units": "metric", "language": "de", "key": GMAPS_KEY},
    )
    if data.get("status") != "OK":
        return [{"distance_m": None} for _ in dests]
    elements = data["rows"][0]["elements"]
    return [{"distance_m": float(el["distance"]["value"])} if el.get("status") == "OK"
            else {"distance_m": None} for el in elements]

def normalize_place_name(name: str) -> str:
    n = (name or "").strip()
    n = re.sub(r"\bCentral Station\b", "Hauptbahnhof", n, flags=re.I)
    n = re.sub(r"\bMain Station\b", "Hauptbahnhof", n, flags=re.I)
    return n

def label_from_types(types: List[str], fallback: str) -> str:
    tset = set(types or [])
    if "lodging" in tset: return "Hotel"
    if "train_station" in tset or "transit_station" in tset: return "Bahnhof"
    if "airport" in tset: return "Flughafen"
    if "supermarket" in tset or "grocery_or_supermarket" in tset: return "Supermarkt"
    if "bus_station" in tset or "bus_stop" in tset: return "Bushaltestelle"
    if "university" in tset: return "Universität"
    if "convention_center" in tset: return "Messe"
    return fallback

def pick_pois_for_macro(lat: float, lng: float) -> List[Dict]:
    """Für Makrolage: Hauptbahnhof + großer Flughafen (keine kleinen)"""
    candidates = []
    candidates += [{"fallback_label": "Bahnhof", "p": p}
                   for p in places_nearby(lat, lng, "train_station", 50000, 5)]
    candidates += [{"fallback_label": "Flughafen", "p": p}
                   for p in places_nearby(lat, lng, "airport", 150000, 5)]
    # Nur große Flughäfen: mindestens 4 Buchstaben im Namen, keine "Sonderlandeplatz" etc.
    big_airport_keywords = ["International", "Airport", "Flughafen", "Köln", "Frankfurt",
                            "München", "Berlin", "Hamburg", "Düsseldorf", "Stuttgart",
                            "Hannover", "Leipzig", "Dresden", "Nürnberg", "Bremen"]
    filtered = []
    seen = set()
    for c in candidates:
        name = (c["p"].get("name") or "").strip()
        name_lower = name.lower()
        if not name or name_lower in seen:
            continue
        lab = label_from_types(c["p"].get("types", []), c["fallback_label"])
        if lab == "Flughafen":
            if not any(kw.lower() in name_lower for kw in big_airport_keywords):
                continue
        seen.add(name_lower)
        filtered.append(c)
    dests = [(c["p"]["lat"], c["p"]["lng"]) for c in filtered
             if c["p"].get("lat") and c["p"].get("lng")]
    dists = distance_matrix(lat, lng, dests, mode="driving")
    enriched = []
    for i, c in enumerate(filtered):
        p = c["p"]
        label = label_from_types(p.get("types", []), c["fallback_label"])
        enriched.append({
            "label": label,
            "name": normalize_place_name(p.get("name")),
            "lat": p.get("lat"), "lng": p.get("lng"),
            "distance_m": dists[i]["distance_m"] if i < len(dists) else None,
        })
    enriched.sort(key=lambda x: (x["distance_m"] is None,
                                  x["distance_m"] if x["distance_m"] is not None else 1e12))
    # Liefere: 1x nächster Hauptbahnhof + 1x nächster großer Flughafen (max 2 für Makrolage)
    result = []
    got_bahn = False
    got_flug = False
    for e in enriched:
        if e["label"] == "Bahnhof" and not got_bahn:
            result.append(e); got_bahn = True
        elif e["label"] == "Flughafen" and not got_flug:
            result.append(e); got_flug = True
        if got_bahn and got_flug:
            break
    return result

def pick_pois_for_micro(lat: float, lng: float) -> List[Dict]:
    """Für Mikrolage Standortentfernungen: Bus, Bahnhof, Nahversorgung, 3 Unis, 2 Highlights"""
    tr = places_nearby(lat, lng, "train_station", 7000, 4)
    su = places_nearby(lat, lng, "supermarket", 2500, 4)
    bus = places_nearby(lat, lng, "bus_station", 1500, 3)
    uni = places_nearby(lat, lng, "university", 10000, 5)
    # Highlights: touristisch interessante Orte
    highlights_raw = places_nearby(lat, lng, "tourist_attraction", 5000, 6)

    def enrich(pl, fallback_label: str, mode="walking") -> List[Dict]:
        dests = [(p["lat"], p["lng"]) for p in pl if p.get("lat") and p.get("lng")]
        d = distance_matrix(lat, lng, dests, mode=mode)
        out = []
        for i, p in enumerate(pl):
            lbl = label_from_types(p.get("types", []), fallback_label)
            out.append({
                "name": normalize_place_name(p["name"]),
                "lat": p.get("lat"), "lng": p.get("lng"),
                "distance_m": d[i]["distance_m"] if i < len(d) else None,
                "label": lbl,
                "category": fallback_label,
            })
        out.sort(key=lambda x: (x["distance_m"] is None,
                                 x["distance_m"] if x["distance_m"] is not None else 1e12))
        return out

    result = []
    bus_e = enrich(bus, "Bushaltestelle", "walking")
    tr_e  = enrich(tr, "Bahnhof", "walking")
    su_e  = enrich(su, "Nahversorgung", "walking")
    uni_e = enrich(uni, "Universität", "driving")
    hl_e  = enrich(highlights_raw, "Highlight", "driving")

    if bus_e: result.append({**bus_e[0], "idx": "a", "group": "ÖPNV"})
    if tr_e:  result.append({**tr_e[0],  "idx": "b", "group": "ÖPNV"})
    if su_e:  result.append({**su_e[0],  "idx": "",  "group": "Nahversorgung"})
    for i, u in enumerate(uni_e[:3]):
        result.append({**u, "idx": chr(ord("c") + i), "group": "Universität"})
    for i, h in enumerate(hl_e[:2]):
        result.append({**h, "idx": chr(ord("f") + i), "group": "Highlights"})
    return result

@st.cache_data(ttl=600, show_spinner=False)
def gmaps_static_image(center: str, zoom: int, size="640x360", scale=2, maptype="hybrid") -> BytesIO:
    if not MAPBOX_KEY:
        raise RuntimeError("Mapbox API Key fehlt")
    zoom = int(max(0, min(22, int(zoom))))
    try:
        w_str, h_str = (size or "640x360").lower().split("x")
        width, height = int(w_str), int(h_str)
    except Exception:
        width, height = 640, 360
    scale_suffix = "@2x" if int(scale or 1) == 2 else ""
    lat_f, lng_f = [float(x.strip()) for x in center.split(",")]
    url = (f"https://api.mapbox.com/styles/v1/mapbox/satellite-streets-v12/static/"
           f"{lng_f},{lat_f},{zoom}/{width}x{height}{scale_suffix}")
    r = requests.get(url, params={"access_token": MAPBOX_KEY}, timeout=25)
    if r.status_code != 200 or not r.content:
        raise RuntimeError(f"Mapbox Static Fehler (HTTP {r.status_code}).")
    return BytesIO(r.content)

def render_3d_snapshot(lat: float, lng: float, zoom: float, bearing: float, pitch: float,
                       target_w: int, target_h: int) -> Optional[BytesIO]:
    if not MAPBOX_3D_TOKEN:
        return None
    width  = max(320, min(1280, int(target_w or 1280)))
    height = max(320, min(1280, int(target_h or 720)))
    zoom    = float(max(0.0, min(22.0, zoom)))
    bearing = float(max(0.0, min(360.0, bearing)))
    pitch   = float(max(0.0, min(75.0, pitch)))
    url = (f"https://api.mapbox.com/styles/v1/{MAPBOX_3D_STYLE}/static/"
           f"{lng},{lat},{zoom:.2f},{bearing:.2f},{pitch:.2f}/{width}x{height}@2x")
    r = requests.get(url, params={"access_token": MAPBOX_3D_TOKEN}, timeout=25)
    if r.status_code != 200 or not r.content:
        return None
    return BytesIO(r.content)

def render_3d_preview_html(lat: float, lng: float, zoom: float, bearing: float, pitch: float) -> str:
    token  = MAPBOX_3D_TOKEN or ""
    zoom   = float(max(12.0, min(18.5, zoom)))
    map_id = f"cosimo-3d-map-{uuid.uuid4().hex}"
    btn_id = f"cosimo-3d-snap-{uuid.uuid4().hex}"
    return f"""
    <link href="https://api.mapbox.com/mapbox-gl-js/v2.15.0/mapbox-gl.css" rel="stylesheet" />
    <div style="position:relative;width:100%;padding-top:56.25%;border-radius:12px;overflow:hidden;border:1px solid rgba(0,0,0,0.08);">
      <div id="{map_id}" style="position:absolute;inset:0;"></div>
    </div>
    <div style="display:flex;justify-content:flex-end;margin-top:8px;">
      <button id="{btn_id}" type="button" style="background:#fff;border:1px solid rgba(0,0,0,0.15);padding:6px 10px;border-radius:8px;font-size:12px;cursor:pointer;">
        Snapshot aktualisieren
      </button>
    </div>
    <script src="https://api.mapbox.com/mapbox-gl-js/v2.15.0/mapbox-gl.js"></script>
    <script src="https://unpkg.com/streamlit-component-lib@1.4.0/dist/index.js"></script>
    <script>
      mapboxgl.accessToken = "{token}";
      const map = new mapboxgl.Map({{
        container: "{map_id}", style: "mapbox://styles/{MAPBOX_3D_STYLE}",
        center: [{lng}, {lat}], zoom: {zoom}, bearing: {bearing}, pitch: {pitch}, antialias: true
      }});
      map.on("style.load", () => {{
        map.addLayer({{
          id:"3d-buildings", source:"composite", "source-layer":"building",
          filter:["==","extrude","true"], type:"fill-extrusion", minzoom:14,
          paint:{{ "fill-extrusion-color":"#d9d9d9",
                   "fill-extrusion-height":["get","height"],
                   "fill-extrusion-base":["get","min_height"],
                   "fill-extrusion-opacity":0.85 }}
        }});
      }});
      const sendSnapshot = (reason) => {{
        try {{
          const dataUrl = map.getCanvas().toDataURL("image/png");
          Streamlit.setComponentValue({{ dataUrl, reason, ts: Date.now() }});
        }} catch(e) {{ console.warn("Snapshot failed", e); }}
      }};
      map.on("load", () => {{ Streamlit.setComponentReady(); sendSnapshot("load"); }});
      map.on("moveend", () => sendSnapshot("moveend"));
      const btn = document.getElementById("{btn_id}");
      if(btn) btn.addEventListener("click", () => sendSnapshot("manual"));
    </script>
    """

def _make_map_placeholder_png(text: str, w: int = 1280, h: int = 720) -> BytesIO:
    img  = PILImage.new("RGBA", (w, h), (236, 236, 236, 255))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("Arial.ttf", 42)
    except Exception:
        font = ImageFont.load_default()
    txt   = (text or "").strip() or "Karte aktuell nicht verfügbar."
    words = txt.split()
    lines, cur = [], ""
    for wd in words:
        test = (cur + " " + wd).strip()
        if len(test) > 34 and cur:
            lines.append(cur); cur = wd
        else:
            cur = test
    if cur:
        lines.append(cur)
    lines    = lines[:4]
    sizes    = [(draw.textbbox((0, 0), ln, font=font), (draw.textbbox((0,0),ln,font=font)[3]-draw.textbbox((0,0),ln,font=font)[1])) for ln in lines]
    total_h  = max(1, sum(s[1] + 14 for _, s in sizes) - 14)
    y = (h - total_h) // 2
    for i, ln in enumerate(lines):
        bbox, th = sizes[i]
        x = (w - (bbox[2] - bbox[0])) // 2
        draw.text((x, y), ln, fill=(90, 90, 90, 255), font=font)
        y += th + 14
    out = BytesIO()
    img.save(out, format="PNG")
    out.seek(0)
    return out

def _latlng_to_pixel(lat: float, lng: float, zoom: int) -> Tuple[float, float]:
    siny  = min(max(math.sin(lat * math.pi / 180.0), -0.9999), 0.9999)
    scale = 256 * (2 ** zoom)
    x = (lng + 180.0) / 360.0 * scale
    y = (0.5 - math.log((1 + siny) / (1 - siny)) / (4 * math.pi)) * scale
    return x, y

def overlay_markers_on_static_map(
    base_img_bytes: BytesIO,
    center_lat: float, center_lng: float, zoom: int,
    pois: List[Dict], show_poi_badges: bool = True,
    project_color=(224, 5, 24, 255),
    label_override: Optional[str] = None,
) -> BytesIO:
    base_img_bytes.seek(0)
    img = PILImage.open(base_img_bytes).convert("RGBA")
    W, H = img.size
    cx, cy = _latlng_to_pixel(center_lat, center_lng, zoom)
    tlx, tly = cx - W / 2.0, cy - H / 2.0

    def w2i(lat, lng):
        xw, yw = _latlng_to_pixel(lat, lng, zoom)
        return (xw - tlx, yw - tly)

    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("Arial.ttf", 34)
        font_sm = ImageFont.truetype("Arial.ttf", 22)
    except Exception:
        font = ImageFont.load_default()
        font_sm = font

    RED = project_color

    # Standortmarker
    px, py = w2i(center_lat, center_lng)
    draw.ellipse((px-24, py-24, px+24, py+24), fill=(255,255,255,210))
    draw.ellipse((px-16, py-16, px+16, py+16), outline=RED, width=5)
    draw.ellipse((px-5,  py-5,  px+5,  py+5),  fill=RED)

    if not show_poi_badges:
        out = BytesIO(); img.save(out, format="PNG"); out.seek(0); return out

    def draw_badge(x, y, label_str, fill_color):
        r = 16
        draw.ellipse((x-r-5, y-r-5, x+r+5, y+r+5), fill=(255,255,255,230))
        draw.ellipse((x-r,   y-r,   x+r,   y+r),   fill=fill_color)
        try:
            draw.text((x, y), str(label_str), fill=(255,255,255,255), font=font_sm, anchor="mm")
        except TypeError:
            bbox = draw.textbbox((0,0), str(label_str), font=font_sm)
            tw, th = bbox[2]-bbox[0], bbox[3]-bbox[1]
            draw.text((x-tw/2, y-th/2), str(label_str), fill=(255,255,255,255), font=font_sm)

    for i, p in enumerate((pois or [])[:8], start=1):
        plat, plng = p.get("lat"), p.get("lng")
        if plat is None or plng is None:
            continue
        x, y = w2i(plat, plng)
        lbl = str(p.get("idx", i)) if p.get("idx") else str(i)
        draw_badge(x, y, lbl, RED)

    out = BytesIO(); img.save(out, format="PNG"); out.seek(0)
    return out

def try_build_map_with_fallback(lat: float, lng: float, zoom: int,
                                 pois: List[Dict], show_distances: bool,
                                 size: str = "1280x720", scale: int = 2) -> BytesIO:
    try:
        base = gmaps_static_image(center=f"{lat},{lng}", zoom=zoom, size=size, scale=scale, maptype="hybrid")
        return overlay_markers_on_static_map(base, lat, lng, zoom, pois,
                                              show_poi_badges=bool(show_distances),
                                              project_color=(224, 5, 24, 255))
    except Exception as e:
        msg = str(e)
        if "403" in msg: msg = "Mapbox: 403 (Key/Restriktionen)"
        elif "400" in msg: msg = "Mapbox: 400 (Parameter)"
        else: msg = f"Karte nicht verfügbar. ({msg})"
        return _make_map_placeholder_png(msg, w=1280, h=720)

def mapbox_size_for_slot(slot_w_in: float, slot_h_in: float) -> Tuple[str, int, int]:
    max_dim = 1280
    ratio = slot_w_in / slot_h_in if slot_h_in else 1.0
    if ratio >= 1:
        width  = max_dim
        height = int(round(max_dim / ratio))
    else:
        height = max_dim
        width  = int(round(max_dim * ratio))
    width  = max(320, min(max_dim, width))
    height = max(320, min(max_dim, height))
    return f"{width}x{height}", width, height

# ============================================================
# PPTX LOW-LEVEL PRIMITIVES
# ============================================================
def _estimate_lines(text: str, chars_per_line: int) -> int:
    if not text: return 1
    lines = 0
    for para in text.split("\n"):
        para = para.strip()
        if not para: lines += 1; continue
        lines += max(1, math.ceil(len(para) / max(1, chars_per_line)))
    return max(1, lines)

def rect(slide, x, y, w, h, fill: RGBColor, line: Optional[RGBColor] = None, lw=0.75):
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

def add_textbox(slide, x, y, w, h, text, size=11, bold=False,
                color=RGBColor(20, 20, 20), align=PP_ALIGN.LEFT,
                leading=1.10, pad=6, pad_top=4, v_anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.clear(); tf.word_wrap = True
    tf.margin_left = Pt(pad); tf.margin_right = Pt(pad)
    tf.margin_top = Pt(pad_top); tf.margin_bottom = Pt(2)
    tf.vertical_anchor = v_anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = leading
    run = p.add_run()
    run.text = text or ""
    run.font.size  = Pt(size)
    run.font.bold  = bold
    run.font.color.rgb = color
    return tb

def add_textbox_mixed(slide, x, y, w, h, segments: List[Tuple[str, bool]],
                      size=10, color=RGBColor(20,20,20), align=PP_ALIGN.JUSTIFY,
                      leading=1.25, pad=6, v_anchor=MSO_ANCHOR.TOP):
    """segments = list of (text, bold)"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.clear(); tf.word_wrap = True
    tf.margin_left = Pt(pad); tf.margin_right = Pt(pad)
    tf.margin_top = Pt(4); tf.margin_bottom = Pt(2)
    tf.vertical_anchor = v_anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = leading
    for txt, bold in segments:
        run = p.add_run()
        run.text = txt
        run.font.size  = Pt(size)
        run.font.bold  = bold
        run.font.color.rgb = color
    return tb

def add_text_autofit(slide, x, y, w, h, text, start_size=11, min_size=7.0,
                     color=RGBColor(20, 20, 20), bold=False,
                     align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.TOP):
    size = float(start_size)
    while size >= float(min_size):
        cpl = int((w * 12.0) * (11.0 / size))
        if _estimate_lines(text or "", max(10, cpl)) * ((size / 72.0) * 1.14) + 0.20 <= h:
            break
        size -= 0.5
    return add_textbox(slide, x, y, w, h, text, size=size, bold=bold,
                       color=color, align=align, v_anchor=v_anchor)

def add_picture_buf(slide, img_buf: Optional[BytesIO], x, y, w, h,
                    placeholder_text=None, placeholder_color=RGBColor(130,130,130)):
    if not img_buf:
        if placeholder_text:
            add_textbox(slide, x, y, w, h, placeholder_text, size=10,
                        color=placeholder_color, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
        return None
    img_buf.seek(0)
    return slide.shapes.add_picture(img_buf, Inches(x), Inches(y), width=Inches(w), height=Inches(h))

def _set_cell_border(cell, color="C8C8C8", width="6350"):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    for edge in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        ln = tcPr.find(qn(edge))
        if ln is None:
            ln = OxmlElement(edge); tcPr.append(ln)
        ln.set("w", width); ln.set("cap", "flat"); ln.set("cmpd", "sng"); ln.set("algn", "ctr")
        sf = ln.find(qn("a:solidFill"))
        if sf is None:
            sf = OxmlElement("a:solidFill"); ln.append(sf)
        sc = sf.find(qn("a:srgbClr"))
        if sc is None:
            sc = OxmlElement("a:srgbClr"); sf.append(sc)
        sc.set("val", color)
        pd = ln.find(qn("a:prstDash"))
        if pd is None:
            pd = OxmlElement("a:prstDash"); ln.append(pd)
        pd.set("val", "solid")

def set_cell_no_border(cell):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    for edge in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        ln = tcPr.find(qn(edge))
        if ln is None:
            ln = OxmlElement(edge); tcPr.append(ln)
        ln.set("w", "0")
        nf = ln.find(qn("a:noFill"))
        if nf is None:
            nf = OxmlElement("a:noFill"); ln.append(nf)

# ============================================================
# FIXED COMPANY DATA
# ============================================================
company_name      = "Cosimo Investment Group GmbH"
company_street    = "Stapeltor 8"
company_zip_city  = "47051 Duisburg"
company_phone     = "Tel +49 203 929600"
company_web       = "www.cosimo-group.de"
company_email     = "info@cosimo-group.de"
company_register  = "Amtsgericht Duisburg - HRB 7035"
managing_director = "Geschäftsführer: Dipl.-Ing. Oral Coskun"

# ============================================================
# STEP NAVIGATION
# ============================================================
if "step" not in st.session_state:
    st.session_state.step = 1

def set_step(n: int):
    st.session_state.step = int(n)

def ss_init(key, value):
    if key not in st.session_state:
        st.session_state[key] = value

def card_start(title: str, desc: str = ""):
    st.markdown("<div class='cos-card'>", unsafe_allow_html=True)
    st.markdown(f"<div class='cos-card-title'>{title}</div>", unsafe_allow_html=True)
    if desc:
        st.markdown(f"<div class='cos-card-desc'>{desc}</div>", unsafe_allow_html=True)

def card_end():
    st.markdown("</div>", unsafe_allow_html=True)

def get_logo_path_ui() -> Optional[str]:
    for ext in ("png", "jpg", "jpeg"):
        p = os.path.join(ASSETS_DIR, f"logo.{ext}")
        if os.path.exists(p):
            return p
    return None

# ============================================================
# HEADER / NAVIGATION
# ============================================================
logo_path_ui = get_logo_path_ui()

st.markdown('<div class="cos-shell">', unsafe_allow_html=True)
hL, hR = st.columns([1.55, 0.45], gap="large")
with hL:
    st.markdown('<div class="cos-header">', unsafe_allow_html=True)
    st.markdown(
        """<div>
          <div class="cos-title">Cosimo Expos Studio</div>
          <div class="cos-sub">Enterprise-Exposé – Strukturierter Wizard – Export als PPTX</div>
        </div>""",
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)
with hR:
    if logo_path_ui:
        st.image(logo_path_ui, width=120)

nav = st.columns(4, gap="small")
with nav[0]:
    if st.button("Adresse", use_container_width=True): set_step(1)
with nav[1]:
    if st.button("Tabelle", use_container_width=True): set_step(2)
with nav[2]:
    if st.button("Bilder",  use_container_width=True): set_step(3)
with nav[3]:
    if st.button("Export",  use_container_width=True): set_step(4)

st.markdown("<div class='cos-divider'></div>", unsafe_allow_html=True)

# ============================================================
# SESSION STATE INIT
# ============================================================
ss_init("expose_type", "Bank")
ss_init("street_full", "")
ss_init("city", "")
ss_init("district", "")
ss_init("zip", "")
ss_init("projektart", "Neubau - Mixed Use")
ss_init("macro_zoom", 9)
ss_init("micro_zoom", 17)
ss_init("folie6_zoom", 18)
ss_init("macro_show_markers", True)
ss_init("micro_show_markers", True)
ss_init("micro_3d_enabled", False)
ss_init("micro_3d_zoom", 16.2)
ss_init("micro_3d_pitch", 60.0)
ss_init("micro_3d_bearing", 20.0)
ss_init("micro_3d_snapshot_png_b64", "")
ss_init("place_id", "")
ss_init("places_sessiontoken", "")
ss_init("last_selected_place_id", "")
ss_init("place_details_cache", {})
ss_init("last_places_query", "")
ss_init("last_places_query_ts", 0.0)
ss_init("last_places_suggestions", [])
ss_init("place_lat", None)
ss_init("place_lng", None)
ss_init("site_area_m2", 0.0)
ss_init("mietflaeche_m2", 0.0)
ss_init("bgf_m2", 0.0)
ss_init("free_footnote", "")
ss_init("deckbild", None)
ss_init("visu_imgs", [])
ss_init("flurkarte", None)
ss_init("bauten_imgs", [])
ss_init("floorplans", [])
ss_init("gallery_title_choice", "Bilder aktueller Bautenstand")
ss_init("bautenstand_text", "Aktueller Bautenstand")

# Neue Tabelle (Muster-Format)
ss_init("expose_table_rows", [
    {"nutzung": "Wohnung", "fin_art": "freifinanz.", "mietflaeche": 0.0, "anzahl": 0, "nm_m2": 0.0},
])

# ============================================================
# STEP 1 – Adresse & Basis
# ============================================================
if st.session_state.step == 1:
    card_start("Adresse & Basis", "Zentrale Projektdaten für Titelseiten und Karten.")
    a1, a3, a4 = st.columns([1.55, 1.0, 1.0], gap="large")
    with a1:
        st.session_state.street_full = st.text_input("Straße inkl. Hausnummer",
                                                      value=st.session_state.street_full)
        street_query  = (st.session_state.street_full or "").strip()
        suggestions   = []
        if len(street_query) >= 4:
            if not st.session_state.places_sessiontoken:
                st.session_state.places_sessiontoken = uuid.uuid4().hex
            now_m = time.monotonic()
            if (street_query == st.session_state.last_places_query
                    and now_m - float(st.session_state.last_places_query_ts) < 0.4):
                suggestions = st.session_state.last_places_suggestions
            else:
                suggestions = places_autocomplete(street_query, st.session_state.places_sessiontoken)
                st.session_state.last_places_query = street_query
                st.session_state.last_places_query_ts = now_m
                st.session_state.last_places_suggestions = suggestions

        if len(suggestions) >= 2:
            options = [{"label": format_suggestion(s.get("description", "")),
                        "place_id": s.get("place_id", "")}
                       for s in suggestions
                       if format_suggestion(s.get("description", "")) and s.get("place_id")]
            if options:
                selected_label = st.selectbox("Adresse auswählen",
                                              [o["label"] for o in options],
                                              index=None, placeholder="Adresse auswählen")
                if selected_label:
                    selected = next((o for o in options if o["label"] == selected_label), None)
                    new_pid  = (selected or {}).get("place_id", "")
                    if new_pid and new_pid != st.session_state.last_selected_place_id:
                        try:
                            details = place_details(new_pid, st.session_state.places_sessiontoken)
                        except Exception:
                            details = {}
                        if details:
                            parsed = parse_address_components(details.get("address_components", []))
                            if parsed.get("street_full"):
                                st.session_state.street_full = parsed["street_full"]
                            if parsed.get("city"):
                                st.session_state.city = parsed["city"]
                            if parsed.get("district"):
                                st.session_state.district = parsed["district"]
                            st.session_state.zip = parsed.get("zip", "")
                            st.session_state.place_id = new_pid
                            st.session_state.last_selected_place_id = new_pid
                            st.session_state.place_details_cache[new_pid] = details
                            loc = (details.get("geometry") or {}).get("location") or {}
                            if "lat" in loc and "lng" in loc:
                                st.session_state.place_lat = float(loc["lat"])
                                st.session_state.place_lng = float(loc["lng"])
                            st.session_state.places_sessiontoken = uuid.uuid4().hex
                            st.rerun()
    with a3:
        st.session_state.city     = st.text_input("Stadt",          value=st.session_state.city)
    with a4:
        st.session_state.district = st.text_input("Stadtteil/Bezirk", value=st.session_state.district)

    st.session_state.projektart = st.text_input("Projektart (Titel)", value=st.session_state.projektart)
    card_end()

    card_start("Karten-Einstellung", "Zoom & Distanzpunkte.")
    z1, z2, z3 = st.columns(3, gap="large")
    with z1:
        st.session_state.macro_zoom = st.slider("Makrolage Zoom", 4, 16, int(st.session_state.macro_zoom))
    with z2:
        st.session_state.micro_zoom = st.slider("Mikrolage Zoom", 12, 20, int(st.session_state.micro_zoom))
    with z3:
        st.session_state.folie6_zoom = st.slider("Folie 6 – separater Zoom (enger)", 14, 22, int(st.session_state.folie6_zoom))

    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.session_state.macro_show_markers = st.checkbox("Makrolage: Distanzmarker",
                                                           value=bool(st.session_state.macro_show_markers))
        st.session_state.micro_show_markers = st.checkbox("Mikrolage: Distanzmarker",
                                                           value=bool(st.session_state.micro_show_markers))
    with c2:
        st.session_state.micro_3d_enabled = st.checkbox("3D-Maps aktivieren",
                                                         value=bool(st.session_state.micro_3d_enabled))
        if st.session_state.micro_3d_enabled:
            st.session_state.micro_3d_zoom    = st.slider("3D Zoom",    12.0, 18.5, float(st.session_state.micro_3d_zoom),    step=0.1)
            st.session_state.micro_3d_pitch   = st.slider("3D Pitch",   0.0,  75.0, float(st.session_state.micro_3d_pitch),   step=1.0)
            st.session_state.micro_3d_bearing = st.slider("3D Bearing", 0.0, 360.0, float(st.session_state.micro_3d_bearing), step=1.0)
    card_end()

    card_start("Karten-Vorschau", "Vorschau entspricht der PowerPoint.")
    try:
        lat, lng, _ = resolve_location_for_maps()
        macro_pois  = pick_pois_for_macro(lat, lng)
        micro_pois  = pick_pois_for_micro(lat, lng)
        pL, pR = st.columns(2, gap="large")
        with pL:
            st.markdown("<div class='small-muted'><b>Makrolage</b></div>", unsafe_allow_html=True)
            m = try_build_map_with_fallback(lat, lng, int(st.session_state.macro_zoom),
                                            macro_pois, bool(st.session_state.macro_show_markers))
            st.image(m, use_container_width=True)
        with pR:
            if st.session_state.micro_3d_enabled:
                token = get_mapbox_3d_token()
                if not token:
                    st.error("Mapbox Token fehlt.")
                else:
                    html = render_3d_preview_html(lat, lng,
                                                  float(st.session_state.micro_3d_zoom),
                                                  float(st.session_state.micro_3d_bearing),
                                                  float(st.session_state.micro_3d_pitch))
                    st.components.v1.html(html, height=440, scrolling=False)
                    if st.button("3D-Snapshot für Export speichern"):
                        snap = render_3d_snapshot(lat, lng,
                                                   float(st.session_state.micro_3d_zoom),
                                                   float(st.session_state.micro_3d_bearing),
                                                   float(st.session_state.micro_3d_pitch),
                                                   1280, 720)
                        if snap:
                            b64 = base64.b64encode(snap.getvalue()).decode("utf-8")
                            st.session_state.micro_3d_snapshot_png_b64 = f"data:image/png;base64,{b64}"
            else:
                st.markdown("<div class='small-muted'><b>Mikrolage</b></div>", unsafe_allow_html=True)
                mi = try_build_map_with_fallback(lat, lng, int(st.session_state.micro_zoom),
                                                 micro_pois, bool(st.session_state.micro_show_markers))
                st.image(mi, use_container_width=True)
    except Exception as e:
        st.error(f"Karten-Vorschau nicht möglich: {e}")
    card_end()

# ============================================================
# NEUE TABELLENLOGIK – Muster-Format
# ============================================================
NUTZUNG_OPTS = ["Wohnung", "Gewerbe", "Stellplatz", "Garage"]
FIN_ART_OPTS = ["freifinanz.", "gefördert", "Eigennutzung", "sonstige"]

def compute_expose_table(rows: List[Dict]) -> Tuple[List[List[str]], Dict]:
    """Berechnet Tabelle nach Muster: Nutzung / Fin.-Art / Mietfläche / Anzahl / ME⌀ / NM/m² / NM p.a."""
    header = ["Nutzung", "Fin.-Art", "Mietfläche", "Anzahl", "ME\u00d8", "NM/m\u00b2", "NM\u00a0p.a."]
    result_rows = [header]
    sum_mf = 0.0; sum_qty = 0; sum_nma = 0.0

    for row in rows:
        mf  = float(row.get("mietflaeche") or 0.0)
        qty = int(row.get("anzahl") or 0)
        nm2 = float(row.get("nm_m2") or 0.0)
        me_avg = (mf / qty) if qty else 0.0
        nm_pa  = mf * nm2 * 12.0
        sum_mf  += mf; sum_qty += qty; sum_nma += nm_pa
        result_rows.append([
            row.get("nutzung", "-"),
            row.get("fin_art", "-"),
            area(mf) if mf else "-",
            str(qty) if qty else "-",
            area(me_avg) if me_avg else "-",
            f"{num_de(nm2, 2)}{NBSP}€/m²" if nm2 else "-",
            euro(nm_pa) if nm_pa else "-",
        ])

    result_rows.append([
        "SUMME", "",
        area(sum_mf) if sum_mf else "-",
        str(sum_qty) if sum_qty else "-",
        "", "",
        euro(sum_nma) if sum_nma else "-",
    ])
    totals = {"sum_mf": sum_mf, "sum_qty": sum_qty, "sum_nma": sum_nma}
    return result_rows, totals

def build_table_rows_kurzeln() -> Tuple[List[List[str]], Dict[str, float]]:
    """Wrapper für Kompatibilität – gibt die neue Muster-Tabelle zurück"""
    rows, totals_new = compute_expose_table(st.session_state.expose_table_rows)
    totals = {
        "sum_bgf":    float(st.session_state.bgf_m2 or 0.0),
        "sum_nf":     float(st.session_state.mietflaeche_m2 or 0.0),
        "sum_nm_month": totals_new["sum_nma"] / 12.0,
        "sum_nme":    totals_new["sum_nma"],
    }
    return rows, totals

# ============================================================
# STEP 2 – Tabelle / Eckdaten
# ============================================================
if st.session_state.step == 2:
    card_start("Grundstück & Flächen", "Basiswerte für Tabelle und PPTX.")
    g1, g2, g3 = st.columns(3, gap="large")
    with g1:
        st.session_state.site_area_m2 = st.number_input(
            "Grundstücksgröße (m²)", 0.0, value=float(st.session_state.site_area_m2))
    with g2:
        st.session_state.mietflaeche_m2 = st.number_input(
            "Mietfläche gesamt (m²)", 0.0, value=float(st.session_state.mietflaeche_m2))
    with g3:
        st.session_state.bgf_m2 = st.number_input(
            "BGF gesamt (m²)", 0.0, value=float(st.session_state.bgf_m2))
    card_end()

    card_start("Nutzungstabelle", "Anzahl Zeilen wählen, dann Nutzungen und Zahlen eintragen.")
    n_rows = st.number_input("Anzahl Zeilen", min_value=1, max_value=20,
                             value=len(st.session_state.expose_table_rows), step=1)
    n_rows = int(n_rows)
    # Zeilen anpassen
    while len(st.session_state.expose_table_rows) < n_rows:
        st.session_state.expose_table_rows.append(
            {"nutzung": "Wohnung", "fin_art": "freifinanz.", "mietflaeche": 0.0, "anzahl": 0, "nm_m2": 0.0})
    if len(st.session_state.expose_table_rows) > n_rows:
        st.session_state.expose_table_rows = st.session_state.expose_table_rows[:n_rows]

    for idx in range(n_rows):
        row = st.session_state.expose_table_rows[idx]
        st.markdown(f"<div class='small-muted'><b>Zeile {idx+1}</b></div>", unsafe_allow_html=True)
        c1, c2, c3, c4, c5 = st.columns([1.2, 1.0, 1.0, 0.7, 1.0], gap="small")
        with c1:
            nutzung_idx = NUTZUNG_OPTS.index(row["nutzung"]) if row["nutzung"] in NUTZUNG_OPTS else 0
            row["nutzung"] = st.selectbox("Nutzung", NUTZUNG_OPTS, index=nutzung_idx,
                                          key=f"nutz_{idx}")
        with c2:
            fin_idx = FIN_ART_OPTS.index(row["fin_art"]) if row["fin_art"] in FIN_ART_OPTS else 0
            row["fin_art"] = st.selectbox("Fin.-Art", FIN_ART_OPTS, index=fin_idx,
                                          key=f"fin_{idx}")
        with c3:
            row["mietflaeche"] = st.number_input("Mietfläche (m²)", 0.0,
                                                  value=float(row.get("mietflaeche") or 0.0),
                                                  key=f"mf_{idx}")
        with c4:
            row["anzahl"] = st.number_input("Anzahl", 0,
                                             value=int(row.get("anzahl") or 0),
                                             key=f"qty_{idx}")
        with c5:
            row["nm_m2"] = st.number_input("NM/m² (€)", 0.0,
                                            value=float(row.get("nm_m2") or 0.0),
                                            key=f"nm2_{idx}")
        # Berechnungen anzeigen
        mf  = float(row.get("mietflaeche") or 0.0)
        qty = int(row.get("anzahl") or 0)
        nm2 = float(row.get("nm_m2") or 0.0)
        me_avg = (mf / qty) if qty else 0.0
        nm_pa  = mf * nm2 * 12.0
        st.markdown(
            f"<div class='small-muted'>ME\u00d8: <b>{area(me_avg) if me_avg else '–'}</b> &nbsp;|&nbsp; "
            f"NM p.a.: <b>{euro(nm_pa) if nm_pa else '–'}</b></div>",
            unsafe_allow_html=True,
        )
        st.session_state.expose_table_rows[idx] = row
        st.markdown("<div class='cos-divider'></div>", unsafe_allow_html=True)

    # Summen
    _, totals_preview = compute_expose_table(st.session_state.expose_table_rows)
    kk1, kk2, kk3 = st.columns(3, gap="large")
    with kk1: st.metric("Mietfläche gesamt",  area(totals_preview["sum_mf"]) if totals_preview["sum_mf"] else "-")
    with kk2: st.metric("Einheiten gesamt",   str(totals_preview["sum_qty"]) if totals_preview["sum_qty"] else "-")
    with kk3: st.metric("NM p.a.",            euro(totals_preview["sum_nma"]) if totals_preview["sum_nma"] else "-")
    card_end()

    card_start("Preview: Tabelle", "Berechnete Tabelle für Export-Vorschau.")
    preview_rows, _ = compute_expose_table(st.session_state.expose_table_rows)
    header_p = preview_rows[0]
    body_p   = preview_rows[1:]
    table_as_dicts = [dict(zip(header_p, r + [""] * (len(header_p) - len(r)))) for r in body_p]
    st.dataframe(table_as_dicts, use_container_width=True, hide_index=True)
    card_end()

    card_start("Freie Fußnote", "Optionaler Zusatz für die Tabelle.")
    st.session_state.free_footnote = st.text_area("Fußnote(n) (frei)",
                                                    value=st.session_state.free_footnote, height=90)
    card_end()

# ============================================================
# STEP 3 – Uploads
# ============================================================
def uniq_by_content(upload_list):
    seen, out = set(), []
    for u in upload_list or []:
        try:
            key = (getattr(u, "name", ""), getattr(u, "size", None))
        except Exception:
            key = (id(u), None)
        if key in seen: continue
        seen.add(key); out.append(u)
    return out

def show_filenames(files, title: str):
    files = [f for f in (files or []) if f]
    if not files:
        st.markdown(f"<div class='small-muted'>{title}: –</div>", unsafe_allow_html=True)
        return
    names = [getattr(f, "name", "Datei") for f in files]
    st.markdown(f"<div class='small-muted'><b>{title}:</b> " + " – ".join(names) + "</div>",
                unsafe_allow_html=True)

TITLE_CHOICES = [
    "Bilder aktueller Bautenstand",
    "Aktuelle Objektbilder (Bestand)",
    "Bestandsbilder – Zustand bei Ankauf",
    "Modernisierung – aktueller Stand",
    "Kernsanierung – aktueller Stand",
    "Projektstatus / Dokumentation",
]

if st.session_state.step == 3:
    card_start("Bilder & Medien", "Uploads – nur Dateinamen werden angezeigt.")
    st.session_state.gallery_title_choice = st.selectbox(
        "Titel Bildstrecke",
        TITLE_CHOICES,
        index=TITLE_CHOICES.index(st.session_state.gallery_title_choice)
              if st.session_state.gallery_title_choice in TITLE_CHOICES else 0,
    )
    st.session_state.bautenstand_text = st.text_input("Bautenstand-Titel (frei)",
                                                       value=st.session_state.bautenstand_text)
    card_end()

    card_start("Uploads")
    upA, upB = st.columns([1.05, 1.0], gap="large")
    with upA:
        deckbild  = st.file_uploader("Deckblatt-Bild",   ["png","jpg","jpeg"], key="deck")
        visu_imgs = st.file_uploader("Visualisierungen (mehrere)", ["png","jpg","jpeg"],
                                     accept_multiple_files=True, key="visus")
        flurkarte = st.file_uploader("Flurkarte (optional)", ["png","jpg","jpeg"], key="flur")
        show_filenames([deckbild] if deckbild else [], "Deckblatt")
        show_filenames(visu_imgs or [], "Visualisierungen")
        show_filenames([flurkarte] if flurkarte else [], "Flurkarte")
    with upB:
        bauten_imgs = st.file_uploader("Bilder Bautenstand/Objekt (bis 8 pro Folie)",
                                        ["png","jpg","jpeg"], accept_multiple_files=True, key="bau")
        floorplans  = st.file_uploader("Grundrisse (pro Folie 1)",
                                        ["png","jpg","jpeg"], accept_multiple_files=True, key="fp")
        show_filenames(bauten_imgs or [], "Bilderstrecke")
        show_filenames(floorplans  or [], "Grundrisse")
    card_end()

    st.session_state.deckbild    = deckbild
    st.session_state.visu_imgs   = visu_imgs or []
    st.session_state.flurkarte   = flurkarte
    st.session_state.bauten_imgs = bauten_imgs or []
    st.session_state.floorplans  = floorplans or []

# ============================================================
# AI TEXT BUILDERS
# ============================================================
def build_project_description_bold(rows_table, totals, site_area, bgf, mietflaeche) -> List[Tuple[str, bool]]:
    """Fließtext mit fett markierten Schlüsselwerten – gibt segments-Liste zurück"""
    prompt = (
        f"Schreibe einen professionellen, bankfähigen Fließtext (4–5 Absätze, ca. 180–220 Wörter) "
        f"für die Exposé-Seite 'Vorhabensbeschreibung'. "
        f"Nutze ausschließlich diese Daten. Keine Bulletpoints, keine Sternchen. "
        f"Folgende Werte sollen klar im Text vorkommen: "
        f"Adresse '{st.session_state.street_full}, {st.session_state.city}', "
        f"Grundstücksgröße ca. {site_area:.0f} m², "
        f"BGF ca. {bgf:.0f} m², "
        f"Mietfläche ca. {mietflaeche:.0f} m², "
        f"Anzahl Einheiten und Stellplätze aus Tabelle. "
        f"Tabelleninhalt: {rows_table[1:-1]}. "
        f"Projektart: {st.session_state.projektart}."
    )
    raw = sanitize_ai(ai_text(prompt), max_chars=1400)

    # Schlüsselbegriffe fett markieren
    bold_patterns = [
        st.session_state.street_full,
        st.session_state.city,
        st.session_state.district,
        st.session_state.projektart,
        "Grundstücksgröße", "Grundstück", "BGF", "Bruttogeschossfläche",
        "Mietfläche", "Wohnfläche", "Nutzfläche",
        "Wohneinheiten", "Einheiten", "Stellplätze", "Garagen",
    ]
    # Einfache Segmentierung: Bold-Muster hervorheben
    segments: List[Tuple[str, bool]] = []
    remaining = raw
    for pat in bold_patterns:
        pat = pat.strip()
        if not pat:
            continue
        idx = remaining.find(pat)
        if idx != -1:
            if idx > 0:
                segments.append((remaining[:idx], False))
            segments.append((pat, True))
            remaining = remaining[idx + len(pat):]
    if remaining:
        segments.append((remaining, False))
    return segments if segments else [(raw, False)]

def build_makrolage_text() -> str:
    prompt = (
        f"Erstelle einen bankfähigen Fließtext zur Makrolage (4 Absätze, ca. 150–190 Wörter) "
        f"für {st.session_state.street_full}, {st.session_state.city}. "
        f"Fokus: wirtschaftliche Bedeutung der Stadt/Region, überregionale Anbindung (Autobahn/Bahn), "
        f"Einwohner, Wirtschaftsstruktur, Wohnraumnachfrage. Keine erfundenen Zahlen."
    )
    return sanitize_ai(ai_text(prompt), max_chars=1300)

def build_mikrolage_text() -> str:
    prompt = (
        f"Erstelle einen bankfähigen Fließtext zur Mikrolage (4 Absätze, ca. 150–190 Wörter) "
        f"für {st.session_state.street_full}, {st.session_state.city} ({st.session_state.district}). "
        f"Fokus: Stadtteil, Nahversorgung, ÖPNV-Anbindung, Schulen/Unis, Qualität des Umfelds, "
        f"Nähe zur Innenstadt. Keine erfundenen Zahlen."
    )
    return sanitize_ai(ai_text(prompt), max_chars=1300)

# ============================================================
# PPTX BUILD HELPERS
# ============================================================
def _add_background_slide(prs, background_png: Optional[BytesIO], W=13.333, H=7.5):
    """Gibt neues Slide mit Hintergrundbild zurück"""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    if background_png:
        background_png.seek(0)
        s.shapes.add_picture(background_png, Inches(0), Inches(0), width=Inches(W), height=Inches(H))
    else:
        set_bg(s, SLIDE_BG)
    return s

def _add_slide_header(slide, title_txt: str, logo_png: Optional[BytesIO],
                      W=13.333, M=0.40):
    """
    Muster-Header: roter Block links (0,0 → 0.55 × 1.05), Folientitel daneben,
    Trennlinie unten, Logo rechts oben.
    """
    # Roter Block links oben (Muster: markantes rotes Quadrat)
    rect(slide, 0, 0, 0.55, 1.05, fill=ACC_RED)
    # Folientitel
    add_textbox(slide, 0.72, 0.12, W - 0.72 - 2.50, 0.82,
                title_txt, size=26, bold=False, color=TEXT_DARK,
                align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE, pad=0, pad_top=0)
    # Trennlinie unter Titel
    rect(slide, 0.72, 0.98, W - 0.72 - 0.30, 0.025, fill=RGBColor(180, 180, 180))
    # Logo
    if logo_png:
        logo_png.seek(0)
        slide.shapes.add_picture(logo_png, Inches(W - 2.30), Inches(0.08),
                                  width=Inches(2.10), height=Inches(0.78))

# ============================================================
# MUSTER-PPTX TABLE (Folie 2)
# ============================================================
def _add_muster_table(slide, x, y, w, rows_data: List[List[str]],
                       bg_main=RGBColor(68, 68, 68),
                       bg_sub=RGBColor(100, 100, 100)):
    """
    Erzeugt eine Tabelle im Muster-Stil:
    – Dunkelgrauer Header
    – Zebra-Zeilen
    – Summenzeile fett
    Spaltenbreiten: Nutzung / Fin.Art / Mietfläche / Anzahl / ME⌀ / NM/m² / NM p.a.
    """
    if not rows_data:
        return
    n_rows = len(rows_data)
    n_cols = max(len(r) for r in rows_data)
    row_h_pt = 20
    total_h  = (n_rows * row_h_pt) / 72.0 + 0.05

    tbl = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y),
                                   Inches(w), Inches(total_h)).table

    # Spaltenbreiten (proportional zum Muster)
    col_props = [0.20, 0.14, 0.18, 0.10, 0.14, 0.12, 0.12]
    for i in range(n_cols):
        p = col_props[i] if i < len(col_props) else 1.0 / n_cols
        tbl.columns[i].width = Inches(w * p)

    for r_idx in range(n_rows):
        tbl.rows[r_idx].height = Pt(row_h_pt)
        row_data = rows_data[r_idx]
        is_header  = (r_idx == 0)
        is_sum     = (r_idx == n_rows - 1 and n_rows > 1)
        for c_idx in range(n_cols):
            cell = tbl.cell(r_idx, c_idx)
            tf   = cell.text_frame
            tf.clear(); tf.word_wrap = False
            tf.margin_left = Pt(5); tf.margin_right = Pt(5)
            tf.margin_top  = Pt(2); tf.margin_bottom = Pt(2)
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE

            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.RIGHT
            run = p.add_run()
            run.text = str(row_data[c_idx]) if c_idx < len(row_data) else ""
            run.font.size  = Pt(8.5)
            run.font.bold  = (is_header or is_sum)

            if is_header:
                cell.fill.solid(); cell.fill.fore_color.rgb = bg_main
                run.font.color.rgb = TEXT_WHITE
            elif is_sum:
                cell.fill.solid(); cell.fill.fore_color.rgb = bg_main
                run.font.color.rgb = TEXT_WHITE
            else:
                fill_color = TABLE_ZEBRA if r_idx % 2 == 0 else WHITE
                cell.fill.solid(); cell.fill.fore_color.rgb = fill_color
                run.font.color.rgb = TEXT_DARK
            _set_cell_border(cell, color="FFFFFF", width="3175")

    return tbl

def _add_mini_stats_table(slide, x, y, w, site_area, mietflaeche, bgf):
    """
    Kleines Kennzahlen-Rechteck wie im Muster:
    Grundstücksgröße | Mietfläche | BGF – je in einer dunklen Zeile
    """
    rows = [
        ("Grundstücksgröße", area(site_area, 0) if site_area else "–"),
        ("Mietfläche",       area(mietflaeche, 0) if mietflaeche else "–"),
        ("BGF",              area(bgf, 0) if bgf else "–"),
    ]
    row_h = 0.38
    for i, (label, value) in enumerate(rows):
        yy = y + i * (row_h + 0.02)
        rect(slide, x, yy, w, row_h, fill=TABLE_HEADER)
        add_textbox(slide, x + 0.12, yy, w * 0.55, row_h, label,
                    size=9.5, bold=True, color=TEXT_WHITE,
                    v_anchor=MSO_ANCHOR.MIDDLE, pad=0, pad_top=0)
        add_textbox(slide, x + w * 0.55, yy, w * 0.43, row_h, value,
                    size=9.5, bold=True, color=TEXT_WHITE,
                    align=PP_ALIGN.RIGHT, v_anchor=MSO_ANCHOR.MIDDLE, pad=0, pad_top=0)
    return y + len(rows) * (row_h + 0.02)

# ============================================================
# MAIN PPTX BUILD
# ============================================================
def build_pptx() -> Tuple[BytesIO, str]:
    prs = Presentation()
    prs.slide_width  = Inches(13.333)
    prs.slide_height = Inches(7.5)
    W, H = 13.333, 7.5
    M = 0.40   # Rand

    logo_png       = build_logo_png()
    background_png = load_background_png()

    nowb       = datetime.now(ZoneInfo("Europe/Berlin"))
    stand_val  = nowb.strftime("%d.%m.%Y")

    # Lade-Helper
    deckbild    = st.session_state.get("deckbild", None)
    visu_imgs   = st.session_state.get("visu_imgs", [])
    flurkarte   = st.session_state.get("flurkarte", None)
    bauten_imgs = st.session_state.get("bauten_imgs", [])
    floorplans  = st.session_state.get("floorplans", [])

    deck_buf       = fit_image_cover(deckbild, 3200, 2100) if deckbild else None
    visu_uploads   = uniq_by_content([u for u in (visu_imgs or []) if u])
    flurkarte_buf  = fit_image_contain(flurkarte, 3200, 2200) if flurkarte else None

    site_area   = float(st.session_state.site_area_m2   or 0.0)
    mietflaeche = float(st.session_state.mietflaeche_m2 or 0.0)
    bgf         = float(st.session_state.bgf_m2         or 0.0)
    footnote    = (st.session_state.get("free_footnote") or "").strip()

    rows_table, totals = build_table_rows_kurzeln()

    # Geo
    lat, lng, _ = resolve_location_for_maps()
    macro_pois  = pick_pois_for_macro(lat, lng)
    micro_pois  = pick_pois_for_micro(lat, lng)

    # ──────────────────────────────────────────────────────────────
    # FOLIE 1 – DECKBLATT
    # Muster: Bild links (ca. 74% Breite), rechts oben Dunkelgrau + Texte,
    # rechts unten Hellgrau + Logo + Impressum
    # ──────────────────────────────────────────────────────────────
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s1, SLIDE_BG)

    IMG_W  = 9.73   # ~73% von 13.333
    IMG_X  = 0.0
    RIGHT_X = IMG_W
    RIGHT_W = W - IMG_W

    # Deckblattbild links (volle Folienhöhe)
    if deck_buf:
        deck_fit = fit_image_cover(deck_buf, int(IMG_W * 96 * 2), int(H * 96 * 2))
        if deck_fit:
            deck_fit.seek(0)
            s1.shapes.add_picture(deck_fit, Inches(IMG_X), Inches(0),
                                   width=Inches(IMG_W), height=Inches(H))
    else:
        rect(s1, IMG_X, 0, IMG_W, H, fill=RGBColor(200, 200, 200))
        add_textbox(s1, IMG_X + 0.3, H/2 - 0.3, IMG_W - 0.6, 0.6,
                    "Kein Deckblattbild hochgeladen.",
                    size=14, color=RGBColor(100,100,100),
                    align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)

    # Rechts oben – Dunkelgrau (ca. 62% der Höhe)
    DARK_H = H * 0.60
    rect(s1, RIGHT_X, 0, RIGHT_W, DARK_H, fill=DARK_GREY)

    # Projekttitel + Adresse zentriert im dunkelgrauen Bereich
    add_textbox(s1,
                RIGHT_X + 0.18, DARK_H * 0.12,
                RIGHT_W - 0.36, 0.72,
                st.session_state.projektart,
                size=22, bold=False, color=WHITE,
                align=PP_ALIGN.RIGHT, v_anchor=MSO_ANCHOR.MIDDLE, pad=0, pad_top=0)
    add_textbox(s1,
                RIGHT_X + 0.18, DARK_H * 0.12 + 0.82,
                RIGHT_W - 0.36, 0.50,
                st.session_state.city,
                size=15, bold=False, color=WHITE,
                align=PP_ALIGN.RIGHT, v_anchor=MSO_ANCHOR.MIDDLE, pad=0, pad_top=0)
    add_textbox(s1,
                RIGHT_X + 0.18, DARK_H * 0.12 + 1.42,
                RIGHT_W - 0.36, 0.48,
                st.session_state.street_full,
                size=15, bold=False, color=WHITE,
                align=PP_ALIGN.RIGHT, v_anchor=MSO_ANCHOR.MIDDLE, pad=0, pad_top=0)

    # Rechts unten – Hellgrau (restliche ~40% der Höhe)
    LIGHT_H = H - DARK_H
    rect(s1, RIGHT_X, DARK_H, RIGHT_W, LIGHT_H, fill=MID_GREY)

    # Logo im hellgrauen Bereich
    if logo_png:
        logo_png.seek(0)
        logo_w = min(RIGHT_W - 0.40, 2.40)
        logo_h = 0.80
        logo_x = RIGHT_X + (RIGHT_W - logo_w) / 2
        logo_y = DARK_H + 0.22
        s1.shapes.add_picture(logo_png, Inches(logo_x), Inches(logo_y),
                               width=Inches(logo_w), height=Inches(logo_h))

    # Impressum
    impressum_lines = [
        company_name,
        f"{company_street}. {company_zip_city}",
        "",
        company_phone,
        company_web,
        company_email,
    ]
    impressum_txt = "\n".join(impressum_lines)
    imp_y = DARK_H + 1.18
    add_textbox(s1,
                RIGHT_X + 0.18, imp_y,
                RIGHT_W - 0.36, H - imp_y - 0.10,
                impressum_txt,
                size=9.0, bold=False, color=TEXT_DARK,
                align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.TOP,
                leading=1.35, pad=0, pad_top=0)

    # ──────────────────────────────────────────────────────────────
    # FOLIE 2 – VORHABENSBESCHREIBUNG + TABELLE + FLURKARTE
    # Muster: Links Fließtext (mit fetten Schlüsselwörtern) + Tabelle,
    # Rechts oben Flurkarte, darunter Kennzahlen-Boxen + Detailtabelle
    # ──────────────────────────────────────────────────────────────
    s2 = _add_background_slide(prs, background_png)
    _add_slide_header(s2, "Vorhabensbeschreibung", logo_png)

    CONTENT_Y = 1.18
    CONTENT_H = H - CONTENT_Y - 0.12
    LEFT_W    = 6.10
    GAP_X     = 0.25
    RIGHT_X2  = M + LEFT_W + GAP_X
    RIGHT_W2  = W - M - LEFT_W - GAP_X - M

    # Fließtext links
    desc_h = 3.55
    desc_segments = build_project_description_bold(rows_table, totals, site_area, bgf, mietflaeche)
    desc_full = "".join(t for t, _ in desc_segments)
    add_text_autofit(s2, M, CONTENT_Y, LEFT_W, desc_h, desc_full,
                     start_size=9.8, min_size=7.5, color=TEXT_DARK, align=PP_ALIGN.JUSTIFY)

    # Mini-Kennzahlen-Tabelle links (unter Fließtext)
    stats_y = CONTENT_Y + desc_h + 0.20
    after_stats = _add_mini_stats_table(s2, M, stats_y, LEFT_W, site_area, mietflaeche, bgf)

    # Detailtabelle links (unter Kennzahlen)
    tbl_y = after_stats + 0.14
    tbl_h_avail = H - tbl_y - 0.18
    _add_muster_table(s2, M, tbl_y, LEFT_W, rows_table)

    if footnote:
        fn_y = H - 0.28
        add_textbox(s2, M, fn_y, LEFT_W, 0.24, footnote,
                    size=8.0, color=TEXT_MUTED, align=PP_ALIGN.LEFT, pad=0)

    # Flurkarte rechts oben
    flur_h = 3.55
    rect(s2, RIGHT_X2, CONTENT_Y, RIGHT_W2, flur_h, fill=SOFT_FILL)
    if flurkarte_buf:
        fc = fit_image_contain(flurkarte_buf, int(RIGHT_W2 * 96 * 2), int(flur_h * 96 * 2))
        add_picture_buf(s2, fc, RIGHT_X2 + 0.06, CONTENT_Y + 0.06,
                        RIGHT_W2 - 0.12, flur_h - 0.12)
    else:
        add_textbox(s2, RIGHT_X2 + 0.12, CONTENT_Y + flur_h/2 - 0.2, RIGHT_W2 - 0.24, 0.4,
                    "Flurkarte hochladen (Schritt 3)", size=9, color=TEXT_MUTED,
                    align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)

    # ──────────────────────────────────────────────────────────────
    # FOLIE 3 – MAKROLAGE
    # Links: Text (4 Absätze) + Distanzen (HBF + Flughafen)
    # Rechts: Makrolage-Karte mit Markierungen
    # ──────────────────────────────────────────────────────────────
    s3 = _add_background_slide(prs, background_png)
    _add_slide_header(s3, "Makrolage", logo_png)

    L_W3   = 6.10
    GAP3   = 0.25
    R_X3   = M + L_W3 + GAP3
    R_W3   = W - M - L_W3 - GAP3 - M
    CY3    = 1.22

    macro_text = build_makrolage_text()
    txt_h3 = 4.60
    add_text_autofit(s3, M, CY3, L_W3, txt_h3, macro_text,
                     start_size=9.8, min_size=7.4, color=TEXT_DARK, align=PP_ALIGN.JUSTIFY)

    # Distanzen (Projektstandort + Bahnhof + Flughafen)
    dist_y3 = CY3 + txt_h3 + 0.16
    dist_h3 = H - dist_y3 - 0.12

    # Roter Pin-Marker (Projektstandort)
    rect(s3, M, dist_y3, 0.22, 0.22, fill=ACC_RED)
    add_textbox(s3, M + 0.28, dist_y3 - 0.02, L_W3 - 0.40, 0.28,
                "Projektstandort", size=9.5, bold=True, color=TEXT_DARK,
                v_anchor=MSO_ANCHOR.MIDDLE, pad=0)

    pin_y = dist_y3 + 0.34
    for i, poi in enumerate(macro_pois[:2]):
        row_y = pin_y + i * 0.34
        num_txt = str(i + 1)
        # Nummerierter Badge
        rect(s3, M, row_y, 0.22, 0.22, fill=ACC_RED)
        add_textbox(s3, M, row_y, 0.22, 0.22, num_txt, size=9, bold=True,
                    color=WHITE, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE, pad=0)
        name_txt = normalize_place_name(poi.get("name", poi.get("label", "")))
        dist_txt = dist_fmt(poi.get("distance_m"))
        add_textbox(s3, M + 0.28, row_y, L_W3 * 0.60, 0.26, name_txt,
                    size=9.2, color=TEXT_DARK, v_anchor=MSO_ANCHOR.MIDDLE, pad=0)
        add_textbox(s3, M + L_W3 * 0.60, row_y, L_W3 * 0.40 - 0.06, 0.26, dist_txt,
                    size=9.2, color=TEXT_DARK, align=PP_ALIGN.RIGHT,
                    v_anchor=MSO_ANCHOR.MIDDLE, pad=0)

    # Makrolage-Karte rechts
    size_m3, w3, h3 = mapbox_size_for_slot(R_W3 - 0.10, H - CY3 - 0.12)
    # Für Makrolage: Standort + Bahnhof (idx 1) + Flughafen (idx 2)
    macro_map_pois = []
    for i, poi in enumerate(macro_pois[:2]):
        macro_map_pois.append({**poi, "idx": str(i+1)})
    macro_map = try_build_map_with_fallback(lat, lng, int(st.session_state.macro_zoom),
                                             macro_map_pois, show_distances=True,
                                             size=size_m3, scale=2)
    macro_fit = fit_image_cover(macro_map, w3 * 2, h3 * 2)
    add_picture_buf(s3, macro_fit, R_X3 + 0.05, CY3, R_W3 - 0.10, H - CY3 - 0.12,
                    placeholder_text="Karte nicht verfügbar.", placeholder_color=TEXT_MUTED)

    # ──────────────────────────────────────────────────────────────
    # FOLIE 4 – MIKROLAGE
    # Links: Luftbild mit Standortmarkierung
    # Rechts: Mikrolage-Text
    # ──────────────────────────────────────────────────────────────
    s4 = _add_background_slide(prs, background_png)
    _add_slide_header(s4, "Mikrolage", logo_png)

    CY4  = 1.22
    L_W4 = 6.30
    GAP4 = 0.25
    R_X4 = M + L_W4 + GAP4
    R_W4 = W - M - L_W4 - GAP4 - M
    IMG_H4 = H - CY4 - 0.14

    # Mikrolage-Luftbild links (ohne POI-Badges, nur Standortmarker)
    size_m4, w4, h4 = mapbox_size_for_slot(L_W4, IMG_H4)
    # 3D-Snapshot falls vorhanden
    micro_snap = None
    snap_payload = st.session_state.get("micro_3d_snapshot_png_b64") or ""
    if isinstance(snap_payload, dict):
        snap_payload = (snap_payload.get("dataUrl") or snap_payload.get("data_url")
                        or snap_payload.get("value") or "")
    if isinstance(snap_payload, str) and snap_payload:
        if "base64," in snap_payload:
            snap_payload = snap_payload.split("base64,", 1)[1]
        try:
            micro_snap = BytesIO(base64.b64decode(snap_payload))
        except Exception:
            micro_snap = None

    if micro_snap:
        micro_map4 = fit_image_cover(micro_snap, w4 * 2, h4 * 2)
    elif st.session_state.get("micro_3d_enabled"):
        micro_snap = render_3d_snapshot(lat, lng,
                                         float(st.session_state.micro_3d_zoom),
                                         float(st.session_state.micro_3d_bearing),
                                         float(st.session_state.micro_3d_pitch),
                                         w4 * 2, h4 * 2)
        micro_map4 = fit_image_cover(micro_snap, w4 * 2, h4 * 2) if micro_snap else None
    else:
        raw4 = try_build_map_with_fallback(lat, lng, int(st.session_state.micro_zoom),
                                            [], show_distances=False, size=size_m4, scale=2)
        micro_map4 = fit_image_cover(raw4, w4 * 2, h4 * 2)

    # Kasten für Karte
    rect(s4, M, CY4, L_W4, IMG_H4, fill=SOFT_FILL)
    add_picture_buf(s4, micro_map4, M + 0.04, CY4 + 0.04, L_W4 - 0.08, IMG_H4 - 0.08)

    # Mikrolage-Text rechts
    micro_text = build_mikrolage_text()
    add_text_autofit(s4, R_X4, CY4, R_W4, IMG_H4,
                     micro_text, start_size=9.8, min_size=7.4,
                     color=TEXT_DARK, align=PP_ALIGN.JUSTIFY)

    # ──────────────────────────────────────────────────────────────
    # FOLIE 5 – MIKROLAGE STANDORTENTFERNUNGEN
    # Links: Entfernungsliste (Bus / Bahnhof / Nahversorgung / 3 Unis / 2 Highlights)
    # Rechts: Mikrolage-Karte mit allen Markierungen
    # ──────────────────────────────────────────────────────────────
    s5 = _add_background_slide(prs, background_png)
    _add_slide_header(s5, "Mikrolage – Standortentfernungen", logo_png)

    CY5  = 1.22
    L_W5 = 5.80
    GAP5 = 0.25
    R_X5 = M + L_W5 + GAP5
    R_W5 = W - M - L_W5 - GAP5 - M

    # Projektstandort-Marker oben links
    rect(s5, M, CY5, 0.22, 0.22, fill=ACC_RED)
    add_textbox(s5, M, CY5, 0.22, 0.22, "★", size=10, bold=True,
                color=WHITE, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE, pad=0)
    add_textbox(s5, M + 0.28, CY5 - 0.02, L_W5 - 0.40, 0.28,
                "Projektstandort", size=10, bold=True, color=TEXT_DARK,
                v_anchor=MSO_ANCHOR.MIDDLE, pad=0)

    # Gruppierte Distanzliste
    groups_order = ["ÖPNV", "Nahversorgung", "Universität", "Highlights"]
    group_labels_display = {
        "ÖPNV": "ÖPNV",
        "Nahversorgung": "Nahversorgung",
        "Universität": "Universitäten und Hochschulen",
        "Highlights": "Highlights",
    }
    poi_by_group: Dict[str, List[Dict]] = {}
    for poi in micro_pois:
        g = poi.get("group", "Sonstige")
        if g not in poi_by_group:
            poi_by_group[g] = []
        poi_by_group[g].append(poi)

    cur_y5  = CY5 + 0.34
    row_h5  = 0.33
    head_h5 = 0.30
    badge_counter = {"a": 0, "b": 0, "c": 0, "d": 0, "e": 0, "f": 0, "g": 0}

    idx_letter = ord("a")  # laufender Buchstabe für Karte
    map_pois5  = []

    for grp in groups_order:
        items = poi_by_group.get(grp, [])
        if not items:
            continue
        # Gruppenüberschrift
        add_textbox(s5, M, cur_y5, L_W5, head_h5,
                    group_labels_display.get(grp, grp),
                    size=9.5, bold=True, color=TEXT_DARK, pad=0, pad_top=2)
        cur_y5 += head_h5

        for poi in items:
            letter = chr(idx_letter)
            idx_letter += 1
            # Badge
            rect(s5, M, cur_y5 + 0.03, 0.22, 0.22, fill=ACC_RED)
            add_textbox(s5, M, cur_y5 + 0.03, 0.22, 0.22, letter,
                        size=8.5, bold=True, color=WHITE,
                        align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE, pad=0)
            # Name
            name = normalize_place_name(poi.get("name", poi.get("label", "")))
            add_textbox(s5, M + 0.28, cur_y5 + 0.02, L_W5 * 0.65, row_h5,
                        name, size=9.2, color=TEXT_DARK,
                        v_anchor=MSO_ANCHOR.MIDDLE, pad=0)
            # Distanz
            dist = dist_fmt(poi.get("distance_m"))
            add_textbox(s5, M + L_W5 * 0.65 + 0.10, cur_y5 + 0.02,
                        L_W5 * 0.35 - 0.14, row_h5,
                        dist, size=9.2, color=TEXT_DARK,
                        align=PP_ALIGN.RIGHT, v_anchor=MSO_ANCHOR.MIDDLE, pad=0)
            cur_y5 += row_h5
            map_pois5.append({**poi, "idx": letter})
            if cur_y5 > H - 0.30:
                break

    # Mikrokarte rechts mit allen Markierungen
    size_m5, w5, h5 = mapbox_size_for_slot(R_W5 - 0.08, H - CY5 - 0.12)
    micro_map5 = try_build_map_with_fallback(lat, lng, int(st.session_state.micro_zoom),
                                              map_pois5, show_distances=True,
                                              size=size_m5, scale=2)
    micro_fit5 = fit_image_cover(micro_map5, w5 * 2, h5 * 2)
    add_picture_buf(s5, micro_fit5, R_X5 + 0.04, CY5, R_W5 - 0.08, H - CY5 - 0.12,
                    placeholder_text="Karte nicht verfügbar.", placeholder_color=TEXT_MUTED)

    # ──────────────────────────────────────────────────────────────
    # FOLIE 6 – LUFTPERSPEKTIVEN (separat skalierbares Luftbild + Flurkarte)
    # Links: Luftbild mit eigenem Zoom (folie6_zoom)
    # Rechts: Flurkarte
    # ──────────────────────────────────────────────────────────────
    s6 = _add_background_slide(prs, background_png)
    _add_slide_header(s6, "Luftperspektiven", logo_png)

    CY6  = 1.22
    IMG_H6 = H - CY6 - 0.14
    L_W6 = (W - 3 * M) / 2.0
    R_X6 = M + L_W6 + M

    # Linkes Luftbild (sep. Zoom)
    size_m6, w6, h6 = mapbox_size_for_slot(L_W6, IMG_H6)
    aerial6 = try_build_map_with_fallback(lat, lng, int(st.session_state.folie6_zoom),
                                           [], show_distances=False,
                                           size=size_m6, scale=2)
    aerial_fit6 = fit_image_cover(aerial6, w6 * 2, h6 * 2)
    rect(s6, M, CY6, L_W6, IMG_H6, fill=SOFT_FILL)
    add_picture_buf(s6, aerial_fit6, M + 0.04, CY6 + 0.04, L_W6 - 0.08, IMG_H6 - 0.08)

    # Rechts: Flurkarte
    rect(s6, R_X6, CY6, L_W6, IMG_H6, fill=SOFT_FILL)
    if flurkarte_buf:
        flurkarte_buf.seek(0)
        flur6 = fit_image_contain(flurkarte_buf, int(L_W6 * 96 * 2), int(IMG_H6 * 96 * 2))
        add_picture_buf(s6, flur6, R_X6 + 0.04, CY6 + 0.04, L_W6 - 0.08, IMG_H6 - 0.08)
    else:
        add_textbox(s6, R_X6 + 0.12, CY6 + IMG_H6/2 - 0.2, L_W6 - 0.24, 0.4,
                    "Flurkarte hochladen (Schritt 3)", size=9, color=TEXT_MUTED,
                    align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)

    # ──────────────────────────────────────────────────────────────
    # OPTIONALE FOLIEN: Bautenstand / Objektbilder
    # ──────────────────────────────────────────────────────────────
    def gallery_slides(title_txt: str, uploads: List):
        if not uploads:
            return
        imgs = [u for u in uploads if u]
        while imgs:
            sg = _add_background_slide(prs, background_png)
            _add_slide_header(sg, title_txt, logo_png)
            CYG = 1.22
            batch = imgs[:8]; imgs = imgs[8:]
            n = len(batch)
            x0g = M; y0g = CYG
            aw = W - 2 * M; ah = H - CYG - 0.12
            gapg = 0.14

            if n <= 2:   cols, rowsN = n, 1
            elif n <= 4: cols, rowsN = 2, 2
            elif n <= 6: cols, rowsN = 3, 2
            else:        cols, rowsN = 4, 2

            cw = (aw - gapg * (cols - 1)) / cols
            ch = (ah - gapg * (rowsN - 1)) / rowsN
            for i, img_file in enumerate(batch):
                r_i = i // cols; c_i = i % cols
                # Letzte Zeile zentrieren
                if r_i == rowsN - 1:
                    last_n = n - cols * (rowsN - 1)
                    shift = (((cols - last_n) * (cw + gapg)) / 2.0) if last_n < cols else 0.0
                else:
                    shift = 0.0
                xi = x0g + c_i * (cw + gapg) + shift
                yi = y0g + r_i * (ch + gapg)
                rect(sg, xi, yi, cw, ch, fill=SOFT_FILL)
                img_buf_g = fit_image_cover(img_file, int(cw * 96 * 2), int(ch * 96 * 2))
                add_picture_buf(sg, img_buf_g, xi + 0.04, yi + 0.04, cw - 0.08, ch - 0.08)

    if bauten_imgs:
        bau_title = (st.session_state.get("bautenstand_text") or "").strip()
        if not bau_title:
            bau_title = st.session_state.get("gallery_title_choice", "Bilder aktueller Bautenstand")
        gallery_slides(bau_title, bauten_imgs)

    # Visualisierungen
    if visu_uploads:
        gallery_slides("Visualisierungen", visu_uploads)

    # Grundrisse
    for fp in (floorplans or []):
        sg = _add_background_slide(prs, background_png)
        _add_slide_header(sg, "Grundriss", logo_png)
        CYF = 1.22
        rect(sg, M, CYF, W - 2 * M, H - CYF - 0.12, fill=SOFT_FILL)
        pic_fp = fit_image_contain(fp, int((W - 2*M) * 96 * 2), int((H - CYF - 0.12) * 96 * 2))
        add_picture_buf(sg, pic_fp, M + 0.06, CYF + 0.06, W - 2*M - 0.12, H - CYF - 0.24)

    # ──────────────────────────────────────────────────────────────
    # FOLIE 7 – UNTERNEHMENSSTRUKTUR
    # Immer vorhanden. Bild aus Assets/Unternehmensstruktur.png
    # ──────────────────────────────────────────────────────────────
    s7 = _add_background_slide(prs, background_png)
    _add_slide_header(s7, "Unternehmensstruktur", logo_png)

    CY7  = 1.22
    UNT_H = H - CY7 - 0.14
    unt_buf = load_unternehmensstruktur()

    if unt_buf:
        # Bild zentriert, volle Breite
        unt_buf.seek(0)
        unt_fit = fit_image_contain(unt_buf, int((W - 2*M) * 96 * 2), int(UNT_H * 96 * 2))
        if unt_fit:
            unt_fit.seek(0)
            try:
                from PIL import Image as _PIL
                _img = _PIL.open(unt_fit)
                aspect = _img.width / _img.height
                unt_fit.seek(0)
                if aspect >= (W - 2*M) / UNT_H:
                    disp_w = W - 2*M
                    disp_h = disp_w / aspect
                else:
                    disp_h = UNT_H
                    disp_w = disp_h * aspect
                disp_x = M + ((W - 2*M) - disp_w) / 2
                disp_y = CY7 + (UNT_H - disp_h) / 2
                s7.shapes.add_picture(unt_fit, Inches(disp_x), Inches(disp_y),
                                       width=Inches(disp_w), height=Inches(disp_h))
            except Exception:
                add_picture_buf(s7, unt_fit, M, CY7, W - 2*M, UNT_H)
    else:
        # Fallback-Text wenn kein Bild
        add_textbox(s7, M, CY7 + UNT_H/2 - 0.3, W - 2*M, 0.6,
                    "Unternehmensstruktur-Bild nicht gefunden.\n"
                    "Bitte assets/Unternehmensstruktur.png hinterlegen.",
                    size=12, color=TEXT_MUTED, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)

    # Firmenname unten
    add_textbox(s7, M, H - 0.32, W - 2*M, 0.28,
                f"{company_name}  |  {company_street}, {company_zip_city}  |  {company_phone}  |  {company_web}",
                size=8.2, color=TEXT_MUTED, align=PP_ALIGN.CENTER, pad=0)

    # ──────────────────────────────────────────────────────────────
    # PPTX SPEICHERN
    # ──────────────────────────────────────────────────────────────
    out = BytesIO()
    prs.save(out)
    out.seek(0)
    fname = f"Expose_{sanitize_filename(st.session_state.street_full)}_{stand_val.replace('.','')}.pptx"
    return out, fname

# ============================================================
# STEP 4 – EXPORT
# ============================================================
if st.session_state.step == 4:
    card_start("Export", "Erstellt die PowerPoint und bietet sie direkt als Download an.")
    cL, cR = st.columns([1.2, 1.0], gap="large")
    with cL:
        if st.button("PowerPoint erstellen", use_container_width=True):
            prog = st.progress(0, text="Export wird vorbereitet …")
            try:
                prog.progress(10, text="Adresse & Karten werden geladen …")
                time.sleep(0.05)
                prog.progress(25, text="Texte werden per KI generiert …")
                time.sleep(0.05)
                prog.progress(50, text="Folien werden aufgebaut …")
                time.sleep(0.05)
                prog.progress(75, text="Bilder und Karten werden eingebettet …")
                pptx_bytes, fname = build_pptx()
                prog.progress(100, text="Fertig ✓")
                st.success("PowerPoint erfolgreich erstellt.")
                st.download_button(
                    "Exposé (PPTX) herunterladen",
                    pptx_bytes,
                    file_name=fname,
                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                    use_container_width=True,
                )
            except Exception as e:
                prog.empty()
                st.error(f"Erstellung fehlgeschlagen: {e}")
    with cR:
        st.markdown(
            "<div class='small-muted'>Hinweis: KI-Texte und Karten werden live generiert. "
            "Wenn Karten nicht verfügbar sind, wird automatisch ein Platzhalterbild verwendet.</div>",
            unsafe_allow_html=True,
        )
    card_end()

st.markdown("</div>", unsafe_allow_html=True)
