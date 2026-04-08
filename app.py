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


def cosimo_login():
    st.set_page_config(
        page_title="Cosimo Expos Studio - Login",
        page_icon="",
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

        .stApp{ background: #EFF1F4; }

        .login-card{
            max-width:460px;
            margin:100px auto;
            padding:34px 32px 30px 32px;
            border-radius:20px;
            background: #FFFFFF;
            box-shadow: 0 26px 80px rgba(0,0,0,.10);
            border: 1px solid rgba(0,0,0,.08);
            text-align:center;
        }

        .login-logo-wrap img{
            display:block;
            margin:0 auto 10px auto;
            max-width:260px;
            width:100%;
            height:auto;
        }
        .login-sub{
            color:rgba(0,0,0,.55);
            font-size:13px;
            margin:8px 0 18px 0;
        }

        .login-micro{
            color:rgba(0,0,0,.48);
            font-size:12px;
            margin:0 0 16px 0;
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
        st.error(f" Zu viele Fehlversuche - bitte {wait} Sekunden warten.")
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
                st.error(" 60 Sekunden gesperrt")

    st.markdown("</div>", unsafe_allow_html=True)
    st.stop()


if not st.session_state.cosimo_logged_in:
    cosimo_login()

# ============================================================
# app.py - Cosimo Expos Studio (DEUTSCH) + PPTX Generator (GOOGLE-ONLY)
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
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn

from openai import OpenAI

# ============================================================
#  LOCALHOST UI - CLEAN (nur Deutsch)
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

      /* Weniger Aussenabstand => mehr Platz */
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
      body, .stApp {{
        color: #111 !important;
      }}
      .stMarkdown p, .stMarkdown span, .stMarkdown div {{
        color: #111 !important;
      }}
      .stTextInput label, .stNumberInput label, .stTextArea label, .stSelectbox label,
      .stCheckbox label, .stRadio label, .stSlider label {{
        color: #111 !important;
      }}
      section[data-testid="stSidebar"] * {{
        color: #111 !important;
      }}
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
    st.error("OPENAI_API_KEY ist nicht gesetzt. (Settings  Secrets oder ENV)")
    st.stop()

GMAPS_KEY = get_secret("GOOGLE_MAPS_API_KEY")
if not GMAPS_KEY:
    st.error("GOOGLE_MAPS_API_KEY ist nicht gesetzt. (Settings  Secrets oder ENV)")
    st.stop()

MAPBOX_KEY = get_mapbox_token()
MAPBOX_3D_TOKEN = get_mapbox_3d_token()

MAPBOX_STYLE_ID = "mapbox/satellite-streets-v12"
MAPBOX_3D_STYLE = "mapbox/satellite-streets-v12"

client = OpenAI(api_key=OPENAI_KEY)

# ============================================================
#  PPTX COLORS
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
        return "-"
    if meters < 1000:
        return f"{int(round(meters))}{NBSP}m"
    km = meters / 1000.0
    return f"{km:.1f}".replace(".", ",") + f"{NBSP}km"

def sanitize_filename(s: str) -> str:
    s = (s or "").strip()
    s = s.replace("ss", "ss")
    s = re.sub(r"[^\w\- ]+", "", s, flags=re.U)
    s = re.sub(r"\s+", "_", s).strip("_")
    return s or "Expose"

def ellipsize(s: str, max_len: int) -> str:
    s = (s or "").strip()
    if len(s) <= max_len:
        return s
    return s[: max(0, max_len - 1)].rstrip() + "..."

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

def load_background_png() -> Optional[BytesIO]:
    p = os.path.join(ASSETS_DIR, "background.png")
    return to_png_bytes_from_path(p, remove_white=False)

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
    t0 = re.sub(r"[#_>]+", "", t0)
    t0 = re.sub(r"^\s[-]\s*", "", t0, flags=re.M)
    t0 = re.sub(r"\n{3,}", "\n\n", t0).strip()
    if max_chars and len(t0) > max_chars:
        t0 = t0[:max_chars].rstrip()
    return t0

# ============================================================
# CALCULATIONS
# ============================================================
def safe_div(a: float, b: float) -> float:
    return 0.0 if not b else float(a) / float(b)

# ============================================================
# ADDRESS HELPERS  (Hausnummer ist in "street_full" enthalten)
# ============================================================
def full_address_for_maps(street_full: str, city: str) -> str:
    street_full = (street_full or "").strip()
    city = (city or "").strip()
    return f"{street_full}, {city}".strip().strip(",")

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
    def pick_component(type_name: str) -> str:
        for comp in components or []:
            types = comp.get("types") or []
            if type_name in types:
                return (comp.get("long_name") or "").strip()
        return ""

    street_number = pick_component("street_number")
    route = pick_component("route")
    locality = pick_component("locality") or pick_component("postal_town") or pick_component("administrative_area_level_3")
    postal_code = pick_component("postal_code")
    district = pick_component("sublocality_level_1") or pick_component("sublocality") or pick_component("neighborhood")
    street_full = f"{route} {street_number}".strip()
    return {
        "street_full": street_full,
        "city": locality,
        "district": district,
        "zip": postal_code,
    }

# ============================================================
# GOOGLE MAPS HELPERS (Deutsch)
# ============================================================
def render_3d_snapshot(lat: float, lng: float, zoom: float, bearing: float, pitch: float, target_w: int, target_h: int) -> Optional[BytesIO]:
    if not MAPBOX_3D_TOKEN:
        return None
    width = int(target_w or 1280)
    height = int(target_h or 720)
    width = max(320, min(1280, width))
    height = max(320, min(1280, height))
    zoom = float(max(0.0, min(22.0, zoom)))
    bearing = float(max(0.0, min(360.0, bearing)))
    pitch = float(max(0.0, min(75.0, pitch)))
    scale_suffix = "@2x"
    url = (
        f"https://api.mapbox.com/styles/v1/{MAPBOX_3D_STYLE}/static/"
        f"{lng},{lat},{zoom:.2f},{bearing:.2f},{pitch:.2f}/{width}x{height}{scale_suffix}"
    )
    params = {"access_token": MAPBOX_3D_TOKEN}
    r = requests.get(url, params=params, timeout=25)
    if r.status_code != 200 or not r.content:
        return None
    return BytesIO(r.content)

def render_3d_preview_html(lat: float, lng: float, zoom: float, bearing: float, pitch: float) -> str:
    token = MAPBOX_3D_TOKEN or ""
    zoom = float(max(12.0, min(18.5, zoom)))
    bearing = float(max(0.0, min(360.0, bearing)))
    pitch = float(max(0.0, min(75.0, pitch)))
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
        container: "{map_id}",
        style: "mapbox://styles/{MAPBOX_3D_STYLE}",
        center: [{lng}, {lat}],
        zoom: {zoom},
        bearing: {bearing},
        pitch: {pitch},
        antialias: true
      }});
      map.on("style.load", () => {{
        map.addLayer({{
          id: "3d-buildings",
          source: "composite",
          "source-layer": "building",
          filter: ["==", "extrude", "true"],
          type: "fill-extrusion",
          minzoom: 14,
          paint: {{
            "fill-extrusion-color": "#d9d9d9",
            "fill-extrusion-height": ["get", "height"],
            "fill-extrusion-base": ["get", "min_height"],
            "fill-extrusion-opacity": 0.85
          }}
        }});
      }});
      const sendSnapshot = (reason) => {{
        try {{
          const dataUrl = map.getCanvas().toDataURL("image/png");
          Streamlit.setComponentValue({{ dataUrl, reason, ts: Date.now() }});
        }} catch (e) {{
          console.warn("Snapshot failed", e);
        }}
      }};
      map.on("load", () => {{
        Streamlit.setComponentReady();
        sendSnapshot("load");
      }});
      map.on("moveend", () => sendSnapshot("moveend"));
      const btn = document.getElementById("{btn_id}");
      if (btn) {{
        btn.addEventListener("click", () => sendSnapshot("manual"));
      }}
    </script>
    """

def gmaps_get(url, params, timeout=25):
    r = requests.get(url, params=params, timeout=timeout)
    if r.status_code != 200:
        raise RuntimeError(f"Google API HTTP {r.status_code}")
    return r.json()

def geocode(address: str) -> Tuple[float, float, str]:
    url = "https://maps.googleapis.com/maps/api/geocode/json"
    data = gmaps_get(url, {"address": address, "key": GMAPS_KEY, "language": "de"})
    if data.get("status") != "OK":
        raise RuntimeError(f"Geocoding fehlgeschlagen: {data.get('status')}")
    res = data["results"][0]
    loc = res["geometry"]["location"]
    return float(loc["lat"]), float(loc["lng"]), res.get("formatted_address", address)

def places_autocomplete(query: str, sessiontoken: str) -> List[Dict[str, str]]:
    if not query:
        return []
    url = "https://maps.googleapis.com/maps/api/place/autocomplete/json"
    params = {
        "input": query,
        "key": GMAPS_KEY,
        "language": "de",
        "components": "country:de",
        "types": "address",
    }
    if sessiontoken:
        params["sessiontoken"] = sessiontoken
    try:
        data = gmaps_get(url, params)
    except Exception:
        return []
    status = data.get("status")
    if status not in ("OK", "ZERO_RESULTS"):
        return []
    return [{"description": p.get("description", ""), "place_id": p.get("place_id", "")} for p in data.get("predictions", [])]

def place_details(place_id: str, sessiontoken: str) -> Dict:
    if not place_id:
        return {}
    url = "https://maps.googleapis.com/maps/api/place/details/json"
    params = {
        "place_id": place_id,
        "key": GMAPS_KEY,
        "language": "de",
        "fields": "geometry,address_component,formatted_address",
    }
    if sessiontoken:
        params["sessiontoken"] = sessiontoken
    data = gmaps_get(url, params)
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
    url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
    data = gmaps_get(
        url,
        {
            "location": f"{lat},{lng}",
            "radius": radius,
            "type": place_type,
            "language": "de",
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
            "language": "de",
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
    n = re.sub(r"\bCentral Station\b", "Hauptbahnhof", n, flags=re.I)
    n = re.sub(r"\bMain Station\b", "Hauptbahnhof", n, flags=re.I)
    return n

def label_from_types(types: List[str], fallback: str) -> str:
    tset = set(types or [])
    if "lodging" in tset:
        return "Hotel"
    if "train_station" in tset or "transit_station" in tset:
        return "Bahnhof"
    if "airport" in tset:
        return "Flughafen"
    if "supermarket" in tset or "grocery_or_supermarket" in tset:
        return "Supermarkt"
    if "convention_center" in tset:
        return "Messe"
    return fallback

def pick_pois_for_macro(lat: float, lng: float) -> List[Dict]:
    candidates = []
    candidates += [{"fallback_label": "Bahnhof", "p": p} for p in places_nearby(lat, lng, "train_station", 30000, 3)]
    candidates += [{"fallback_label": "Flughafen", "p": p} for p in places_nearby(lat, lng, "airport", 90000, 3)]
    candidates += [{"fallback_label": "Messe", "p": p} for p in places_nearby(lat, lng, "convention_center", 90000, 3)]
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
            {"label": label, "name": normalize_place_name(p.get("name")), "lat": p.get("lat"), "lng": p.get("lng"),
             "distance_m": dists[i]["distance_m"] if i < len(dists) else None}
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
            out.append({"name": normalize_place_name(p["name"]), "lat": p.get("lat"), "lng": p.get("lng"),
                        "distance_m": d[i]["distance_m"] if i < len(d) else None, "label": real_label})
        out.sort(key=lambda x: (x["distance_m"] is None, x["distance_m"] if x["distance_m"] is not None else 10**12))
        return out

    flat = []
    flat += dist_list(tr, "Bahnhof", "walking")
    flat += dist_list(su, "Supermarkt", "walking")
    flat += dist_list(ho, "Hotel", "driving")
    flat.sort(key=lambda x: (x["distance_m"] is None, x["distance_m"] if x["distance_m"] is not None else 10**12))
    return flat[:6]

def gmaps_static_image(center: str, zoom: int, size="640x360", scale=2, maptype="hybrid") -> BytesIO:
    if not MAPBOX_KEY:
        raise RuntimeError("Mapbox API Key fehlt")
    zoom = int(max(0, min(22, int(zoom))))
    size = size or "640x360"
    try:
        width_str, height_str = size.lower().split("x")
        width, height = int(width_str), int(height_str)
    except Exception:
        width, height = 640, 360
    scale = int(scale or 1)
    scale_suffix = "@2x" if scale == 2 else ""
    lat_str, lng_str = center.split(",")
    lat = float(lat_str.strip())
    lng = float(lng_str.strip())
    url = f"https://api.mapbox.com/styles/v1/mapbox/satellite-streets-v12/static/{lng},{lat},{zoom}/{width}x{height}{scale_suffix}"
    params = {"access_token": MAPBOX_KEY}
    r = requests.get(url, params=params, timeout=25)
    if r.status_code != 200 or not r.content:
        raise RuntimeError(f"Mapbox Static Fehler (HTTP {r.status_code}).")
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
    try:
        font = ImageFont.truetype("Arial.ttf", 34)
    except Exception:
        font = ImageFont.load_default()

    RED = project_color

    # Standort (Zielscheibe) - immer
    px, py = world_to_img(center_lat, center_lng)
    r_outer = 16
    r_inner = 5
    draw.ellipse((px - (r_outer + 8), py - (r_outer + 8), px + (r_outer + 8), py + (r_outer + 8)), fill=(255, 255, 255, 210))
    draw.ellipse((px - r_outer, py - r_outer, px + r_outer, py + r_outer), outline=RED, width=5)
    draw.ellipse((px - r_inner, py - r_inner, px + r_inner, py + r_inner), fill=RED)

    if not show_poi_badges:
        out = BytesIO()
        img.save(out, format="PNG")
        out.seek(0)
        return out

    def draw_centered_text(x, y, text, fill, shadow=False):
        try:
            if shadow:
                draw.text((x + 1, y + 1), text, fill=(0, 0, 0, 120), font=font, anchor="mm")
            draw.text((x, y), text, fill=fill, font=font, anchor="mm")
        except TypeError:
            bbox = draw.textbbox((0, 0), text, font=font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            if shadow:
                draw.text((x - tw / 2 + 1, y - th / 2 + 1), text, fill=(0, 0, 0, 120), font=font)
            draw.text((x - tw / 2, y - th / 2), text, fill=fill, font=font)

    badge_r = 16
    for i, p in enumerate((pois or [])[:6], start=1):
        plat, plng = p.get("lat"), p.get("lng")
        if plat is None or plng is None:
            continue
        x, y = world_to_img(plat, plng)
        draw.ellipse((x - (badge_r + 6), y - (badge_r + 6), x + (badge_r + 6), y + (badge_r + 6)), fill=(255, 255, 255, 230))
        draw.ellipse((x - badge_r, y - badge_r, x + badge_r, y + badge_r), fill=RED)
        draw_centered_text(x, y, str(i), fill=(255, 255, 255, 255), shadow=True)

    out = BytesIO()
    img.save(out, format="PNG")
    out.seek(0)
    return out

def try_build_map_with_fallback(lat: float, lng: float, zoom: int, pois: List[Dict], show_distances: bool, size: str = "1280x720", scale: int = 2) -> BytesIO:
    try:
       base = gmaps_static_image(center=f"{lat},{lng}", zoom=zoom, size=size, scale=scale, maptype="hybrid")
       return overlay_markers_on_static_map(
            base, lat, lng, zoom, pois,
            show_poi_badges=bool(show_distances),
            project_color=(224, 5, 24, 255),
        )
    except Exception as e:
        msg = str(e)
        if "403" in msg:
            msg = "Mapbox: 403 (Key/Restriktionen)"
        elif "400" in msg:
            msg = "Mapbox: 400 (Parameter/Size/Zoom)"
        else:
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
    run.font.name = "Calibri"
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
    run.font.name = "Calibri"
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
    img_buf.seek(0)
    return slide.shapes.add_picture(img_buf, Inches(x), Inches(y), width=Inches(w), height=Inches(h))

def add_logo(slide, logo_png: Optional[BytesIO], slide_w=13.333, x_override=None, y_override=None, w_override=None, h_override=None):
    if not logo_png:
        return
    logo_w = w_override if w_override else 1.60
    logo_h = h_override if h_override else 0.65
    x = x_override if x_override is not None else (slide_w - 0.55 - logo_w)
    y = y_override if y_override is not None else 0.18
    logo_png.seek(0)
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
    add_textbox(slide, x + dx, y + dy, w, h, text, size=size, bold=bold, color=shadow, align=align, v_anchor=MSO_ANCHOR.TOP)
    add_textbox(slide, x, y, w, h, text, size=size, bold=bold, color=main, align=align, v_anchor=MSO_ANCHOR.TOP)

# ============================================================
# PPTX TABLE BORDER
# ============================================================
def _set_cell_border(cell, color="000000", width="3175"):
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
    header_fill=TABLE_GREY, header_text=RGBColor(255, 255, 255),
    zebra_a=RGBColor(255, 255, 255), zebra_b=RGBColor(248, 248, 248),
    text_color=RGBColor(20, 20, 20), border_hex="000000"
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
            run.font.name = "Calibri"
            run.font.size = Pt(8.0 if r == 0 else 8.2)
            is_total = (rows[r][0] == "Summe") if r < len(rows) else False
            run.font.bold = True if (r == 0 or is_total) else False
            run.font.color.rgb = header_text if r == 0 else text_color

            cell.fill.solid()
            cell.fill.fore_color.rgb = header_fill if r == 0 else (zebra_a if (r % 2 == 0) else zebra_b)
            _set_cell_border(cell, color=border_hex, width="3175")
    return tbl

# ============================================================
# PPTX - DISTANCE LIST
# ============================================================
def draw_poi_list_vertical(slide, x, y, w, h, pois: List[Dict], palette):
    LINEC = palette["LINE"]
    TILE = palette["TILE"]
    SOFT = palette["SOFT"]
    GREY = palette["GREY"]
    TEXT = palette["TEXT_DARK"]
    ACC = palette["ACC"]

    rect(slide, x, y, w, h, fill=SOFT, line=LINEC, lw=1)
    pad = 0.08
    inner_x, inner_y = x + pad, y + pad
    inner_w, inner_h = w - 2 * pad, h - 2 * pad

    items = (pois or [])[:6]
    if not items:
        rect(slide, inner_x, inner_y, inner_w, inner_h, fill=TILE, line=LINEC, lw=1)
        add_textbox_compact(slide, inner_x, inner_y, inner_w, inner_h,
                            "Keine Standorte gefunden",
                            size=10.0, color=GREY, align=PP_ALIGN.CENTER)
        return

    gapy = 0.05
    n = len(items)
    row_h = (inner_h - gapy * (n - 1)) / n
    if row_h < 0.58 and n > 1:
        gapy = 0.04
        row_h = (inner_h - gapy * (n - 1)) / n

    dist_col_w = min(1.10, inner_w * 0.36)
    name_col_w = inner_w - dist_col_w
    bar_w = 0.075

    for i, p in enumerate(items, start=1):
        cy = inner_y + (i - 1) * (row_h + gapy)
        rect(slide, inner_x, cy, inner_w, row_h, fill=TILE, line=LINEC, lw=1)
        rect(slide, inner_x, cy, bar_w, row_h, fill=ACC, line=ACC, lw=0)
        add_textbox_compact(slide, inner_x, cy, bar_w, row_h, str(i), size=9.2, bold=True, color=RGBColor(255, 255, 255), align=PP_ALIGN.CENTER)

        name = ellipsize((p.get("name") or "").strip() or "-", 42)
        label = ellipsize((p.get("label") or "").strip(), 32)
        d = dist_fmt(p.get("distance_m"))

        top_h = row_h * 0.60
        bot_h = row_h - top_h

        add_text_autofit_compact(slide, inner_x + bar_w + 0.03, cy + 0.01, name_col_w - 0.11, top_h - 0.02,
                                 name, start_size=9.0, min_size=6.8, color=TEXT, bold=True, align=PP_ALIGN.LEFT)
        add_text_autofit_compact(slide, inner_x + bar_w + 0.03 + name_col_w, cy + 0.01, dist_col_w - 0.12, top_h - 0.02,
                                 d, start_size=8.8, min_size=6.8, color=TEXT, bold=False, align=PP_ALIGN.RIGHT)
        add_text_autofit_compact(slide, inner_x + bar_w + 0.03, cy + top_h, inner_w - bar_w - 0.06, bot_h,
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
company_register = "Amtsgericht Duisburg - HRB 7035"

# ============================================================
# Header shell
# ============================================================
logo_path_ui = get_logo_path_ui()

st.markdown('<div class="cos-shell">', unsafe_allow_html=True)
hL, hR = st.columns([1.55, 0.45], gap="large")
with hL:
    st.markdown('<div class="cos-header">', unsafe_allow_html=True)
    st.markdown(
        """
        <div>
          <div class="cos-title">Cosimo Expos Studio</div>
          <div class="cos-sub">Enterprise-Expos - Strukturierter Wizard - Export als PPTX</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

