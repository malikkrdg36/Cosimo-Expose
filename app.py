# ============================================================
# COSIMO LOGIN GATE — SINGLE USER / PRODUCTIVE
# ============================================================
import os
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

    assets_dir = os.path.join(os.path.dirname(__file__), "assets") if "__file__" in globals() else "assets"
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

        .stApp{ background: #5d5d5d; }

        .login-card{
            max-width:460px;
            margin:92px auto;
            padding:36px 34px 32px 34px;
            border-radius:22px;
            background: #F8F8FA;
            box-shadow: 0 26px 90px rgba(0,0,0,.25);
            border: 1px solid rgba(255,255,255,.25);
            text-align:center;
        }

        .login-brand{
            display:flex;
            align-items:center;
            justify-content:center;
            gap:10px;
            margin-bottom:4px;
        }
        .login-logo{
            width:44px;
            height:44px;
            border-radius:14px;
            background:#E00518;
            box-shadow:0 12px 34px rgba(224,5,24,.30);
            display:flex;
            align-items:center;
            justify-content:center;
            color:#fff;
            font-weight:900;
            font-size:17px;
            letter-spacing:-0.02em;
        }
        .login-title{
            color:#111;
            font-size:24px;
            font-weight:900;
            letter-spacing:-0.02em;
            margin:0;
        }
        .login-sub{
            color:rgba(0,0,0,.62);
            font-size:13px;
            margin:8px 0 18px 0;
        }

        .login-micro{
            color:rgba(0,0,0,.55);
            font-size:12px;
            margin:0 0 18px 0;
        }

        .stTextInput label {color:#111 !important; font-weight:800 !important;}
        .stTextInput input{
            border-radius:12px !important;
            background:#FFFFFF !important;
            border: 1px solid rgba(0,0,0,.14) !important;
            font-weight:700;
            color:#111 !important;
            padding:0.58rem 0.75rem !important;
        }
        .stTextInput input:focus{
            outline:none !important;
            border:1px solid rgba(224,5,24,.60) !important;
            box-shadow:0 0 0 4px rgba(224,5,24,.14) !important;
        }

        .stButton button{
            border-radius:12px !important;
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

    if login_logo_path:
        st.image(login_logo_path, width=84)

    st.markdown(
        """
        <div class="login-brand">
            <div class="login-logo">CO</div>
            <div class="login-title">COSIMO</div>
        </div>
        <div class="login-sub">Exposé Studio · Geschützter Zugang</div>
        <div class="login-micro">Bitte melden Sie sich mit Ihren Zugangsdaten an.</div>
        """,
        unsafe_allow_html=True,
    )

    user = st.text_input("ID")
    pwd = st.text_input("Passwort", type="password")

    if st.button("Anmelden", use_container_width=True):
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
# app.py — Cosimo Exposé Studio (DEUTSCH) + PPTX Generator (GOOGLE-ONLY)
# ============================================================
import re
import math
import base64
import requests
from io import BytesIO
from typing import List, Dict, Tuple, Optional
from datetime import datetime
from zoneinfo import ZoneInfo

from PIL import Image as PILImage
from PIL import ImageDraw, ImageFont, ImageOps, ImageFilter, ImageEnhance

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn

from openai import OpenAI

# ============================================================
# ✅ LOCALHOST UI — CLEAN (nur Deutsch)
# ============================================================
UI_BG = "#F6F7F9"
UI_CARD = "#FFFFFF"
UI_CARD_2 = "#FBFBFD"
UI_LINE = "rgba(0,0,0,0.06)"
UI_TEXT = "#121212"
UI_MUTED = "rgba(0,0,0,0.55)"
UI_ACC = "#E00518"
UI_HEAD = "#EEF0F4"  # Titelbereich 1 Nummer dunkler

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

      /* Weniger Außenabstand => mehr Platz */
      .block-container {{
        padding-top: 0.55rem !important;
        padding-bottom: 1rem !important;
        padding-left: 0.75rem !important;
        padding-right: 0.75rem !important;
        max-width: 1240px !important;
      }}

      .cos-shell {{
        border: 1px solid {UI_LINE};
        border-radius: 20px;
        background: {UI_CARD};
        box-shadow: 0 18px 60px rgba(0,0,0,0.08);
        padding: 14px 14px 6px 14px;
      }}
      .cos-header {{
        display:flex; align-items:center; justify-content:space-between; gap:16px;
        padding: 14px 16px;
        border-radius: 16px;
        background: {UI_HEAD};
        border: 1px solid {UI_LINE};
      }}
      .cos-title {{
        font-size: 22px; font-weight: 900; letter-spacing: -0.02em; margin:0; color:{UI_TEXT};
      }}
      .cos-sub {{
        margin-top: 4px; color: rgba(0,0,0,0.62); font-size: 12.5px;
      }}
      .cos-stepper {{
        display:flex; gap:10px; align-items:center; flex-wrap:wrap; margin-top: 10px;
      }}
      .step-chip {{
        padding: 6px 10px; border-radius: 999px; font-size: 11.5px; font-weight: 800;
        border: 1px solid {UI_LINE}; background: {UI_CARD_2}; color: {UI_MUTED};
      }}
      .step-chip.active {{
        background: rgba(224,5,24,0.12); color: {UI_ACC}; border-color: rgba(224,5,24,0.25);
      }}

      .cos-card {{
        border: 1px solid {UI_LINE};
        border-radius: 16px;
        background: {UI_CARD};
        padding: 16px;
        box-shadow: 0 8px 24px rgba(0,0,0,0.04);
        margin-bottom: 14px;
      }}
      .cos-card-title {{
        font-weight: 900; font-size: 14px; margin: 0 0 6px 0; color: {UI_TEXT};
      }}
      .cos-card-desc {{
        color:{UI_MUTED}; font-size: 12px; margin-bottom: 12px;
      }}

      .h2 {{
        font-weight: 900; font-size: 16px; margin: 0 0 10px 0; color: {UI_TEXT};
      }}
      .small-muted {{
        color:{UI_MUTED}; font-size: 12px;
      }}
      hr {{
        display:none;
      }}
      .cos-divider {{
        height:1px;
        background:{UI_LINE};
        margin:12px 0;
        border-radius:999px;
      }}

      .stButton > button,
      .stDownloadButton > button {{
        border-radius: 12px !important;
        border: 1px solid rgba(224,5,24,0.55) !important;
        background: {UI_ACC} !important;
        color: white !important;
        font-weight: 800 !important;
        padding: 0.70rem 0.95rem !important;
        box-shadow: 0 12px 30px rgba(224,5,24,0.16);
      }}
      .stButton > button:hover,
      .stDownloadButton > button:hover {{
        filter: brightness(1.03);
        transform: translateY(-1px);
      }}

      .stTextInput input, .stNumberInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {{
        border-radius: 12px !important;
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
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid rgba(0,0,0,0.08);
      }}

      .stCaption {{ color: {UI_MUTED} !important; }}
    </style>
    """,
    unsafe_allow_html=True,
)

NBSP = "\u00A0"

# ============================================================
# ENV / API  (Streamlit Secrets FIRST)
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

OPENAI_KEY = get_secret("OPENAI_API_KEY")
if not OPENAI_KEY:
    st.error("OPENAI_API_KEY ist nicht gesetzt. (Settings → Secrets oder ENV)")
    st.stop()

GMAPS_KEY = get_secret("GOOGLE_MAPS_API_KEY")
if not GMAPS_KEY:
    st.error("GOOGLE_MAPS_API_KEY ist nicht gesetzt. (Settings → Secrets oder ENV)")
    st.stop()

MAPBOX_KEY = get_secret("MAPBOX_ACCESS_TOKEN")

client = OpenAI(api_key=OPENAI_KEY)

# ============================================================
# ✅ PPTX COLORS
# ============================================================
ACC_RED = RGBColor(224, 5, 24)                 # #E00518 (Linie)
TABLE_GREY = RGBColor(158, 157, 158)           # #9e9d9e (Tabellenkopf)

BG_LIGHT = RGBColor(245, 245, 245)
HEADER_BG_DARK = RGBColor(235, 235, 235)
SOFT_LIGHT = RGBColor(236, 236, 236)
TILE_LIGHT = RGBColor(255, 255, 255)
LINE_LIGHT = RGBColor(200, 200, 200)
TEXT_DARK = RGBColor(20, 20, 20)
TEXT_MUTED = RGBColor(90, 90, 90)

PALETTE = {
    "BG": BG_LIGHT,
    "HEADER_BG": HEADER_BG_DARK,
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
BACKGROUND_IMAGE_PATH = os.path.join(ASSETS_DIR, "background.png")

# ============================================================
# Helpers: formatting
# ============================================================
def num_de(v: float, decimals=0, suffix="") -> str:
    fmt = f"{v:,.{decimals}f}"
    fmt = fmt.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{fmt}{suffix}"

def euro(v: float, decimals=0) -> str:
    suf = f"{NBSP}€"
    return num_de(v, decimals, suf)

def area(v: float, decimals=0) -> str:
    suf = f"{NBSP}m²"
    return num_de(v, decimals, suf)

def dist_fmt(meters: Optional[float]) -> str:
    if meters is None:
        return "—"
    if meters < 1000:
        return f"{int(round(meters))}{NBSP}m"
    km = meters / 1000.0
    return f"{km:.1f}".replace(".", ",") + f"{NBSP}km"

def _sorted_pois_by_distance(pois: Optional[List[Dict]]) -> List[Dict]:
    return sorted((pois or []), key=lambda x: (x.get("distance_m") is None, x.get("distance_m") if x.get("distance_m") is not None else 10**12))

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

def _open_image(uploaded_or_buf) -> Optional[PILImage.Image]:
    if not uploaded_or_buf:
        return None
    try:
        if hasattr(uploaded_or_buf, "seek"):
            uploaded_or_buf.seek(0)
        img = PILImage.open(uploaded_or_buf)
        return img
    except Exception:
        return None

def _optional_denoise(img: PILImage.Image) -> PILImage.Image:
    try:
        import cv2
        import numpy as np

        arr = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        denoised = cv2.fastNlMeansDenoisingColored(arr, None, 3, 3, 7, 21)
        return PILImage.fromarray(cv2.cvtColor(denoised, cv2.COLOR_BGR2RGB))
    except Exception:
        try:
            return img.filter(ImageFilter.MedianFilter(size=3))
        except Exception:
            return img

def _optional_realesrgan(img: PILImage.Image, scale: float) -> PILImage.Image:
    try:
        if scale <= 1.05:
            return img
        from realesrgan import RealESRGAN
        import torch

        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        model = RealESRGAN(device, scale=2)
        model.load_weights("RealESRGAN_x2.pth", download=True)
        return model.predict(img)
    except Exception:
        return img

def preprocess_image(
    uploaded_or_buf,
    target_w_px: Optional[int] = None,
    target_h_px: Optional[int] = None,
    max_px: int = 3000,
    enhance: bool = True,
) -> Optional[bytes]:
    img = _open_image(uploaded_or_buf)
    if img is None:
        return None
    try:
        img = ImageOps.exif_transpose(img)
        img = img.convert("RGB")

        if enhance:
            img = _optional_denoise(img)
            img = img.filter(ImageFilter.UnsharpMask(radius=1.2, percent=130, threshold=3))
            img = ImageEnhance.Contrast(img).enhance(1.05)
            img = ImageEnhance.Color(img).enhance(1.05)

        w, h = img.size
        if target_w_px and target_h_px:
            scale = max(target_w_px / max(1, w), target_h_px / max(1, h))
            if scale > 1.0:
                img = _optional_realesrgan(img, scale)
                w, h = img.size
                scale = max(target_w_px / max(1, w), target_h_px / max(1, h))
                if scale > 1.0:
                    img = img.resize((int(round(w * scale)), int(round(h * scale))), resample=PILImage.LANCZOS)

        w, h = img.size
        if max(w, h) > max_px:
            scale = max_px / max(w, h)
            img = img.resize((int(round(w * scale)), int(round(h * scale))), resample=PILImage.LANCZOS)

        buf = BytesIO()
        img.save(buf, format="JPEG", quality=92, optimize=True)
        return buf.getvalue()
    except Exception:
        return None

def bytes_to_buffer(data: Optional[bytes]) -> Optional[BytesIO]:
    if not data:
        return None
    buf = BytesIO(data)
    buf.seek(0)
    return buf

def image_bytes_to_base64(data: bytes) -> str:
    return base64.b64encode(data).decode("utf-8")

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
# AI TEXT (Deutsch)
# ============================================================
def ai_text(prompt: str) -> str:
    sys = (
        "Du bist ein sachlicher Immobilienanalyst für Banken/Investoren. "
        "Keine Markdown-Formatierung, keine Sternchen, keine Bulletpoints. "
        "Klar, kompakt, ohne Wiederholungen. Keine erfundenen Zahlen/Fakten."
    )
    r = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.25,
        messages=[{"role": "system", "content": sys}, {"role": "user", "content": prompt}],
    )
    return (r.choices[0].message.content or "").strip()

def sanitize_ai(text: str, max_chars: int = 1600) -> str:
    t0 = text or ""
    t0 = re.sub(r"\s+\n", "\n", t0)
    t0 = re.sub(r"\n{3,}", "\n\n", t0)
    t0 = t0.strip()
    if len(t0) > max_chars:
        t0 = t0[:max_chars].rsplit(" ", 1)[0].rstrip() + "…"
    return t0

# ============================================================
# GEO + MAPS
# ============================================================
def full_address_for_maps(street: str, city: str) -> str:
    street = (street or "").strip()
    city = (city or "").strip()
    if street and city:
        return f"{street}, {city}"
    return street or city or ""

def geocode(addr: str) -> Tuple[float, float, str]:
    url = "https://maps.googleapis.com/maps/api/geocode/json"
    params = {"address": addr, "key": GMAPS_KEY, "language": "de"}
    r = requests.get(url, params=params, timeout=15)
    data = r.json()
    if data.get("status") != "OK" or not data.get("results"):
        raise RuntimeError(f"Geocoding Fehler: {data.get('status')}")
    loc = data["results"][0]["geometry"]["location"]
    return float(loc["lat"]), float(loc["lng"]), data["results"][0]["formatted_address"]

def places_nearby(lat: float, lng: float, ptype: str, radius_m=3500, limit=6) -> List[Dict]:
    url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
    params = {
        "location": f"{lat},{lng}",
        "radius": str(int(radius_m)),
        "type": ptype,
        "key": GMAPS_KEY,
        "language": "de",
    }
    r = requests.get(url, params=params, timeout=20)
    data = r.json()
    if data.get("status") not in ("OK", "ZERO_RESULTS"):
        return []
    results = data.get("results", [])[:limit]
    out = []
    for p in results:
        loc = p.get("geometry", {}).get("location", {})
        out.append(
            {
                "name": p.get("name"),
                "lat": loc.get("lat"),
                "lng": loc.get("lng"),
                "types": p.get("types", []),
            }
        )
    return out

def distance_matrix(origin_lat: float, origin_lng: float, dests: List[Tuple[float, float]], mode="driving") -> List[Dict]:
    if not dests:
        return []
    url = "https://maps.googleapis.com/maps/api/distancematrix/json"
    origins = f"{origin_lat},{origin_lng}"
    destinations = "|".join([f"{lat},{lng}" for lat, lng in dests])
    params = {
        "origins": origins,
        "destinations": destinations,
        "key": GMAPS_KEY,
        "mode": mode,
        "language": "de",
    }
    r = requests.get(url, params=params, timeout=20)
    data = r.json()
    rows = data.get("rows", [])
    if not rows:
        return [{"distance_m": None} for _ in dests]
    elements = rows[0].get("elements", [])
    out = []
    for i in range(len(dests)):
        d = elements[i] if i < len(elements) else {}
        dist = d.get("distance", {}).get("value")
        out.append({"distance_m": float(dist) if dist is not None else None})
    return out

def normalize_place_name(name: Optional[str]) -> str:
    if not name:
        return ""
    s = name.strip()
    s = re.sub(r"\s+", " ", s)
    return s

def label_from_types(types: List[str], fallback: str) -> str:
    t = set(types or [])
    if "train_station" in t:
        return "Bahnhof"
    if "subway_station" in t:
        return "U-Bahn"
    if "bus_station" in t or "transit_station" in t:
        return "ÖPNV"
    if "supermarket" in t or "grocery_or_supermarket" in t:
        return "Supermarkt"
    if "lodging" in t:
        return "Hotel"
    if "hospital" in t:
        return "Klinik"
    if "school" in t or "university" in t:
        return "Bildung"
    if "restaurant" in t or "cafe" in t:
        return "Gastronomie"
    if "shopping_mall" in t:
        return "Einkauf"
    return fallback or "POI"

def pick_pois_for_macro(lat: float, lng: float) -> List[Dict]:
    sch = places_nearby(lat, lng, "school", 6000, 4)
    hos = places_nearby(lat, lng, "hospital", 9000, 3)
    sho = places_nearby(lat, lng, "shopping_mall", 8000, 4)
    res = places_nearby(lat, lng, "restaurant", 5000, 3)
    u = places_nearby(lat, lng, "university", 8000, 2)
    cands = sch + hos + sho + res + u
    uniq = []
    seen = set()
    for c in cands:
        name = (c["name"] or "").strip().lower()
        if not name or name in seen:
            continue
        seen.add(name)
        uniq.append(c)

    dests = [(c["lat"], c["lng"]) for c in uniq if c.get("lat") and c.get("lng")]
    dists = distance_matrix(lat, lng, dests, mode="driving")
    enriched = []
    for i, c in enumerate(uniq):
        label = label_from_types(c.get("types", []), "POI")
        enriched.append(
            {
                "label": label,
                "name": normalize_place_name(c.get("name")),
                "lat": c.get("lat"),
                "lng": c.get("lng"),
                "distance_m": dists[i]["distance_m"] if i < len(dists) else None,
            }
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
            out.append(
                {
                    "name": normalize_place_name(p.get("name")),
                    "lat": p.get("lat"),
                    "lng": p.get("lng"),
                    "distance_m": d[i]["distance_m"] if i < len(d) else None,
                    "label": real_label,
                }
            )
        out.sort(key=lambda x: (x["distance_m"] is None, x["distance_m"] if x["distance_m"] is not None else 10**12))
        return out

    flat = []
    flat += dist_list(tr, "Bahnhof", "walking")
    flat += dist_list(su, "Supermarkt", "walking")
    flat += dist_list(ho, "Hotel", "driving")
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
        ("language", "de"),
        ("format", "png"),
        ("key", GMAPS_KEY),
    ]
    r = requests.get(url, params=params, timeout=25)
    if r.status_code == 403:
        raise RuntimeError("Google Maps: 403 (Billing/Restriktionen/Key)")
    if r.status_code == 400:
        raise RuntimeError("Google Maps: 400 (Parameter/Size/Zoom)")
    if r.status_code != 200 or not r.content:
        raise RuntimeError(f"Static Maps Fehler (HTTP {r.status_code}).")
    return BytesIO(r.content)

def mapbox_static_image(center_lat: float, center_lng: float, zoom: int) -> BytesIO:
    zoom = int(max(0, min(22, int(zoom))))
    url = f"https://api.mapbox.com/styles/v1/mapbox/satellite-streets-v12/static/{center_lng},{center_lat},{zoom}/1280x720"
    params = {"access_token": MAPBOX_KEY}
    r = requests.get(url, params=params, timeout=25)
    if r.status_code != 200 or not r.content:
        raise RuntimeError(f"Mapbox Static Maps Fehler (HTTP {r.status_code}).")
    return BytesIO(r.content)

def _make_map_placeholder_png(text: str, w: int = 1280, h: int = 720) -> BytesIO:
    img = PILImage.new("RGBA", (w, h), (236, 236, 236, 255))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("Arial.ttf", 42)
    except Exception:
        font = ImageFont.load_default()
    txt = (text or "").strip() or "Karte aktuell nicht verfügbar."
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

def _draw_centered_text(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    text: str,
    font: ImageFont.ImageFont,
    fill,
    shadow=False,
    stroke=0,
    stroke_fill=(0, 0, 0, 200),
):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = x - (tw / 2) - bbox[0]
    ty = y - (th / 2) - bbox[1]
    if shadow:
        draw.text((tx + 2, ty + 2), text, fill=(0, 0, 0, 120), font=font)
    if stroke and stroke > 0:
        for ox in (-stroke, 0, stroke):
            for oy in (-stroke, 0, stroke):
                if ox == 0 and oy == 0:
                    continue
                draw.text((tx + ox, ty + oy), text, fill=stroke_fill, font=font)
    draw.text((tx, ty), text, fill=fill, font=font)

def _draw_distance_badge(draw: ImageDraw.ImageDraw, x: float, y: float, text: str, color, font: ImageFont.ImageFont):
    badge_r = 19
    draw.ellipse((x - (badge_r + 8), y - (badge_r + 8), x + (badge_r + 8), y + (badge_r + 8)), fill=(255, 255, 255, 235))
    draw.ellipse((x - badge_r, y - badge_r, x + badge_r, y + badge_r), fill=color)
    _draw_centered_text(draw, x, y, text, fill=(255, 255, 255, 255), font=font, shadow=True, stroke=1)

def overlay_markers_on_static_map(
    base_img_bytes: BytesIO,
    center_lat: float,
    center_lng: float,
    zoom: int,
    pois: List[Dict],
    show_poi_badges: bool = True,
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
    def load_font(size: int):
        try:
            return ImageFont.truetype("Arial.ttf", size)
        except Exception:
            return ImageFont.load_default()

    RED = project_color

    # Standort (Zielscheibe) — immer
    px, py = world_to_img(center_lat, center_lng)
    r_outer = 30
    r_inner = 10
    draw.ellipse((px - (r_outer + 12), py - (r_outer + 12), px + (r_outer + 12), py + (r_outer + 12)), fill=(255, 255, 255, 215))
    draw.ellipse((px - r_outer, py - r_outer, px + r_outer, py + r_outer), outline=RED, width=9)
    draw.ellipse((px - r_inner, py - r_inner, px + r_inner, py + r_inner), fill=RED)

    if not show_poi_badges:
        out = BytesIO()
        img.save(out, format="PNG")
        out.seek(0)
        return out

    badge_r = 19
    font = load_font(max(30, int(badge_r * 1.90)))
    placed = []
    offsets = [(0, 0), (10, 0), (-10, 0), (0, 10), (0, -10), (8, 8), (-8, 8), (8, -8), (-8, -8)]
    min_dist = badge_r * 2.0
    sorted_pois = _sorted_pois_by_distance(pois)
    for i, p in enumerate(sorted_pois[:6], start=1):
        plat, plng = p.get("lat"), p.get("lng")
        if plat is None or plng is None:
            continue
        x, y = world_to_img(plat, plng)
        for ox, oy in offsets:
            cand_x, cand_y = x + ox, y + oy
            if all((cand_x - px) ** 2 + (cand_y - py) ** 2 >= min_dist ** 2 for px, py in placed):
                x, y = cand_x, cand_y
                break
        placed.append((x, y))
        _draw_distance_badge(draw, x, y, str(i), RED, font)

    out = BytesIO()
    img.save(out, format="PNG")
    out.seek(0)
    return out

def try_build_map_with_fallback(lat: float, lng: float, zoom: int, pois: List[Dict], show_distances: bool) -> BytesIO:
    if not MAPBOX_KEY:
        return _make_map_placeholder_png("Mapbox Token fehlt", w=1280, h=720)
    try:
        base = mapbox_static_image(center_lat=lat, center_lng=lng, zoom=zoom)
        return overlay_markers_on_static_map(
            base, lat, lng, zoom, pois,
            show_poi_badges=bool(show_distances),
            project_color=(224, 5, 24, 255),
        )
    except Exception as e:
        msg = str(e)
        msg = f"Karte aktuell nicht verfügbar. ({msg})"
        return _make_map_placeholder_png(msg, w=1280, h=720)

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
    return add_textbox_compact(slide, x, y, w, h, text, size=size, bold=bold, color=color, align=align)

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

def add_image_cover(slide, img_buf: Optional[BytesIO], x, y, w, h, placeholder_text=None, placeholder_color=RGBColor(110, 110, 110)):
    if not img_buf:
        if placeholder_text:
            add_textbox(slide, x, y, w, h, placeholder_text, size=12, color=placeholder_color, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
        return None
    try:
        img_buf.seek(0)
        with PILImage.open(img_buf) as im:
            img_w, img_h = im.size
        img_buf.seek(0)
        pic = slide.shapes.add_picture(img_buf, Inches(x), Inches(y), width=Inches(w), height=Inches(h))
        if img_w and img_h:
            img_ar = img_w / img_h
            box_ar = w / h
            if img_ar > box_ar:
                new_w = img_h * box_ar
                crop = max(0.0, (img_w - new_w) / img_w / 2)
                pic.crop_left = crop
                pic.crop_right = crop
            elif img_ar < box_ar:
                new_h = img_w / box_ar
                crop = max(0.0, (img_h - new_h) / img_h / 2)
                pic.crop_top = crop
                pic.crop_bottom = crop
        return pic
    except Exception:
        return add_picture(slide, img_buf, x, y, w, h, placeholder_text=placeholder_text, placeholder_color=placeholder_color)

def add_image_contain(slide, img_buf: Optional[BytesIO], x, y, w, h, placeholder_text=None, placeholder_color=RGBColor(110, 110, 110)):
    if not img_buf:
        if placeholder_text:
            add_textbox(slide, x, y, w, h, placeholder_text, size=12, color=placeholder_color, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
        return None
    try:
        img_buf.seek(0)
        with PILImage.open(img_buf) as im:
            img_w, img_h = im.size
        img_buf.seek(0)
        if not img_w or not img_h:
            return add_picture(slide, img_buf, x, y, w, h, placeholder_text=placeholder_text, placeholder_color=placeholder_color)
        scale = min(w / img_w, h / img_h)
        new_w = img_w * scale
        new_h = img_h * scale
        x_off = x + (w - new_w) / 2
        y_off = y + (h - new_h) / 2
        return slide.shapes.add_picture(img_buf, Inches(x_off), Inches(y_off), width=Inches(new_w), height=Inches(new_h))
    except Exception:
        return add_picture(slide, img_buf, x, y, w, h, placeholder_text=placeholder_text, placeholder_color=placeholder_color)

def add_logo(slide, logo_png: Optional[BytesIO], slide_w=13.333, x_override=None, y_override=None, w_override=None, h_override=None):
    if not logo_png:
        return
    logo_w = w_override if w_override else 1.60
    logo_h = h_override if h_override else 0.65
    x = x_override if x_override is not None else (slide_w - 0.55 - logo_w)
    y = y_override if y_override is not None else 0.18
    slide.shapes.add_picture(logo_png, Inches(x), Inches(y), width=Inches(logo_w), height=Inches(logo_h))

def _set_shape_fill_transparency(shape, alpha: float):
    try:
        a = int(max(0.0, min(1.0, float(alpha))) * 100000)
        spPr = shape._element.spPr
        try:
            rgb = shape.fill.fore_color.rgb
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
    add_textbox(slide, x + dx, y + dy, w, h, text, size=size, bold=bold, color=shadow, align=align, v_anchor=MSO_ANCHOR.MIDDLE)
    add_textbox(slide, x, y, w, h, text, size=size, bold=bold, color=main, align=align, v_anchor=MSO_ANCHOR.MIDDLE)

# ============================================================
# PPTX — TABLE
# ============================================================
def _set_cell_border(cell, color="C0C0C0", width="12700"):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    for edge in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        ln = tcPr.find(qn(edge))
        if ln is None:
            ln = OxmlElement(edge)
            tcPr.append(ln)
        solidFill = ln.find(qn("a:solidFill"))
        if solidFill is None:
            solidFill = OxmlElement("a:solidFill")
            ln.append(solidFill)
        srgbClr = solidFill.find(qn("a:srgbClr"))
        if srgbClr is None:
            srgbClr = OxmlElement("a:srgbClr")
            solidFill.append(srgbClr)
        srgbClr.set("val", color)
        ln.set("w", width)

def add_table(
    slide, x, y, w, h, rows: List[List[str]],
    header_fill=RGBColor(230, 230, 230),
    header_text=RGBColor(0, 0, 0),
    zebra_a=RGBColor(255, 255, 255),
    zebra_b=RGBColor(246, 246, 246),
    text_color=RGBColor(20, 20, 20),
    border_hex="D0D0D0",
):
    n_rows = len(rows)
    n_cols = max(len(r) for r in rows)
    tbl = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(h)).table

    # Spaltenbreiten (bankfähig, ohne Umbrüche)
    props = [0.20, 0.09, 0.09, 0.10, 0.09, 0.07, 0.11, 0.10, 0.08, 0.07]
    for i in range(n_cols):
        p = props[i] if i < len(props) else 1.0 / n_cols
        tbl.columns[i].width = Inches(w * p)

    tbl.rows[0].height = Pt(18)
    for r in range(1, n_rows):
        tbl.rows[r].height = Pt(16)

    for r in range(n_rows):
        for c in range(n_cols):
            cell = tbl.cell(r, c)
            is_header = r == 0
            is_total = (rows[r][0] == "Summe") if r < len(rows) else False
            align = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.RIGHT
            cell_text = str(rows[r][c]) if c < len(rows[r]) else ""
            set_table_cell_text(
                cell,
                cell_text,
                align=align,
                size=8.0 if is_header else 8.2,
                bold=True if (is_header or is_total) else False,
                color=header_text if is_header else text_color,
                wrap=True if is_header else False,
            )

            cell.fill.solid()
            cell.fill.fore_color.rgb = header_fill if r == 0 else (zebra_a if (r % 2 == 0) else zebra_b)
            _set_cell_border(cell, color=border_hex, width="12700")
    return tbl

def set_table_cell_text(cell, text: str, align=PP_ALIGN.LEFT, size=8.2, bold=False, color=RGBColor(20, 20, 20), wrap=True):
    tf = cell.text_frame
    tf.clear()
    tf.word_wrap = bool(wrap)
    tf.margin_left = Pt(4)
    tf.margin_right = Pt(4)
    tf.margin_top = Pt(2)
    tf.margin_bottom = Pt(2)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE

    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text or ""
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color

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

    items = _sorted_pois_by_distance(pois)[:6]
    if not items:
        rect(slide, inner_x, inner_y, inner_w, inner_h, fill=TILE, line=LINEC, lw=1)
        add_textbox_compact(slide, inner_x, inner_y, inner_w, inner_h,
                            "Keine Standorte gefunden",
                            size=10.0, color=GREY, align=PP_ALIGN.CENTER)
        return

    gapy = 0.06
    n = len(items)
    row_h = (inner_h - gapy * (n - 1)) / n
    if row_h < 0.58 and n > 1:
        gapy = 0.04
        row_h = (inner_h - gapy * (n - 1)) / n

    num_col_w = min(0.40, inner_w * 0.18)
    dist_col_w = min(1.10, inner_w * 0.36)
    name_col_w = inner_w - dist_col_w - num_col_w

    for i, p in enumerate(items):
        cy = inner_y + i * (row_h + gapy)
        rect(slide, inner_x, cy, inner_w, row_h, fill=TILE, line=LINEC, lw=1)
        rect(slide, inner_x, cy, 0.08, row_h, fill=ACC, line=ACC, lw=0)
        rect(slide, inner_x, cy, num_col_w, row_h, fill=ACC, line=ACC, lw=0)

        name = ellipsize((p.get("name") or "").strip() or "—", 44)
        label = ellipsize((p.get("label") or "").strip(), 32)
        d = dist_fmt(p.get("distance_m"))

        top_h = row_h * 0.60
        bot_h = row_h - top_h

        add_textbox_compact(slide, inner_x, cy, num_col_w, row_h,
                            str(i + 1), size=11.0, bold=True, color=TILE, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
        add_text_autofit_compact(slide, inner_x + num_col_w + 0.05, cy + 0.01, name_col_w - 0.10, top_h - 0.02,
                                 name, start_size=9.0, min_size=6.8, color=TEXT, bold=True, align=PP_ALIGN.LEFT)
        add_text_autofit_compact(slide, inner_x + num_col_w + 0.05 + name_col_w, cy + 0.01, dist_col_w - 0.12, top_h - 0.02,
                                 d, start_size=8.8, min_size=6.8, color=TEXT, bold=False, align=PP_ALIGN.RIGHT)
        add_text_autofit_compact(slide, inner_x + num_col_w + 0.05, cy + top_h, inner_w - num_col_w - 0.15, bot_h,
                                 label, start_size=7.9, min_size=6.5, color=GREY, bold=False, align=PP_ALIGN.LEFT)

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
if "step2_visited" not in st.session_state:
    st.session_state.step2_visited = False
if "step3_visited" not in st.session_state:
    st.session_state.step3_visited = False

def set_step(n: int):
    st.session_state.step = int(n)

def is_step1_complete() -> bool:
    return bool(st.session_state.street_full and st.session_state.city)

def is_step2_complete() -> bool:
    return bool(st.session_state.step2_visited)

def is_step3_complete() -> bool:
    return bool(st.session_state.step3_visited)

logo_path_ui = get_logo_path_ui()

st.markdown('<div class="cos-shell">', unsafe_allow_html=True)
hL, hR = st.columns([1.55, 0.45], gap="large")
with hL:
    st.markdown('<div class="cos-header">', unsafe_allow_html=True)
    st.markdown(
        """
        <div>
          <div class="cos-title">Cosimo Exposé Studio</div>
          <div class="cos-sub">Enterprise-Exposé · Strukturierter Wizard · Export als PPTX</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

with hR:
    if logo_path_ui:
        st.image(logo_path_ui, width=120)

if "expose_type" not in st.session_state:
    st.session_state.expose_type = "Intern"
if "street_full" not in st.session_state:
    st.session_state.street_full = "Babelsberger Straße 30/32"
if "city" not in st.session_state:
    st.session_state.city = "Potsdam"
if "district" not in st.session_state:
    st.session_state.district = "Stadtmitte"
if "projektart" not in st.session_state:
    st.session_state.projektart = "Neubau – Mixed Use"

step1_done = is_step1_complete()
step2_done = is_step2_complete()
step3_done = is_step3_complete()

nav = st.columns(4, gap="small")
with nav[0]:
    if st.button("1 · Adresse", use_container_width=True):
        set_step(1)
with nav[1]:
    if st.button("2 · Tabelle", use_container_width=True, disabled=not step1_done):
        set_step(2)
with nav[2]:
    if st.button("3 · Bilder", use_container_width=True, disabled=not step2_done):
        set_step(3)
with nav[3]:
    if st.button("4 · Export", use_container_width=True, disabled=not step3_done):
        set_step(4)

st.markdown("<div class='cos-divider'></div>", unsafe_allow_html=True)

if st.session_state.step > 1 and not step1_done:
    set_step(1)
elif st.session_state.step > 2 and not step2_done:
    set_step(2)
elif st.session_state.step > 3 and not step3_done:
    set_step(3)

# ============================================================
# Session init helper
# ============================================================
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

# ============================================================
# Step 1 — Adresse & Basis + Karten-Zoom + Marker-Schalter
# (Hausnummerfeld entfernt -> Straße inkl. Hausnummer)
# ============================================================
ss_init("expose_type", "Intern")
ss_init("street_full", "Babelsberger Straße 30/32")
ss_init("city", "Potsdam")
ss_init("district", "Stadtmitte")
ss_init("projektart", "Neubau – Mixed Use")
ss_init("macro_zoom", 10)
ss_init("micro_zoom", 15)
ss_init("macro_show_markers", True)
ss_init("micro_show_markers", True)

def draw_address_summary():
    st.markdown("<div class='cos-card'>", unsafe_allow_html=True)
    st.markdown("<div class='cos-card-title'>Adresse · Zusammenfassung</div>", unsafe_allow_html=True)
    st.markdown(f"<div><b>Straße:</b> {st.session_state.street_full}</div>", unsafe_allow_html=True)
    st.markdown(f"<div><b>Stadt:</b> {st.session_state.city}</div>", unsafe_allow_html=True)
    st.markdown(f"<div><b>Stadtteil:</b> {st.session_state.district}</div>", unsafe_allow_html=True)
    st.markdown(f"<div><b>Projektart:</b> {st.session_state.projektart}</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

if st.session_state.step == 1:
    card_start("1) Adresse & Basisdaten", "Bitte die Pflichtfelder ausfüllen.")
    c1, c2 = st.columns([1, 1], gap="large")
    with c1:
        st.session_state.street_full = st.text_input("Straße + Hausnummer", value=st.session_state.street_full)
        st.session_state.city = st.text_input("Stadt", value=st.session_state.city)
        st.session_state.district = st.text_input("Stadtteil", value=st.session_state.district)
    with c2:
        st.session_state.projektart = st.text_input("Projektart / Nutzung", value=st.session_state.projektart)
        st.session_state.macro_zoom = st.number_input("Makro Zoom", 1, 20, value=int(st.session_state.macro_zoom), step=1)
        st.session_state.micro_zoom = st.number_input("Mikro Zoom", 1, 20, value=int(st.session_state.micro_zoom), step=1)
        st.session_state.macro_show_markers = st.checkbox("Makro: POIs anzeigen", value=bool(st.session_state.macro_show_markers))
        st.session_state.micro_show_markers = st.checkbox("Mikro: POIs anzeigen", value=bool(st.session_state.micro_show_markers))

    if st.button("Adresse prüfen", use_container_width=True):
        try:
            addr = full_address_for_maps(st.session_state.street_full, st.session_state.city)
            lat, lng, formatted = geocode(addr)
            st.success(f"Adresse gefunden: {formatted}")
        except Exception as e:
            st.error(f"Adresse nicht gefunden: {e}")
    card_end()

    if is_step1_complete():
        draw_address_summary()

# ============================================================
# Step 2 — Tabelle (Eckdaten)
# ============================================================
def get_default_table_rows():
    header = ["Nutzung", "BGF o.i.", "BGF u.i.", "NF", "Anzahl", "Abrechnung", "Ansatz", "m² / Stk", "NM/Monat", "NME p.a."]
    rows = [
        ["Wohnen", 0, 0, 0, 0, "m²", 0, 0, 0, 0],
        ["Einzelhandel", 0, 0, 0, 0, "m²", 0, 0, 0, 0],
        ["Büro", 0, 0, 0, 0, "m²", 0, 0, 0, 0],
        ["Gastro", 0, 0, 0, 0, "m²", 0, 0, 0, 0],
        ["Sonstige", 0, 0, 0, 0, "m²", 0, 0, 0, 0],
    ]
    return [header] + rows

BILLING = {
    "m²": "€/m²/Monat",
    "Stk": "€/Stk/Monat",
    "Pauschal": "€/Monat",
}

def is_step2_complete() -> bool:
    return bool(st.session_state.get("step2_visited", False))

def build_table_rows_kurzeln():
    header = ["Nutzung", "BGF o.i.", "BGF u.i.", "NF", "Anzahl", "Abrechnung", "Ansatz", "m² / Stk", "NM/Monat", "NME p.a."]
    rows = [header]

    sum_bgf = 0.0
    sum_nf = 0.0
    sum_nm_month = 0.0
    sum_nme = 0.0

    for unit_id, row in st.session_state.unit_data.items():
        if not row.get("active", True):
            continue

        name = row.get("name", "").strip() or "—"
        bgf_oi = float(row.get("bgf_oi", 0) or 0)
        bgf_ui = float(row.get("bgf_ui", 0) or 0)
        nf = float(row.get("nf", 0) or 0)
        qty = float(row.get("qty", 0) or 0)
        bill = row.get("bill", "m²")
        rate = float(row.get("rate", 0) or 0)
        marker = row.get("marker", "")

        factor = nf if bill == "m²" else qty if bill == "Stk" else 1.0
        nm_month = factor * rate
        nme = nm_month * 12.0

        sum_bgf += (bgf_oi + bgf_ui)
        sum_nf += nf
        sum_nm_month += nm_month
        sum_nme += nme

        rows.append(
            [
                name + marker,
                num_de(bgf_oi, 0),
                num_de(bgf_ui, 0),
                num_de(nf, 0),
                num_de(qty, 0),
                BILLING.get(bill, bill),
                num_de(rate, 2),
                num_de(factor, 0),
                euro(nm_month, 0),
                euro(nme, 0),
            ]
        )

    rows.append(
        [
            "Summe",
            "",
            "",
            area(sum_nf, 0),
            "",
            "",
            "",
            "",
            euro(sum_nm_month, 0),
            euro(sum_nme, 0),
        ]
    )

    totals = {"sum_bgf": sum_bgf, "sum_nf": sum_nf, "sum_nm_month": sum_nm_month, "sum_nme": sum_nme}
    return rows, totals

if "unit_data" not in st.session_state:
    st.session_state.unit_data = {}

if st.session_state.step == 2:
    st.session_state.step2_visited = True
    card_start("2) Eckdaten / Tabelle", "Bitte die Nutzungen befüllen – Summe wird automatisch berechnet.")

    units = [
        ("Wohnen", "Wohnen"),
        ("Einzelhandel", "Einzelhandel"),
        ("Büro", "Büro"),
        ("Gastro", "Gastronomie"),
        ("Sonstige", "Sonstige Nutzung"),
    ]

    for unit_id, label in units:
        if unit_id not in st.session_state.unit_data:
            st.session_state.unit_data[unit_id] = {
                "active": True,
                "name": label,
                "bgf_oi": 0.0,
                "bgf_ui": 0.0,
                "nf": 0.0,
                "qty": 0.0,
                "bill": "m²",
                "rate": 0.0,
                "marker": "",
            }

        row = st.session_state.unit_data[unit_id]
        with st.expander(label, expanded=True):
            c1, c2, c3 = st.columns([1.1, 1.1, 1.1], gap="large")
            with c1:
                row["active"] = st.checkbox("Einheit aktiv", value=bool(row.get("active", True)), key=f"active_{unit_id}")
                row["name"] = st.text_input("Nutzung / Label", value=row.get("name", label), key=f"name_{unit_id}")
            with c2:
                row["bgf_oi"] = st.number_input("BGF o.i. (m²)", 0.0, key=f"bgfoi_{unit_id}")
            with c3:
                row["bgf_ui"] = st.number_input("BGF u.i. (m²)", 0.0, key=f"bgfui_{unit_id}")

            d1, d2, d3, d4 = st.columns([1, 1, 1, 1], gap="large")
            with d1:
                row["nf"] = st.number_input("NF (m²)", 0.0, key=f"nf_{unit_id}")
            with d2:
                row["qty"] = st.number_input("Anzahl", 0, key=f"qty_{unit_id}")
            with d3:
                row["bill"] = st.selectbox(
                    "Abrechnung",
                    list(BILLING.keys()),
                    format_func=lambda k: BILLING[k],
                    key=f"bill_{unit_id}",
                )
            with d4:
                row["rate"] = st.number_input(BILLING.get(row["bill"], "Ansatz"), 0.0, key=f"rate_{unit_id}")

            e1, e2, e3 = st.columns([1, 1, 1], gap="large")
            with e1:
                row["marker"] = st.text_input("Marker (optional, z.B. * / **)", key=f"marker_{unit_id}")

            st.session_state.unit_data[unit_id] = row
            st.markdown("<div class='cos-divider'></div>", unsafe_allow_html=True)
    card_end()

    card_start("Preview: Tabelle / Rechnung", "Nur aktivierte Einheiten werden berücksichtigt.")
    rows, totals = build_table_rows_kurzeln()

    kk1, kk2, kk3, kk4 = st.columns(4, gap="large")
    with kk1:
        st.metric("BGF gesamt", area(totals["sum_bgf"], 0) if totals["sum_bgf"] else "—")
    with kk2:
        st.metric("NF gesamt", area(totals["sum_nf"], 0) if totals["sum_nf"] else "—")
    with kk3:
        st.metric("NM / Monat", euro(totals["sum_nm_month"], 0) if totals["sum_nm_month"] else "—")
    with kk4:
        st.metric("NME p.a.", euro(totals["sum_nme"], 0) if totals["sum_nme"] else "—")

    header = rows[0]
    body = rows[1:]
    table_as_dicts = [dict(zip(header, r + [""] * (len(header) - len(r)))) for r in body]
    st.dataframe(table_as_dicts, use_container_width=True, hide_index=True)
    card_end()

    card_start("Freie Fußnote", "Optionaler Zusatz für die Tabelle.")
    st.session_state.free_footnote = st.text_area("Fußnote(n) (frei)", value=st.session_state.free_footnote, height=90)
    card_end()

# ============================================================
# Step 3 — Uploads + Titel-Auswahl
# ============================================================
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

def show_filenames(files, title: str):
    files = [f for f in (files or []) if f]
    if not files:
        st.markdown(f"<div class='small-muted'>{title}: —</div>", unsafe_allow_html=True)
        return
    names = [getattr(f, "name", "Datei") for f in files]
    st.markdown(f"<div class='small-muted'><b>{title}:</b> " + " · ".join([f"{n}" for n in names]) + "</div>", unsafe_allow_html=True)

def render_cover_preview(title: str, img_bytes: Optional[bytes], height: int = 160):
    if not img_bytes:
        st.markdown(f"<div class='small-muted'>{title}: —</div>", unsafe_allow_html=True)
        return
    b64 = image_bytes_to_base64(img_bytes)
    st.markdown(
        f"""
        <div style="border:1px solid rgba(0,0,0,0.08); border-radius:12px; overflow:hidden; background:#fff; margin-bottom:8px;">
            <div style="padding:6px 10px; font-size:12px; color:rgba(0,0,0,0.55); font-weight:700;">{title}</div>
            <div style="width:100%; height:{height}px; background:#f2f2f2;">
                <img src="data:image/jpeg;base64,{b64}" style="width:100%; height:100%; object-fit:contain; object-position:center; display:block;" />
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

ss_init("deckbild", None)
ss_init("visu_imgs", [])
ss_init("flurkarte", None)
ss_init("bauten_imgs", [])
ss_init("floorplans", [])
ss_init("bautenstand_text", "Aktueller Bautenstand")
ss_init("auto_enhance", True)
ss_init("deckbild_proc", None)
ss_init("visu_imgs_proc", [])
ss_init("flurkarte_proc", None)
ss_init("bauten_imgs_proc", [])
ss_init("floorplans_proc", [])

if st.session_state.step == 3:
    st.session_state.step3_visited = True
    card_start("3) Bilder & Medien", "Uploads werden automatisch optimiert und in der Vorschau angezeigt.")

    st.session_state.auto_enhance = st.checkbox(
        "Bilder automatisch verbessern (empfohlen)",
        value=bool(st.session_state.auto_enhance),
        key="auto_enhance_toggle",
    )

    st.session_state.bautenstand_text = st.text_input(
        "",
        value=st.session_state.bautenstand_text,
        placeholder="Aktueller Bautenstand",
        label_visibility="collapsed",
    )
    card_end()

    card_start("Uploads", "Dateien für Exposé und Visualisierungen.")
    upA, upB = st.columns([1.05, 1.0], gap="large")
    with upA:
        deckbild = st.file_uploader("Deckblatt-Bild", ["png", "jpg", "jpeg"], key="deck")
        visu_imgs = st.file_uploader(
            "Visualisierungen (mehrere) – automatische Verteilung",
            ["png", "jpg", "jpeg"],
            accept_multiple_files=True,
            key="visus",
        )
        flurkarte = st.file_uploader("Flurkarte (optional)", ["png", "jpg", "jpeg"], key="flur")

        show_filenames([deckbild] if deckbild else [], "Deckblatt")
        show_filenames(visu_imgs or [], "Visualisierungen")
        show_filenames([flurkarte] if flurkarte else [], "Flurkarte")

    with upB:
        bauten_imgs = st.file_uploader(
            "Bilder (Bautenstand/Objekt) – bis 8 pro Folie",
            ["png", "jpg", "jpeg"],
            accept_multiple_files=True,
            key="bauten",
        )
        floorplans = st.file_uploader("Grundrisse (mehrere)", ["png", "jpg", "jpeg"], accept_multiple_files=True, key="floorplans")

        show_filenames(bauten_imgs or [], "Bautenstand")
        show_filenames(floorplans or [], "Grundrisse")
    card_end()

    if st.button("Bilder optimieren & Vorschau", use_container_width=True):
        st.session_state.deckbild = deckbild
        st.session_state.visu_imgs = visu_imgs
        st.session_state.flurkarte = flurkarte
        st.session_state.bauten_imgs = bauten_imgs
        st.session_state.floorplans = floorplans

        enhance = bool(st.session_state.get("auto_enhance", True))

        deck_bytes = preprocess_image(deckbild, 3200, 2100, max_px=3000, enhance=enhance)
        flur_bytes = preprocess_image(flurkarte, 3600, 2200, max_px=3000, enhance=enhance)
        visu_bytes_list = []
        for u in (visu_imgs or []):
            processed = preprocess_image(u, 3200, 1800, max_px=3000, enhance=enhance)
            if processed:
                visu_bytes_list.append(processed)

        bauten_bytes_list = []
        for u in (bauten_imgs or []):
            processed = preprocess_image(u, 2400, 1500, max_px=3000, enhance=enhance)
            if processed:
                bauten_bytes_list.append(processed)

        floorplan_bytes_list = []
        for u in (floorplans or []):
            processed = preprocess_image(u, 3600, 2200, max_px=3000, enhance=enhance)
            if processed:
                floorplan_bytes_list.append(processed)

        st.session_state.deckbild_proc = deck_bytes
        st.session_state.visu_imgs_proc = visu_bytes_list
        st.session_state.flurkarte_proc = flur_bytes
        st.session_state.bauten_imgs_proc = bauten_bytes_list
        st.session_state.floorplans_proc = floorplan_bytes_list

    deckbild = st.session_state.get("deckbild", None)
    visu_imgs = st.session_state.get("visu_imgs", [])
    flurkarte = st.session_state.get("flurkarte", None)
    bauten_imgs = st.session_state.get("bauten_imgs", [])
    floorplans = st.session_state.get("floorplans", [])

    if deckbild or visu_imgs or flurkarte or bauten_imgs or floorplans:
        card_start("Preview", "So werden die Bilder in PPTX übernommen.")
        left, right = st.columns([1, 1], gap="large")

        deck_proc = st.session_state.deckbild_proc
        flur_proc = st.session_state.flurkarte_proc
        visu_proc = st.session_state.visu_imgs_proc
        bauten_proc = st.session_state.bauten_imgs_proc
        floor_proc = st.session_state.floorplans_proc

        with left:
            render_cover_preview("Deckblatt", deck_proc, height=200)
            render_cover_preview("Flurkarte", flur_proc, height=200)
        with right:
            first_visu = visu_proc[0] if visu_proc else None
            first_bauten = bauten_proc[0] if bauten_proc else None
            render_cover_preview("Visualisierung", first_visu, height=200)
            render_cover_preview("Bautenstand", first_bauten, height=200)
        card_end()

# ============================================================
# Step 4 — Export
# ============================================================
# PPTX GENERATION
# ============================================================
def build_pptx():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    W = 13.333
    H = 7.5
    M = 0.40

    CONTENT_X = M
    CONTENT_W = W - 2 * M

    BG = BG_LIGHT
    SOFT = SOFT_LIGHT
    TILE = TILE_LIGHT
    LINEC = LINE_LIGHT
    TEXT = TEXT_DARK
    GREY = TEXT_MUTED
    ACC = ACC_RED

    logo = build_logo_png()
    stand_val = datetime.now(ZoneInfo("Europe/Berlin")).strftime("%d.%m.%Y")

    def header2(slide, title, subtitle=""):
        set_bg(slide, BG)
        rect(slide, CONTENT_X, 0.25, CONTENT_W, 0.88, fill=TILE, line=LINEC, lw=1)
        rect(slide, CONTENT_X, 0.25, 0.08, 0.88, fill=ACC, line=ACC, lw=0)
        add_textbox(slide, CONTENT_X + 0.20, 0.36, CONTENT_W - 0.40, 0.50, title, size=18, bold=True, color=TEXT)
        if subtitle:
            add_textbox(slide, CONTENT_X + 0.20, 0.73, CONTENT_W - 0.40, 0.30, subtitle, size=10.5, color=GREY)
        add_logo(slide, logo)

    deckbild = st.session_state.get("deckbild", None)
    visu_imgs = st.session_state.get("visu_imgs", [])
    flurkarte = st.session_state.get("flurkarte", None)
    bauten_imgs = st.session_state.get("bauten_imgs", [])
    floorplans = st.session_state.get("floorplans", [])

    enhance = bool(st.session_state.get("auto_enhance", True))

    deck_bytes = st.session_state.get("deckbild_proc") or preprocess_image(deckbild, 3200, 2100, max_px=3000, enhance=enhance)
    flur_bytes = st.session_state.get("flurkarte_proc") or preprocess_image(flurkarte, 3600, 2200, max_px=3000, enhance=enhance)
    visu_bytes_list = st.session_state.get("visu_imgs_proc") or []
    if not visu_bytes_list:
        for u in (visu_imgs or []):
            processed = preprocess_image(u, 3200, 1800, max_px=3000, enhance=enhance)
            if processed:
                visu_bytes_list.append(processed)
    bauten_bytes_list = st.session_state.get("bauten_imgs_proc") or []
    if not bauten_bytes_list:
        for u in (bauten_imgs or []):
            processed = preprocess_image(u, 2400, 1500, max_px=3000, enhance=enhance)
            if processed:
                bauten_bytes_list.append(processed)
    floorplan_bytes_list = st.session_state.get("floorplans_proc") or []
    if not floorplan_bytes_list:
        for u in (floorplans or []):
            processed = preprocess_image(u, 3600, 2200, max_px=3000, enhance=enhance)
            if processed:
                floorplan_bytes_list.append(processed)

    deck_buf = bytes_to_buffer(deck_bytes)
    flur_buf = bytes_to_buffer(flur_bytes)
    all_visus = visu_bytes_list[:]

    managing_director = "Geschäftsführer: Dipl.-Ing. Oral Coskun"

    # ✅ Totals aus Step2
    rows_table, totals = build_table_rows_kurzeln()
    sum_bgf = float(totals["sum_bgf"] or 0.0)
    sum_nf = float(totals["sum_nf"] or 0.0)
    total_month = float(totals["sum_nm_month"] or 0.0)
    total_year = float(totals["sum_nme"] or 0.0)
    footnote_free = (st.session_state.get("free_footnote") or "").strip()

    # Slide 1 — Deckblatt
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    header2(s1, st.session_state.projektart, f"{st.session_state.city}")

    rect(s1, CONTENT_X, 1.25, CONTENT_W, 6.00, fill=SOFT, line=LINEC, lw=1)
    add_image_contain(s1, deck_buf, CONTENT_X + 0.10, 1.35, CONTENT_W - 0.20, 5.80,
                      placeholder_text="Kein Bild vorhanden.", placeholder_color=GREY)

    info_w, info_h = 5.20, 1.18
    info_x, info_y = CONTENT_X + 0.25, 5.90
    addr_box = rect(s1, info_x, info_y, info_w, info_h, fill=TILE, line=LINEC, lw=1)
    _set_shape_fill_transparency(addr_box, alpha=0.10)
    rect(s1, info_x, info_y, 0.08, info_h, fill=ACC, line=ACC, lw=0)

    add_textbox(s1, info_x + 0.24, info_y + 0.12, info_w - 0.34, 0.42, st.session_state.street_full, size=13.0, bold=True, color=TEXT)
    add_textbox(s1, info_x + 0.24, info_y + 0.52, info_w - 0.34, 0.30, f"{st.session_state.district} · {st.session_state.city}", size=10.8, color=GREY)
    add_textbox(s1, info_x + 0.24, info_y + 0.82, info_w - 0.34, 0.26, f"Stand: {stand_val}", size=10.2, color=GREY)

    company_businesscard_overlay(
        s1,
        CONTENT_X + CONTENT_W - 3.20, 1.45,
        3.20, 1.85,
        build_company_lines_for_businesscard(managing_director),
        show_title=False,
    )

    # Slide 2 — Vorhabensbeschreibung / Eckdaten
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    header2(
        s2,
        "Vorhabensbeschreibung / Eckdaten",
        f"{st.session_state.city} · {st.session_state.street_full}",
    )

    TOP_Y = 1.28
    GRID_H = 6.05
    PAD = 0.12
    GAP_X = 0.22
    GAP_Y = 0.18

    full_x = CONTENT_X
    full_w = CONTENT_W

    kpi_h = 1.28
    kpi_row_1x4(
        s2,
        [
            ("BGF gesamt", area(sum_bgf, 0) if sum_bgf else "—"),
            ("Nutzfläche", area(sum_nf, 0) if sum_nf else "—"),
            ("NM / Monat", euro(total_month, 0) if total_month else "—"),
            ("NME p.a.", euro(total_year, 0) if total_year else "—"),
        ],
        x0=full_x + PAD, y0=TOP_Y + PAD, w=full_w - 2 * PAD, h=kpi_h - 2 * PAD
    )

    below_y = TOP_Y + kpi_h + GAP_Y
    below_h = GRID_H - kpi_h - GAP_Y

    left_w = 7.15
    right_w = full_w - left_w - GAP_X
    left_x = full_x
    right_x = full_x + left_w + GAP_X

    rect(s2, left_x, below_y, left_w, below_h, fill=SOFT, line=LINEC, lw=1)
    rect(s2, right_x, below_y, right_w, below_h, fill=SOFT, line=LINEC, lw=1)

    desc_h = 1.55
    desc_x = left_x + PAD
    desc_y = below_y + PAD
    desc_w = left_w - 2 * PAD

    rect(s2, desc_x, desc_y, desc_w, desc_h, fill=TILE, line=LINEC, lw=1)

    add_textbox(s2, desc_x + 0.16, desc_y + 0.12, desc_w - 0.26, 0.28,
                "Vorhabensbeschreibung", size=11.2, bold=True, color=TEXT, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE)

    desc_text = build_project_description_text_kurzeln()

    add_text_autofit(
        s2, desc_x + 0.16, desc_y + 0.44, desc_w - 0.26, desc_h - 0.56,
        desc_text, start_size=9.6, min_size=7.8, color=TEXT, align=PP_ALIGN.JUSTIFY, v_anchor=MSO_ANCHOR.TOP
    )

    table_x = left_x + PAD
    table_y = desc_y + desc_h + GAP_Y
    table_w = left_w - 2 * PAD
    table_h = below_h - (table_y - below_y) - PAD - 0.22

    add_table(
        s2,
        x=table_x + 0.06, y=table_y + 0.06,
        w=table_w - 0.12, h=table_h - 0.12,
        rows=rows_table,
        header_fill=TABLE_GREY, header_text=RGBColor(255, 255, 255),
        zebra_a=RGBColor(255, 255, 255), zebra_b=RGBColor(248, 248, 248),
        text_color=RGBColor(20, 20, 20), border_hex="D0D0D0"
    )

    if footnote_free:
        add_textbox(s2, table_x, table_y + table_h + 0.06, table_w, 0.30,
                    footnote_free,
                    size=9.0, color=GREY, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE, pad=6)

    img_pad = PAD
    inner_rx = right_x + img_pad
    inner_ry = below_y + img_pad
    inner_rw = right_w - 2 * img_pad
    inner_rh = below_h - 2 * img_pad
    img_gap = 0.18
    each_h = (inner_rh - img_gap) / 2

    rect(s2, inner_rx, inner_ry, inner_rw, each_h, fill=TILE, line=LINEC, lw=1)
    add_image_contain(s2, deck_buf, inner_rx + 0.06, inner_ry + 0.06, inner_rw - 0.12, each_h - 0.12,
                      placeholder_text="Kein Bild vorhanden.", placeholder_color=GREY)

    v2 = bytes_to_buffer(all_visus[0]) if len(all_visus) >= 1 else None
    rect(s2, inner_rx, inner_ry + each_h + img_gap, inner_rw, each_h, fill=TILE, line=LINEC, lw=1)
    add_image_contain(s2, v2, inner_rx + 0.06, inner_ry + each_h + img_gap + 0.06, inner_rw - 0.12, each_h - 0.12,
                      placeholder_text="Kein Bild vorhanden.", placeholder_color=GREY)

    # Slide 3/4 — Makro / Mikro
    lat, lng, _ = geocode(full_address_for_maps(st.session_state.street_full, st.session_state.city))
    macro_pois = pick_pois_for_macro(lat, lng)
    micro_pois = pick_pois_for_micro(lat, lng)

    def info_left_map_right(slide, title_txt, sub_txt, zoom, pois, prompt_txt, show_distances=True):
        header2(slide, title_txt, sub_txt)

        left_w = 5.85
        gap_x = 0.22
        right_x = CONTENT_X + left_w + gap_x
        right_w = CONTENT_W - left_w - gap_x

        rect(slide, CONTENT_X, 1.35, left_w, 5.90, fill=SOFT, line=LINEC, lw=1)

        rect(slide, CONTENT_X + 0.14, 1.53, left_w - 0.28, 2.92, fill=TILE, line=LINEC, lw=1)
        txt = sanitize_ai(ai_text(prompt_txt), max_chars=1600)
        add_text_autofit(slide, CONTENT_X + 0.26, 1.64, left_w - 0.52, 2.70, txt,
                         start_size=9.6, min_size=7.0, color=TEXT, align=PP_ALIGN.JUSTIFY)

        list_x = CONTENT_X + 0.14
        list_y = 4.62
        list_w = left_w - 0.28
        list_h = 2.63

        draw_poi_list_vertical(slide, list_x, list_y, list_w, list_h, pois, PALETTE)

        rect(slide, right_x, 1.35, right_w, 5.90, fill=SOFT, line=LINEC, lw=1)
        mp = try_build_map_with_fallback(lat, lng, zoom=zoom, pois=pois, show_distances=bool(show_distances))
        add_image_cover(slide, mp, right_x + 0.10, 1.45, right_w - 0.20, 5.70)

    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    macro_prompt = (
        f"Erstelle einen bankentauglichen Zusatztext zur Makrolage (120–170 Wörter) "
        f"für {st.session_state.street_full}, {st.session_state.city}. "
        f"Fokus: Einbindung in Stadt/Region, überregionale Anbindung (Straße/Schiene), Umfeld. Keine erfundenen Zahlen."
    )
    info_left_map_right(
        s3,
        "Makrolage / Analyse",
        f"{st.session_state.city} · {st.session_state.street_full}",
        zoom=int(st.session_state.macro_zoom),
        pois=macro_pois,
        prompt_txt=macro_prompt,
        show_distances=bool(st.session_state.macro_show_markers),
    )

    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    micro_prompt = (
        f"Erstelle einen bankentauglichen Zusatztext zur Mikrolage (120–170 Wörter) "
        f"für {st.session_state.street_full}, {st.session_state.city} ({st.session_state.district}). "
        f"Fokus: Nahversorgung, ÖPNV, Umfeld, Nutzungsqualität. Keine erfundenen Zahlen."
    )
    info_left_map_right(
        s4,
        "Mikrolage / Analyse",
        f"{st.session_state.city} · {st.session_state.street_full}",
        zoom=int(st.session_state.micro_zoom),
        pois=micro_pois,
        prompt_txt=micro_prompt,
        show_distances=bool(st.session_state.micro_show_markers),
    )

    # Flurkarte
    if flur_buf:
        s5 = prs.slides.add_slide(prs.slide_layouts[6])
        header2(s5, "Aktuelle Flurkarte", f"{st.session_state.city} · {st.session_state.street_full}")
        rect(s5, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
        rect(s5, CONTENT_X + 0.10, 1.45, CONTENT_W - 0.20, 5.70, fill=TILE, line=LINEC, lw=1)
        add_image_contain(s5, flur_buf, CONTENT_X + 0.16, 1.51, CONTENT_W - 0.32, 5.58)

    # Galleries
    def gallery_construction(title_txt: str, uploads: List[bytes]):
        if not uploads:
            return
        imgs = [u for u in uploads if u]
        while imgs:
            s = prs.slides.add_slide(prs.slide_layouts[6])
            header2(s, title_txt, f"{st.session_state.city} · {st.session_state.projektart}")
            rect(s, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)

            batch = imgs[:8]
            imgs = imgs[8:]
            n = len(batch)
            x0, y0 = CONTENT_X + 0.22, 1.42
            area_w, area_h = CONTENT_W - 0.44, 5.76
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
                pic = bytes_to_buffer(batch[i])
                add_image_contain(s, pic, x + 0.06, y + 0.06, cell_w - 0.12, cell_h - 0.12)

    def gallery_visuals_hero(title_txt: str, deck: Optional[bytes], uploads: List[bytes]):
        vis = []
        if deck:
            vis.append(deck)
        for u in uploads or []:
            if u:
                vis.append(u)
        if not vis:
            return
        first_batch = True
        remaining = vis[:]
        while remaining:
            sN = prs.slides.add_slide(prs.slide_layouts[6])
            header2(sN, title_txt, f"{st.session_state.city} · {st.session_state.projektart}")
            rect(sN, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)

            batch = remaining[:8]
            remaining = remaining[8:]
            n = len(batch)
            x0b, y0b = CONTENT_X + 0.22, 1.42
            area_wb, area_hb = CONTENT_W - 0.44, 5.76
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
                inner_pad = 0.04 if (first_batch and i == 0) else 0.06
                img = bytes_to_buffer(batch[i])
                add_image_contain(sN, img, x + inner_pad, y + inner_pad, cell_w - (inner_pad * 2), cell_h - (inner_pad * 2))
            first_batch = False

    if bauten_bytes_list:
        construction_title = (st.session_state.get("bautenstand_text") or "").strip()
        if not construction_title:
            construction_title = "Aktueller Bautenstand"
        gallery_construction(construction_title, bauten_bytes_list)

    if deck_bytes or all_visus:
        gallery_visuals_hero("Visualisierungen", deck_bytes, all_visus)

    # Grundrisse
    if floorplan_bytes_list:
        for fp in floorplan_bytes_list:
            s = prs.slides.add_slide(prs.slide_layouts[6])
            header2(s, "Grundriss", f"{st.session_state.city} · {st.session_state.street_full}")
            rect(s, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
            rect(s, CONTENT_X + 0.10, 1.45, CONTENT_W - 0.20, 5.70, fill=TILE, line=LINEC, lw=1)
            pic = bytes_to_buffer(fp)
            add_image_contain(s, pic, CONTENT_X + 0.16, 1.51, CONTENT_W - 0.32, 5.58)

    # Letzte Folie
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

    org_text_extra = build_company_about_text_extra(st.session_state.expose_type, managing_director)
    org_text = (org_left_text_de + "\n\n" + org_text_extra).strip()

    org_diagram_buf = load_org_diagram()
    ref_imgs_bufs = load_ref_images()

    s_last = prs.slides.add_slide(prs.slide_layouts[6])
    header2(s_last, "Investor / Organigramm", f"{company_name}")

    M2 = M
    full_w = W - 2 * M2
    content_y = 1.30
    content_h = 6.05
    top_y = content_y
    top_h = 3.55
    gapc = 0.24
    col_w = (full_w - gapc) / 2
    left_x = M2
    right_x = M2 + col_w + gapc

    rect(s_last, left_x, top_y, col_w, top_h, fill=SOFT, line=LINEC, lw=1)
    rect(s_last, right_x, top_y, col_w, top_h, fill=SOFT, line=LINEC, lw=1)

    pad_in = 0.14
    rect(s_last, left_x + pad_in, top_y + pad_in, col_w - 2 * pad_in, top_h - 2 * pad_in, fill=TILE, line=LINEC, lw=1)
    add_text_autofit(
        s_last,
        left_x + pad_in + 0.06, top_y + pad_in + 0.06,
        col_w - 2 * pad_in - 0.12, top_h - 2 * pad_in - 0.12,
        org_text,
        start_size=10.0, min_size=7.0, color=TEXT, align=PP_ALIGN.JUSTIFY
    )

    if org_diagram_buf:
        dimg = bytes_to_buffer(preprocess_image(org_diagram_buf, 3000, 1800, max_px=3000, enhance=enhance))
        inner_pad = 0.10
        rect(s_last, right_x + inner_pad, top_y + inner_pad, col_w - 2 * inner_pad, top_h - 2 * inner_pad, fill=TILE, line=LINEC, lw=1)
        add_image_cover(s_last, dimg, right_x + inner_pad + 0.05, top_y + inner_pad + 0.05, col_w - 2 * inner_pad - 0.10, top_h - 2 * inner_pad - 0.10)
    else:
        add_textbox(s_last, right_x + pad_in, top_y + (top_h / 2) - 0.25, col_w - 2 * pad_in, 0.5,
                    "Organigramm fehlt in /assets/organigramm.*", size=12.0, color=GREY, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)

    ref_y = top_y + top_h + 0.22
    ref_h = (content_y + content_h) - ref_y
    ref_x = M2
    ref_w = full_w
    gap2 = 0.22
    card_w = (ref_w - 3 * gap2) / 4
    card_h = ref_h

    for i in range(4):
        x = ref_x + i * (card_w + gap2)
        y = ref_y
        rect(s_last, x, y, card_w, card_h, fill=SOFT, line=LINEC, lw=1)

        img_buf = ref_imgs_bufs[i] if i < len(ref_imgs_bufs) else None
        if img_buf:
            pic = bytes_to_buffer(preprocess_image(img_buf, 2400, 1500, max_px=3000, enhance=enhance))
            pad_img = 0.12
            add_image_contain(s_last, pic, x + pad_img, y + pad_img, card_w - 2 * pad_img, card_h - 2 * pad_img)
        else:
            add_textbox(s_last, x + 0.12, y + (card_h / 2) - 0.2, card_w - 0.24, 0.4,
                        "Kein Bild vorhanden.", size=10.5, color=GREY, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)

    out = BytesIO()
    prs.save(out)
    out.seek(0)
    fname = f"Expose_{sanitize_filename(st.session_state.street_full)}.pptx"
    return out, fname

# ============================================================
# Step 4 — Export
# ============================================================
if st.session_state.step == 4:
    card_start("4) Export", "Erstellt die PowerPoint und bietet sie direkt als Download an.")
    cL, cR = st.columns([1.2, 1.0], gap="large")
    with cL:
        if st.button("📥 PowerPoint erstellen", use_container_width=True):
            prog = st.progress(0, text="Export wird vorbereitet …")
            try:
                prog.progress(20, text="Daten werden geprüft …")
                time.sleep(0.05)

                prog.progress(45, text="Inhalte werden aufgebaut …")
                time.sleep(0.05)

                prog.progress(65, text="Karten werden vorbereitet …")
                time.sleep(0.05)

                prog.progress(85, text="PowerPoint wird erstellt …")

                pptx_bytes, fname = build_pptx()

                prog.progress(100, text="Fertig ✅")
                st.success("PowerPoint erstellt.")
                st.download_button(
                    "⬇️ Exposé (PPTX) herunterladen",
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
            "<div class='small-muted'>Hinweis: Inhalte werden aus deinen Eingaben erzeugt. "
            "Wenn Karten nicht verfügbar sind, wird automatisch ein Platzhalterbild genutzt.</div>",
            unsafe_allow_html=True,
        )
    card_end()
st.markdown("</div>", unsafe_allow_html=True)