with hR:
    if logo_path_ui:
        st.image(logo_path_ui, width=120)

nav = st.columns(4, gap="small")
with nav[0]:
    if st.button("Adresse", use_container_width=True):
        set_step(1)
with nav[1]:
    if st.button("Tabelle", use_container_width=True):
        set_step(2)
with nav[2]:
    if st.button("Bilder", use_container_width=True):
        set_step(3)
with nav[3]:
    if st.button("Export", use_container_width=True):
        set_step(4)

st.markdown("<div class='cos-divider'></div>", unsafe_allow_html=True)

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
# Step 1 - Adresse & Basis + Karten-Zoom + Marker-Schalter
# (Hausnummerfeld entfernt -> Straße inkl. Hausnummer)
# ============================================================
ss_init("expose_type", "Bank")
ss_init("street_full", "")
ss_init("city", "")
ss_init("district", "")
ss_init("projektart", "Neubau - Mixed Use")
ss_init("micro_3d_enabled", False)
ss_init("micro_3d_zoom", 16.2)
ss_init("micro_3d_pitch", 60.0)
ss_init("micro_3d_bearing", 20.0)
ss_init("micro_3d_snapshot_png_b64", "")

ss_init("macro_zoom", 9)
ss_init("micro_zoom", 17)
ss_init("macro_show_markers", True)
ss_init("micro_show_markers", True)

if st.session_state.step == 1:
    card_start("Adresse & Basis", "Zentrale Projektdaten für die Titelseiten und Karten.")
    a1, a3, a4 = st.columns([1.55, 1.0, 1.0], gap="large")
    with a1:
        st.session_state.street_full = st.text_input("Straße inkl. Hausnummer", value=st.session_state.street_full)
        ss_init("place_id", "")
        ss_init("zip", "")
        ss_init("places_sessiontoken", "")
        ss_init("last_selected_place_id", "")
        ss_init("place_details_cache", {})
        ss_init("last_places_query", "")
        ss_init("last_places_query_ts", 0.0)
        ss_init("last_places_suggestions", [])
        ss_init("place_lat", None)
        ss_init("place_lng", None)

        street_query = (st.session_state.street_full or "").strip()
        suggestions = []
        if len(street_query) >= 4:
            if not st.session_state.places_sessiontoken:
                st.session_state.places_sessiontoken = uuid.uuid4().hex
            now = time.monotonic()
            if (
                street_query == st.session_state.last_places_query
                and now - float(st.session_state.last_places_query_ts) < 0.4
            ):
                suggestions = st.session_state.last_places_suggestions
            else:
                suggestions = places_autocomplete(street_query, st.session_state.places_sessiontoken)
                st.session_state.last_places_query = street_query
                st.session_state.last_places_query_ts = now
                st.session_state.last_places_suggestions = suggestions

        if len(suggestions) >= 2:
            options = []
            for s in suggestions:
                label = format_suggestion(s.get("description", ""))
                place_id = s.get("place_id", "")
                if label and place_id:
                    options.append({"label": label, "place_id": place_id})
            if options:
                labels = [o["label"] for o in options]
                selected_label = st.selectbox("Adresse auswählen", labels, index=None, placeholder="Adresse auswählen")
                if selected_label:
                    selected = next((o for o in options if o["label"] == selected_label), None)
                    new_place_id = (selected or {}).get("place_id", "")
                    if new_place_id and new_place_id != st.session_state.last_selected_place_id:
                        try:
                            details = place_details(new_place_id, st.session_state.places_sessiontoken)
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
                            st.session_state.place_id = new_place_id
                            st.session_state.last_selected_place_id = new_place_id
                            st.session_state.place_details_cache[new_place_id] = details
                            loc = (details.get("geometry") or {}).get("location") or {}
                            if "lat" in loc and "lng" in loc:
                                st.session_state.place_lat = float(loc.get("lat"))
                                st.session_state.place_lng = float(loc.get("lng"))
                            st.session_state.places_sessiontoken = uuid.uuid4().hex
                            st.rerun()
    with a3:
        st.session_state.city = st.text_input("Stadt", value=st.session_state.city)
    with a4:
        st.session_state.district = st.text_input("Stadtteil/Bezirk", value=st.session_state.district)

    st.session_state.projektart = st.text_input("Projektart (Titel)", value=st.session_state.projektart)
    card_end()

    card_start("Karten-Einstellung", "Zoom + optionale Distanzpunkte. Die Zielscheibe (Standort) wird immer angezeigt.")
    z1, z2 = st.columns([1, 1], gap="large")
    with z1:
        st.session_state.macro_zoom = st.slider("Makrolage: Zoom (weiter weg = kleinere Zahl)", min_value=4, max_value=16, value=int(st.session_state.macro_zoom))
    with z2:
        st.session_state.micro_zoom = st.slider("Mikrolage: Zoom (näher dran = grössere Zahl)", min_value=12, max_value=20, value=int(st.session_state.micro_zoom))

    c1, c2 = st.columns([1, 1], gap="large")
    with c1:
        st.session_state.macro_show_markers = st.checkbox("Makrolage: Distanzen anzeigen (1-6)", value=bool(st.session_state.macro_show_markers))
    with c2:
        st.session_state.micro_show_markers = st.checkbox("Mikrolage: Distanzen anzeigen (1-6)", value=bool(st.session_state.micro_show_markers))
        st.session_state.micro_3d_enabled = st.checkbox("3D-Maps", value=bool(st.session_state.micro_3d_enabled))
        if st.session_state.micro_3d_enabled:
            st.session_state.micro_3d_zoom = st.slider(
                "3D-Maps: Zoom",
                min_value=12.0,
                max_value=18.5,
                value=float(st.session_state.micro_3d_zoom),
                step=0.1,
            )
            st.session_state.micro_3d_pitch = st.slider(
                "3D-Maps: Pitch",
                min_value=0.0,
                max_value=75.0,
                value=float(st.session_state.micro_3d_pitch),
                step=1.0,
            )
            st.session_state.micro_3d_bearing = st.slider(
                "3D-Maps: Bearing",
                min_value=0.0,
                max_value=360.0,
                value=float(st.session_state.micro_3d_bearing),
                step=1.0,
            )
    card_end()

    card_start("Karten-Vorschau", "Vorschau entspricht der PowerPoint (Hybrid-Karte).")

    try:
        lat, lng, _ = resolve_location_for_maps()
        macro_pois = pick_pois_for_macro(lat, lng)
        micro_pois = pick_pois_for_micro(lat, lng)
    
        pL, pR = st.columns([1, 1], gap="large")
        with pL:
            st.markdown("<div class='small-muted'><b>Makrolage</b></div>", unsafe_allow_html=True)
            m = try_build_map_with_fallback(lat, lng, zoom=int(st.session_state.macro_zoom), pois=macro_pois, show_distances=bool(st.session_state.macro_show_markers))
            st.image(m, use_container_width=True)
        with pR:
            if st.session_state.micro_3d_enabled:
                token = get_mapbox_3d_token()
                if not token:
                    st.error("Mapbox Token fehlt. Bitte in Secrets setzen.")
                else:
                    html = render_3d_preview_html(
                        lat,
                        lng,
                        zoom=float(st.session_state.micro_3d_zoom),
                        bearing=float(st.session_state.micro_3d_bearing),
                        pitch=float(st.session_state.micro_3d_pitch),
                    )
                    st.components.v1.html(html, height=440, scrolling=False)
                    if st.button("3D-Snapshot für Export speichern"):
                        snapshot = render_3d_snapshot(
                            lat,
                            lng,
                            zoom=float(st.session_state.micro_3d_zoom),
                            bearing=float(st.session_state.micro_3d_bearing),
                            pitch=float(st.session_state.micro_3d_pitch),
                            target_w=1280,
                            target_h=720,
                        )
                        if snapshot:
                            snapshot_b64 = base64.b64encode(snapshot.getvalue()).decode("utf-8")
                            st.session_state.micro_3d_snapshot_png_b64 = f"data:image/png;base64,{snapshot_b64}"
            else:
                mi = try_build_map_with_fallback(lat, lng, zoom=int(st.session_state.micro_zoom), pois=micro_pois, show_distances=bool(st.session_state.micro_show_markers))
                st.image(mi, use_container_width=True)
            
    except Exception as e:
        st.error(f"Karten-Vorschau nicht möglich: {e}")
    card_end()
    
# ============================================================
# Step 2 - Tabelle / Eckdaten (Kürzel) + BGF o.i./u.i. + GRZ/GFZ + Preview + freie Fußnote
# (Nur pro Einheit & pro m² - kein Kaufpreis)
# ============================================================
ss_init("site_area_m2", 0.0)          # Grundstücksfläche
ss_init("site_coverage_m2", 0.0)      # Grundfläche (überbaute Fläche)
ss_init("gross_floor_area_m2", 0.0)   # Geschossfläche (für GFZ)
ss_init("free_footnote", "")          # frei editierbar

# Nutzungen: erst auswählen, dann Eingaben anzeigen
UNIT_PRESETS = [
    {"id": "WE", "code": "WE", "label": "Wohnen"},
    {"id": "GE", "code": "GE", "label": "Gewerbe"},
    {"id": "Zi", "code": "Zi", "label": "Zimmer"},
    {"id": "EH", "code": "EH", "label": "Einheiten"},
    {"id": "APP", "code": "APP", "label": "Apartments"},
    {"id": "ST_oi", "code": "ST", "label": "Stellplätze o.i."},
    {"id": "ST_ui", "code": "ST", "label": "Stellplätze u.i."},
    {"id": "GA", "code": "GA", "label": "Garagen"},
]

ss_init("active_units", ["WE", "GE", "ST_oi"])

DEFAULT_UNIT_VALUES = {
    "WE": {
        "bgf_oi": 3100.0,
        "bgf_ui": 120.0,
        "nf": 2600.0,
        "qty": 48,
        "bill": "pro_m2",
        "rate": 15.5,
        "marker": "",
    },
    "GE": {
        "bgf_oi": 1350.0,
        "bgf_ui": 90.0,
        "nf": 1100.0,
        "qty": 5,
        "bill": "pro_m2",
        "rate": 18.0,
        "marker": "",
    },
    "ST_oi": {
        "bgf_oi": 140.0,
        "bgf_ui": 0.0,
        "nf": 0.0,
        "qty": 40,
        "bill": "pro_einheit",
        "rate": 65.0,
        "marker": "",
    },
}
ss_init(
    "unit_data",
    {
        u["id"]: {
            "code": u["code"],
            "label": u["label"],
            "bgf_oi": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("bgf_oi", 0.0),
            "bgf_ui": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("bgf_ui", 0.0),
            "nf": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("nf", 0.0),
            "qty": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("qty", 0),
            "bill": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("bill", "pro_einheit" if u["id"] != "GE" else "pro_m2"),
            "rate": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("rate", 0.0),
            "marker": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("marker", ""),
        }
        for u in UNIT_PRESETS
    },
)

BILLING = {
    "pro_einheit": "NM pro Einheit/Monat (€)",
    "pro_m2": "NM pro m/Monat (€)",
}


def compute_row(row: dict) -> dict:
    code = (row.get("code") or "").strip()
    label = (row.get("label") or "").strip()
    bgf_oi = float(row.get("bgf_oi") or 0.0)
    bgf_ui = float(row.get("bgf_ui") or 0.0)
    nf = float(row.get("nf") or 0.0)
    qty = int(row.get("qty") or 0)
    bill = row.get("bill") or "pro_einheit"
    rate = float(row.get("rate") or 0.0)
    marker = (row.get("marker") or "").strip()

    bgf_total = bgf_oi + bgf_ui

    # Monatsnetto
    if bill == "pro_m2":
        nm_month = nf * rate if nf and rate else 0.0
        nm_unit = (nm_month / qty) if qty else 0.0
        nm_m2 = rate
    else:  # pro_einheit
        nm_month = qty * rate if qty and rate else 0.0
        nm_unit = rate
        nm_m2 = (nm_month / nf) if nf else 0.0

    nme_pa = nm_month * 12.0

    return {
        "code": code, "label": label, "marker": marker,
        "bgf_oi": bgf_oi, "bgf_ui": bgf_ui, "bgf_total": bgf_total,
        "nf": nf, "qty": qty, "bill": bill, "rate": rate,
        "nm_month": nm_month, "nm_unit": nm_unit, "nm_m2": nm_m2, "nme_pa": nme_pa
    }

def build_table_rows_kurzeln() -> Tuple[List[List[str]], Dict[str, float]]:
    header = [
        "Kürzel / Nutzung",
        "BGF o.i. (m²)",
        "BGF u.i. (m²)",
        "BGF ges. (m²)",
        "NF (m²)",
        "Anzahl",
        "NM / Monat",
        "NM / Einheit",
        "NM / m²",
        "NME p.a."
    ]

    active_rows = []
    for unit_id in st.session_state.active_units:
        row = st.session_state.unit_data.get(unit_id)
        if row:
            active_rows.append(row)
    computed = [compute_row(r) for r in active_rows]

    sum_bgf_oi = sum(x["bgf_oi"] for x in computed)
    sum_bgf_ui = sum(x["bgf_ui"] for x in computed)
    sum_bgf = sum(x["bgf_total"] for x in computed)
    sum_nf = sum(x["nf"] for x in computed)
    sum_nm_month = sum(x["nm_month"] for x in computed)
    sum_nme = sum(x["nme_pa"] for x in computed)

    rows = [header]
    for x in computed:
        name = f"{x['code']} - {x['label']}{x['marker']}"
        rows.append([
            name,
            area(x["bgf_oi"], 0) if x["bgf_oi"] else "-",
            area(x["bgf_ui"], 0) if x["bgf_ui"] else "-",
            area(x["bgf_total"], 0) if x["bgf_total"] else "-",
            area(x["nf"], 0) if x["nf"] else "-",
            str(x["qty"]) if x["qty"] else "-",
            euro(x["nm_month"], 0) if x["nm_month"] else "-",
            euro(x["nm_unit"], 0) if x["nm_unit"] else "-",
            euro(x["nm_m2"], 2) if x["nm_m2"] else "-",
            euro(x["nme_pa"], 0) if x["nme_pa"] else "-",
        ])

    nm_m2_total = (sum_nm_month / sum_nf) if sum_nf else 0.0
    rows.append([
        "Summe",
        area(sum_bgf_oi, 0) if sum_bgf_oi else "-",
        area(sum_bgf_ui, 0) if sum_bgf_ui else "-",
        area(sum_bgf, 0) if sum_bgf else "-",
        area(sum_nf, 0) if sum_nf else "-",
        "",
        euro(sum_nm_month, 0) if sum_nm_month else "-",
        "",
        euro(nm_m2_total, 2) if nm_m2_total else "-",
        euro(sum_nme, 0) if sum_nme else "-",
    ])

    totals = {
        "sum_bgf_oi": float(sum_bgf_oi),
        "sum_bgf_ui": float(sum_bgf_ui),
        "sum_bgf": float(sum_bgf),
        "sum_nf": float(sum_nf),
        "sum_nm_month": float(sum_nm_month),
        "sum_nme": float(sum_nme),
    }
    return rows, totals

def ratio_str(v: float) -> str:
    if v <= 0:
        return "-"
    return f"{v:.2f}".replace(".", ",")

if st.session_state.step == 2:
    card_start("2) Tabelle / Eckdaten (Kürzel)", "Einheiten auswählen und nur die relevanten Eingaben anzeigen.")
    st.markdown("<div class='small-muted'>WE / GE / Zi / EH / ST (o.i./u.i.) / GA / APP frei kombinierbar. BGF getrennt nach o.i. / u.i. möglich.</div>", unsafe_allow_html=True)
    card_end()

    card_start("Grundstück / Kennzahlen", "Basiswerte für GRZ/GFZ und Grundstücksangaben.")
    g1, g2, g3 = st.columns(3, gap="large")
    with g1:
        st.session_state.site_area_m2 = st.number_input("Grundstücksfläche (m²)", 0.0, value=float(st.session_state.site_area_m2))
    with g2:
        st.session_state.site_coverage_m2 = st.number_input("Grundfläche / überbaute Fläche (m²)", 0.0, value=float(st.session_state.site_coverage_m2))
    with g3:
        st.session_state.gross_floor_area_m2 = st.number_input("Geschossfläche (m²)", 0.0, value=float(st.session_state.gross_floor_area_m2))

    grz = safe_div(st.session_state.site_coverage_m2, st.session_state.site_area_m2) if st.session_state.site_area_m2 else 0.0
    gfz = safe_div(st.session_state.gross_floor_area_m2, st.session_state.site_area_m2) if st.session_state.site_area_m2 else 0.0

    k1, k2, k3 = st.columns(3, gap="large")
    with k1:
        st.metric("GRZ", ratio_str(grz))
    with k2:
        st.metric("GFZ", ratio_str(gfz))
    with k3:
        st.metric("Grundstück", area(st.session_state.site_area_m2, 0) if st.session_state.site_area_m2 else "-")
    card_end()

    card_start("Einheiten auswählen", "Bitte zuerst die benötigten Einheiten aktivieren. Nur aktivierte Einheiten werden angezeigt und berechnet.")
    selected = []
    cols = st.columns(4, gap="small")
    for idx, unit in enumerate(UNIT_PRESETS):
        with cols[idx % 4]:
            is_checked = unit["id"] in st.session_state.active_units
            checked = st.checkbox(f"{unit['code']} - {unit['label']}", value=is_checked, key=f"sel_{unit['id']}")
            if checked:
                selected.append(unit["id"])
    st.session_state.active_units = selected
    card_end()

    card_start("Eingaben je Einheit", "Parameter je Nutzung. Nur aktive Einheiten werden angezeigt.")
    if not st.session_state.active_units:
        st.markdown("<div class='small-muted'>Bitte mindestens eine Einheit auswählen.</div>", unsafe_allow_html=True)
    else:
        for unit_id in st.session_state.active_units:
            row = st.session_state.unit_data.get(unit_id, {})
            ss_init(f"bgfoi_{unit_id}", float(row.get("bgf_oi", 0.0)))
            ss_init(f"bgfui_{unit_id}", float(row.get("bgf_ui", 0.0)))
            ss_init(f"nf_{unit_id}", float(row.get("nf", 0.0)))
            ss_init(f"qty_{unit_id}", int(row.get("qty", 0)))
            ss_init(f"bill_{unit_id}", row.get("bill", "pro_einheit"))
            ss_init(f"rate_{unit_id}", float(row.get("rate", 0.0)))
            ss_init(f"marker_{unit_id}", row.get("marker", ""))
            st.markdown(f"<div class='small-muted'><b>{row.get('code','')} - {row.get('label','')}</b></div>", unsafe_allow_html=True)

            d1, d2, d3, d4 = st.columns([1, 1, 1, 1], gap="large")
            with d1:
                row["bgf_oi"] = st.number_input("BGF o.i. (m²)", 0.0, key=f"bgfoi_{unit_id}")
            with d2:
                row["bgf_ui"] = st.number_input("BGF u.i. (m²)", 0.0, key=f"bgfui_{unit_id}")
            with d3:
                row["nf"] = st.number_input("NF (m²)", 0.0, key=f"nf_{unit_id}")
            with d4:
                row["qty"] = st.number_input("Anzahl", 0, key=f"qty_{unit_id}")

            e1, e2, e3 = st.columns([1, 1, 1], gap="large")
            with e1:
                row["bill"] = st.selectbox(
                    "Abrechnung",
                    list(BILLING.keys()),
                    format_func=lambda k: BILLING[k],
                    key=f"bill_{unit_id}",
                )
            with e2:
                row["rate"] = st.number_input(BILLING.get(row["bill"], "Ansatz"), 0.0, key=f"rate_{unit_id}")
            with e3:
                row["marker"] = st.text_input("Marker (optional, z.B. * / **)", key=f"marker_{unit_id}")

            st.session_state.unit_data[unit_id] = row
            st.markdown("<div class='cos-divider'></div>", unsafe_allow_html=True)
    card_end()

    card_start("Preview: Tabelle / Rechnung", "Nur aktivierte Einheiten werden berücksichtigt.")
    rows, totals = build_table_rows_kurzeln()

    kk1, kk2, kk3, kk4 = st.columns(4, gap="large")
    with kk1:
        st.metric("BGF gesamt", area(totals["sum_bgf"], 0) if totals["sum_bgf"] else "-")
    with kk2:
        st.metric("NF gesamt", area(totals["sum_nf"], 0) if totals["sum_nf"] else "-")
    with kk3:
        st.metric("NM / Monat", euro(totals["sum_nm_month"], 0) if totals["sum_nm_month"] else "-")
    with kk4:
        st.metric("NME p.a.", euro(totals["sum_nme"], 0) if totals["sum_nme"] else "-")

    header = rows[0]
    body = rows[1:]
    table_as_dicts = [dict(zip(header, r + [""] * (len(header) - len(r)))) for r in body]
    st.dataframe(table_as_dicts, use_container_width=True, hide_index=True)
    card_end()

    card_start("Freie Fußnote", "Optionaler Zusatz für die Tabelle.")
    st.session_state.free_footnote = st.text_area("Fußnote(n) (frei)", value=st.session_state.free_footnote, height=90)
    card_end()

# ============================================================
# Step 3 - Uploads + Titel-Auswahl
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
        st.markdown(f"<div class='small-muted'>{title}: -</div>", unsafe_allow_html=True)
        return
    names = [getattr(f, "name", "Datei") for f in files]
    st.markdown(f"<div class='small-muted'><b>{title}:</b> " + " - ".join([f"{n}" for n in names]) + "</div>", unsafe_allow_html=True)

ss_init("deckbild", None)
ss_init("visu_imgs", [])
ss_init("flurkarte", None)
ss_init("bauten_imgs", [])
ss_init("floorplans", [])
ss_init("gallery_title_choice", "Bilder aktueller Bautenstand")
ss_init("bautenstand_text", "Aktueller Bautenstand")

TITLE_CHOICES = [
    "Bilder aktueller Bautenstand",
    "Aktuelle Objektbilder (Bestand)",
    "Bestandsbilder - Zustand bei Ankauf",
    "Modernisierung - aktueller Stand",
    "Kernsanierung - aktueller Stand",
    "Projektstatus / Dokumentation",
]

if st.session_state.step == 3:
    card_start("Bilder & Medien", "Uploads werden nicht als Vorschau angezeigt - nur Dateinamen.")

    st.session_state.gallery_title_choice = st.selectbox(
        "Titel für diese Bildstrecke (Bautenstand/Objektbilder)",
        TITLE_CHOICES,
        index=TITLE_CHOICES.index(st.session_state.gallery_title_choice) if st.session_state.gallery_title_choice in TITLE_CHOICES else 0,
     )
    st.session_state.bautenstand_text = st.text_input("Bautenstand (frei editierbar)", value=st.session_state.bautenstand_text)
    card_end()

    card_start("Uploads", "Dateien für Expos und Visualisierungen.")
    upA, upB = st.columns([1.05, 1.0], gap="large")
    with upA:
        deckbild = st.file_uploader("Deckblatt-Bild", ["png", "jpg", "jpeg"], key="deck")
        visu_imgs = st.file_uploader(
            "Visualisierungen (mehrere) - automatische Verteilung",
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
            "Bilder (Bautenstand/Objekt) - bis 8 pro Folie",
            ["png", "jpg", "jpeg"],
            accept_multiple_files=True,
            key="bau",
        )
        floorplans = st.file_uploader(
            "Grundrisse (mehrere) - pro Folie 1",
            ["png", "jpg", "jpeg"],
            accept_multiple_files=True,
            key="fp",
        )
        show_filenames(bauten_imgs or [], "Bilderstrecke")
        show_filenames(floorplans or [], "Grundrisse")
    card_end()

    st.session_state.deckbild = deckbild
    st.session_state.visu_imgs = visu_imgs or []
    st.session_state.flurkarte = flurkarte
    st.session_state.bauten_imgs = bauten_imgs or []
    st.session_state.floorplans = floorplans or []

# ============================================================
# PPTX BUILD - HELPERS
# ============================================================
def compute_crop(src_w: int, src_h: int, target_w: int, target_h: int) -> Tuple[int, int, int, int]:
    if src_w <= 0 or src_h <= 0 or target_w <= 0 or target_h <= 0:
        return (0, 0, max(1, src_w), max(1, src_h))
    src_ratio = src_w / src_h
    target_ratio = target_w / target_h
    if src_ratio > target_ratio:
        new_w = int(round(src_h * target_ratio))
        left = int((src_w - new_w) / 2)
        return (left, 0, left + new_w, src_h)
    new_h = int(round(src_w / target_ratio))
    top = int((src_h - new_h) / 2)
    return (0, top, src_w, top + new_h)

def fit_image_cover(uploaded_or_buf, target_w: int, target_h: int) -> Optional[BytesIO]:
    if not uploaded_or_buf:
        return None
    try:
        if hasattr(uploaded_or_buf, "seek"):
            uploaded_or_buf.seek(0)
        img = PILImage.open(uploaded_or_buf).convert("RGBA")
        crop_box = compute_crop(img.width, img.height, target_w, target_h)
        img = img.crop(crop_box).resize((target_w, target_h), resample=PILImage.LANCZOS)
        buf = BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        return buf
    except Exception:
        return None

def fit_image_contain(uploaded_or_buf, target_w: int, target_h: int) -> Optional[BytesIO]:
    if not uploaded_or_buf:
        return None
    try:
        if hasattr(uploaded_or_buf, "seek"):
            uploaded_or_buf.seek(0)
        img = PILImage.open(uploaded_or_buf).convert("RGBA")
        scale = min(target_w / img.width, target_h / img.height)
        new_w = max(1, int(round(img.width * scale)))
        new_h = max(1, int(round(img.height * scale)))
        resized = img.resize((new_w, new_h), resample=PILImage.LANCZOS)
        canvas = PILImage.new("RGBA", (target_w, target_h), (255, 255, 255, 255))
        x = int((target_w - new_w) / 2)
        y = int((target_h - new_h) / 2)
        canvas.paste(resized, (x, y), resized if resized.mode == "RGBA" else None)
        buf = BytesIO()
        canvas.save(buf, format="PNG")
        buf.seek(0)
        return buf
    except Exception:
        return None

def safe_add_image(slide, img_buf: Optional[BytesIO], x, y, w, h, placeholder_text=None, placeholder_color=RGBColor(110, 110, 110)):
    if not img_buf:
        if placeholder_text:
            add_textbox(slide, x, y, w, h, placeholder_text, size=12, color=placeholder_color, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
        return None
    img_buf.seek(0)
    return slide.shapes.add_picture(img_buf, Inches(x), Inches(y), width=Inches(w), height=Inches(h))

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

def build_project_description_text_kurzeln() -> str:
    rows, totals = build_table_rows_kurzeln()
    grz = safe_div(float(st.session_state.site_coverage_m2 or 0.0), float(st.session_state.site_area_m2 or 0.0)) if float(st.session_state.site_area_m2 or 0.0) else 0.0
    gfz = safe_div(float(st.session_state.gross_floor_area_m2 or 0.0), float(st.session_state.site_area_m2 or 0.0)) if float(st.session_state.site_area_m2 or 0.0) else 0.0

    facts = {
        "Adresse": f"{st.session_state.street_full}, {st.session_state.city} ({st.session_state.district})",
        "Projektart": st.session_state.projektart,
        "BGF gesamt (m²)": float(totals["sum_bgf"] or 0.0),
        "NF gesamt (m²)": float(totals["sum_nf"] or 0.0),
        "NM / Monat (€)": float(totals["sum_nm_month"] or 0.0),
        "NME p.a. (€)": float(totals["sum_nme"] or 0.0),
        "Grundstück (m²)": float(st.session_state.site_area_m2 or 0.0),
        "GRZ": float(grz),
        "GFZ": float(gfz),
        "Positionen": rows[1:-1],
    }

    prompt = (
        "Schreibe einen professionellen, bankfähigen Fließtext (1 Absatz, 95-130 Wörter) "
        "für die Expos-Seite \"Vorhabensbeschreibung / Eckdaten\". "
        "Nutze ausschließlich die Daten. Keine Bulletpoints, keine Sternchen. Erfinde nichts.\n\n"
        f"Daten:\n{facts}\n\n"
        "Hinweis: Wenn Werte 0/leer sind, formuliere neutral ohne Zahlen."
    )
    return sanitize_ai(ai_text(prompt), max_chars=950)

def build_company_about_text_extra(managing_director: str) -> str:
    facts = {
        "Unternehmen": company_name,
        "Sitz": company_zip_city,
        "Register": company_register,
        "Geschäftsführer": managing_director,
        "Website": company_web,
    }
    prompt = (
        "Schreibe einen kurzen, bankfähigen Zusatzabsatz (max. 70-90 Woerter) "
        "zur Unternehmensbeschreibung. Keine Bulletpoints. Keine erfundenen Zahlen. "
        "Neutral, serioes, passend für ein Immobilien-Expos.\n\n"
        f"Daten:\n{facts}"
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

    BG = RGBColor(238, 238, 238)
    PANEL = RGBColor(73, 73, 79)
    RED = RGBColor(224, 48, 48)
    TEXT = RGBColor(35, 35, 35)
    MUTED = RGBColor(95, 95, 95)
    WHITE = RGBColor(255, 255, 255)
    TABLE_HEAD = RGBColor(83, 83, 89)
    TILE = RGBColor(247, 247, 247)
    LINE = RGBColor(188, 188, 188)

    logo_png = build_logo_png()
    org_diagram_buf = load_org_diagram()
    ref_imgs_bufs = load_ref_images()

    deckbild = st.session_state.get("deckbild", None)
    visu_imgs = st.session_state.get("visu_imgs", [])
    flurkarte = st.session_state.get("flurkarte", None)
    floorplans = st.session_state.get("floorplans", [])

    deck_buf = fit_image_cover(deckbild, 3200, 2200) if deckbild else None
    visu_list_uploads = uniq_by_content([u for u in (visu_imgs or []) if u])
    all_visus = visu_list_uploads[:]

    rows_table, totals = build_table_rows_kurzeln()
    sum_bgf = float(totals["sum_bgf"] or 0.0)
    sum_nf = float(totals["sum_nf"] or 0.0)

    lat, lng, _ = resolve_location_for_maps()
    macro_pois = pick_pois_for_macro(lat, lng)
    micro_pois = pick_pois_for_micro(lat, lng)

    def bg(slide):
        set_bg(slide, BG)

    def title_block(slide, title, x=0.82, y=0.52, w=5.4):
        rect(slide, 0.0, 0.56, 0.71, 0.57, fill=RED, line=RED, lw=0)
        add_textbox(slide, x, y, w, 0.58, title, size=17, bold=False, color=TEXT, pad=2)
        line = slide.shapes.add_connector(1, Inches(0.86), Inches(1.15), Inches(2.25), Inches(1.15))
        line.line.color.rgb = RGBColor(60, 60, 60)
        line.line.width = Pt(1.2)

    def fit_or_none(buf, wpx, hpx):
        return fit_image_cover(buf, wpx, hpx) if buf else None

    def add_company_card(slide, x, y, w, h):
        rect(slide, x, y, w, h, fill=PANEL, line=PANEL, lw=0)
        if logo_png:
            add_picture(slide, logo_png, x + 0.55, y + 2.13, 2.10, 0.58)
        add_textbox(slide, x + 0.45, y + 0.35, w - 0.9, 0.85, st.session_state.projektart or "", size=16, bold=False, color=WHITE, align=PP_ALIGN.CENTER, pad=0)
        addr_lines = [t for t in [st.session_state.city, st.session_state.street_full] if t]
        add_textbox(slide, x + 0.45, y + 1.18, w - 0.9, 0.95, "\n".join(addr_lines), size=11.3, bold=False, color=WHITE, align=PP_ALIGN.CENTER, pad=0)
        company_text = "Cosimo Investment Group GmbH\nStapeltor 8 - 47051 Duisburg\n\nTel +49 203 929600\nwww.cosimo-group.de\ninfo@cosimo-group.de"
        add_textbox(slide, x + 0.45, y + 2.82, w - 0.9, 1.18, company_text, size=6.3, bold=False, color=RGBColor(224,224,224), align=PP_ALIGN.CENTER, pad=0)

    def add_marker_list(slide, x, y, w, items, number_style='plain'):
        row_h = 0.30
        for i, item in enumerate(items[:6], start=1):
            yy = y + (i - 1) * row_h
            if number_style == 'circle':
                circ = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(yy+0.01), Inches(0.16), Inches(0.16))
                circ.fill.solid(); circ.fill.fore_color.rgb = RED; circ.line.fill.background()
                add_textbox(slide, x-0.01, yy-0.005, 0.18, 0.18, str(i), size=7.2, bold=True, color=WHITE, align=PP_ALIGN.CENTER, pad=0)
                tx = x + 0.22
            else:
                add_textbox(slide, x, yy-0.01, 0.18, 0.18, f"{i}", size=8.2, bold=True, color=RED, align=PP_ALIGN.CENTER, pad=0)
                tx = x + 0.16
            add_textbox(slide, tx, yy-0.02, w - 1.0, 0.20, item.get('name','-'), size=8.0, color=TEXT, pad=0)
            add_textbox(slide, x + w - 0.78, yy-0.02, 0.72, 0.20, dist_fmt(item.get('distance_m')), size=8.0, color=TEXT, align=PP_ALIGN.RIGHT, pad=0)

    # Slide 1
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s1)
    safe_add_image(s1, deck_buf, 0.0, 0.0, 9.14, 7.5, placeholder_text="Kein Bild vorhanden.", placeholder_color=MUTED)
    add_company_card(s1, 9.14, 0.0, 4.19, 7.5)

    # Slide 2
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s2)
    title_block(s2, "Vorhabensbeschreibung")
    add_text_autofit(s2, 0.84, 1.55, 5.80, 2.20, build_project_description_text_kurzeln(), start_size=8.6, min_size=6.8, color=TEXT, align=PP_ALIGN.JUSTIFY)
    add_table(s2, 0.82, 5.26, 5.84, 1.66, rows_table, header_fill=TABLE_HEAD, header_text=WHITE, zebra_a=WHITE, zebra_b=RGBColor(244,244,244), text_color=TEXT, border_hex="BFBFBF")
    right_x, right_w = 6.70, 6.14
    right_top_y, right_h = 1.46, 2.98
    site_img = fit_or_none(flurkarte or (all_visus[0] if all_visus else None), 2400, 1400)
    safe_add_image(s2, site_img, right_x, right_top_y, right_w, right_h, placeholder_text="Kein Bild vorhanden.", placeholder_color=MUTED)
    second_img = fit_or_none((all_visus[0] if all_visus else deckbild), 2400, 1200)
    safe_add_image(s2, second_img, right_x, 4.85, right_w, 1.92, placeholder_text="Kein Bild vorhanden.", placeholder_color=MUTED)

    # Slide 3 Makro
    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s3)
    title_block(s3, "Makrolage")
    macro_prompt = (
        f"Erstelle einen bankentauglichen Zusatztext zur Makrolage (120-170 Wörter) für {st.session_state.street_full}, {st.session_state.city}. "
        f"Fokus: Einbindung in Stadt/Region, überregionale Anbindung, wirtschaftliche Relevanz und Nachfrage. Keine erfundenen Zahlen."
    )
    macro_text = sanitize_ai(ai_text(macro_prompt), max_chars=1600)
    add_text_autofit(s3, 0.80, 1.36, 5.86, 4.96, macro_text, start_size=8.2, min_size=6.8, color=TEXT, align=PP_ALIGN.JUSTIFY)
    add_textbox(s3, 1.04, 6.36, 1.40, 0.24, "Projektstandorte", size=8.0, bold=True, color=TEXT, pad=0)
    add_marker_list(s3, 0.90, 6.58, 5.90, macro_pois[:2], number_style='circle')
    size_macro = "1200x900"
    macro_map = try_build_map_with_fallback(lat, lng, zoom=int(st.session_state.macro_zoom), pois=macro_pois[:2], show_distances=bool(st.session_state.macro_show_markers), size=size_macro, scale=2)
    safe_add_image(s3, fit_image_cover(macro_map, 2400, 1800), 7.05, 1.55, 5.79, 5.25, placeholder_text="Karte nicht verfügbar.", placeholder_color=MUTED)

    # Slide 4 Mikro
    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s4)
    title_block(s4, "Mikrolage")
    micro_prompt = (
        f"Erstelle einen bankentauglichen Zusatztext zur Mikrolage (120-170 Wörter) für {st.session_state.street_full}, {st.session_state.city} ({st.session_state.district}). "
        f"Fokus: Nahversorgung, ÖPNV, Standortqualität und Wohn- bzw. Nutzungsqualität. Keine erfundenen Zahlen."
    )
    micro_text = sanitize_ai(ai_text(micro_prompt), max_chars=1600)
    micro_map = try_build_map_with_fallback(lat, lng, zoom=int(st.session_state.micro_zoom), pois=micro_pois, show_distances=bool(st.session_state.micro_show_markers), size="1200x900", scale=2)
    safe_add_image(s4, fit_image_cover(micro_map, 2400, 1700), 0.79, 2.07, 5.39, 3.92, placeholder_text="Karte nicht verfügbar.", placeholder_color=MUTED)
    add_text_autofit(s4, 6.33, 1.49, 6.10, 5.25, micro_text, start_size=8.6, min_size=7.0, color=TEXT, align=PP_ALIGN.JUSTIFY)

    # Slide 5 Standortentfernungen
    s5 = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s5)
    title_block(s5, "Mikrolage - Standortentfernungen", w=6.8)
    list_x, list_y = 0.82, 1.56
    # grouped text like template
    add_textbox(s5, list_x, list_y, 1.60, 0.20, "Projektstandort", size=8.0, bold=True, color=TEXT, pad=0)
    add_textbox(s5, list_x+0.22, list_y+0.34, 4.90, 0.20, "ÖPNV", size=8.0, bold=True, color=TEXT, pad=0)
    add_marker_list(s5, list_x+0.04, list_y+0.60, 5.20, micro_pois[:2], number_style='circle')
    add_textbox(s5, list_x+0.22, list_y+1.30, 4.90, 0.20, "Nahversorgung", size=8.0, bold=True, color=TEXT, pad=0)
    add_marker_list(s5, list_x+0.04, list_y+1.56, 5.20, micro_pois[2:3], number_style='circle')
    add_textbox(s5, list_x+0.22, list_y+2.12, 4.90, 0.20, "Highlights", size=8.0, bold=True, color=TEXT, pad=0)
    add_marker_list(s5, list_x+0.04, list_y+2.38, 5.20, micro_pois[3:5], number_style='circle')
    micro_map2 = try_build_map_with_fallback(lat, lng, zoom=int(st.session_state.micro_zoom), pois=micro_pois, show_distances=True, size="1400x1000", scale=2)
    safe_add_image(s5, fit_image_cover(micro_map2, 2600, 1900), 6.19, 1.87, 6.74, 4.93, placeholder_text="Karte nicht verfügbar.", placeholder_color=MUTED)

    # Slide 6 Luftperspektiven
    s6 = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s6)
    title_block(s6, "Luftperspektiven")
    left_img = fit_or_none(deckbild or (all_visus[0] if all_visus else None), 2400, 1600)
    right_img = fit_or_none(flurkarte or (all_visus[1] if len(all_visus) > 1 else all_visus[0] if all_visus else None), 2400, 1600)
    safe_add_image(s6, left_img, 0.86, 2.29, 5.96, 3.73, placeholder_text="Kein Bild vorhanden.", placeholder_color=MUTED)
    safe_add_image(s6, right_img, 7.06, 2.29, 5.77, 3.73, placeholder_text="Kein Bild vorhanden.", placeholder_color=MUTED)

    # Slide 7 Unternehmensstruktur
    s7 = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s7)
    title_block(s7, "Unternehmensstruktur")
    org_left_text_de = (
        "Die Cosimo Investment Group GmbH ist ein inhabergeführtes Familienunternehmen mit Sitz in Duisburg und seit 1995 im deutschen Immobilienmarkt tätig. "
        "Hauptgesellschafter und Geschäftsführer ist Herr Dipl.-Ing. Oral Coskun.\n\n"
        "Der Schwerpunkt liegt im Ankauf, der Planung, Projektentwicklung, baulichen Umsetzung sowie der mittel- bis langfristigen Bestandshaltung von Wohn- und Gewerbeimmobilien. "
        "Ergänzend erfolgt der Verkauf ausgewählter Projekte nach Fertigstellung.\n\n"
        "Wesentliche Wertschöpfungsstufen werden gruppenintern abgedeckt - von der Projektentwicklung und Ingenieurleistung über die Bauausführung bis hin zum Asset- und Property-Management."
    )
    org_text_extra = build_company_about_text_extra("Geschäftsführer: Dipl.-Ing. Oral Coskun")
    add_text_autofit(s7, 0.53, 1.25, 7.95, 3.99, (org_left_text_de + "\n\n" + org_text_extra).strip(), start_size=8.0, min_size=6.4, color=TEXT, align=PP_ALIGN.JUSTIFY)
    if org_diagram_buf:
        rect(s7, 8.85, 1.24, 3.95, 3.95, fill=WHITE, line=RGBColor(160,160,160), lw=1)
        safe_add_image(s7, fit_image_contain(org_diagram_buf, 2600, 1800), 8.93, 1.30, 3.80, 3.80)
    else:
        rect(s7, 8.85, 1.24, 3.95, 3.95, fill=WHITE, line=RGBColor(160,160,160), lw=1)
        add_textbox(s7, 9.10, 2.90, 3.40, 0.40, "Organigramm fehlt in assets/organigramm.*", size=10, color=MUTED, align=PP_ALIGN.CENTER)
    refs = ref_imgs_bufs[:4]
    while len(refs) < 4:
        fallback = all_visus[len(refs)] if len(all_visus) > len(refs) else (deckbild if len(refs)==0 else None)
        refs.append(fit_or_none(fallback, 1200, 800) if fallback else None)
    xs = [0.64, 3.91, 7.21, 10.42]
    labels = ["München", "Düsseldorf", "Berlin", "Düsseldorf"]
    for i, x in enumerate(xs):
        rect(s7, x, 5.67, 2.45 if i==0 else (2.56 if i==1 else (2.49 if i==2 else 2.38)), 1.66 if i==0 else (1.65 if i==1 else 1.67), fill=WHITE, line=RGBColor(170,170,170), lw=1)
        add_textbox(s7, x+0.02, 5.38, 1.10, 0.24, labels[i], size=7.4, color=RED, pad=0)
        w = 2.45 if i==0 else (2.56 if i==1 else (2.49 if i==2 else 2.38))
        h = 1.66 if i==0 else (1.65 if i==1 else 1.67)
        safe_add_image(s7, fit_or_none(refs[i], 1200, 800) if refs[i] else None, x, 5.67, w, h, placeholder_text="", placeholder_color=MUTED)

    out = BytesIO()
    prs.save(out)
    out.seek(0)
    fname = f"Expose_{sanitize_filename(st.session_state.street_full)}.pptx"
    return out, fname

# ============================================================
# Step 4 - Export
# ============================================================
if st.session_state.step == 4:
    card_start("Export", "Erstellt die PowerPoint und bietet sie direkt als Download an.")
    cL, cR = st.columns([1.2, 1.0], gap="large")
    with cL:
        if st.button(" PowerPoint erstellen", use_container_width=True):
            prog = st.progress(0, text="Export wird vorbereitet ...")
            try:
                prog.progress(20, text="Daten werden geprüft ...")
                time.sleep(0.05)

                prog.progress(45, text="Inhalte werden aufgebaut ...")
                time.sleep(0.05)

                prog.progress(65, text="Karten werden vorbereitet ...")
                time.sleep(0.05)

                prog.progress(85, text="PowerPoint wird erstellt ...")

                pptx_bytes, fname = build_pptx()

                prog.progress(100, text="Fertig ")
                st.success("PowerPoint erstellt.")
                st.download_button(
                    " Expos (PPTX) herunterladen",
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
