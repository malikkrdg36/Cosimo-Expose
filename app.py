# ============================================================
# COSIMO LOGIN GATE — SINGLE USER / PRODUCTIVE
# ============================================================
import streamlit as st
import time
import os
import base64

# ✅ Page Config (NUR EINMAL) — WIDE, damit links/rechts weniger “Luft” ist
st.set_page_config(
    page_title="Cosimo Exposé Studio",
    page_icon="🟥",
    layout="wide",
    initial_sidebar_state="collapsed",
)

LOGIN_USER = "cosimo"
LOGIN_PASS = "cs"

if "cosimo_logged_in" not in st.session_state:
    st.session_state.cosimo_logged_in = False
if "cosimo_failed" not in st.session_state:
    st.session_state.cosimo_failed = 0
if "cosimo_lock_until" not in st.session_state:
    st.session_state.cosimo_lock_until = 0.0


def _login_logo_b64() -> str:
    assets_dir = os.path.join(os.path.dirname(__file__), "assets") if "__file__" in globals() else "assets"
    for ext in ("png", "jpg", "jpeg"):
        p = os.path.join(assets_dir, f"logo.{ext}")
        if os.path.exists(p):
            with open(p, "rb") as f:
                b = base64.b64encode(f.read()).decode("utf-8")
            mime = "image/png" if ext == "png" else "image/jpeg"
            return f"data:{mime};base64,{b}"
    return ""


def cosimo_login():
    # ✅ schöner + professioneller Login mit Logo + Titel
    logo_src = _login_logo_b64()

    st.markdown(
        """
        <style>
        section[data-testid="stSidebar"] {display:none !important;}
        div[data-testid="collapsedControl"] {display:none !important;}

        .stApp{
            background: radial-gradient(1200px 600px at 20% 10%, #F7F7F7 0%, #EDEDED 45%, #E6E6E6 100%);
        }

        /* Weniger Außenabstand auch auf Login */
        .block-container{
            padding-top: 0.60rem !important;
            padding-bottom: 1.10rem !important;
            padding-left: 0.60rem !important;
            padding-right: 0.60rem !important;
            max-width: 1320px !important;
        }

        .login-card{
            max-width:460px;
            margin:92px auto;
            padding:34px 34px 28px 34px;
            border-radius:20px;
            background: linear-gradient(180deg,#FFFFFF 0%, #F5F5F5 100%);
            box-shadow: 0 22px 70px rgba(0,0,0,.13);
            border: 1px solid rgba(0,0,0,.06);
            text-align:center;
            position:relative;
            overflow:hidden;
        }
        .login-accent{
            position:absolute; left:0; top:0; right:0; height:6px;
            background:#E00518;
        }
        .login-logo{
            width:140px;
            height:auto;
            display:block;
            margin:10px auto 8px auto;
            filter: drop-shadow(0 10px 25px rgba(0,0,0,.10));
        }
        .login-title{
            color:#111;
            font-size:22px;
            font-weight:950;
            letter-spacing:-0.02em;
            margin:6px 0 4px 0;
        }
        .login-sub{
            color:rgba(0,0,0,.58);
            font-size:13px;
            margin-bottom:18px;
        }
        .login-badge{
            display:inline-flex;
            align-items:center;
            gap:8px;
            padding:8px 12px;
            border-radius:999px;
            background: rgba(224,5,24,0.08);
            border: 1px solid rgba(224,5,24,0.22);
            color:#111;
            font-weight:850;
            font-size:12px;
            margin-bottom:18px;
        }
        .login-dot{
            width:10px; height:10px; border-radius:999px; background:#E00518;
            box-shadow:0 0 0 4px rgba(224,5,24,0.12);
        }

        .stTextInput label {color:#111 !important; font-weight:850 !important;}
        .stTextInput input{
            border-radius:14px !important;
            background:#FFFFFF !important;
            border: 1px solid rgba(0,0,0,.12) !important;
            font-weight:700;
            color:#111 !important;
        }
        .stTextInput input:focus{
            outline:none !important;
            border:1px solid rgba(224,5,24,.70) !important;
            box-shadow:0 0 0 4px rgba(224,5,24,.14) !important;
        }

        .stButton button{
            border-radius:14px !important;
            background:#E00518 !important;
            color:white !important;
            font-weight:950 !important;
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

    st.markdown("<div class='login-card'><div class='login-accent'></div>", unsafe_allow_html=True)

    if logo_src:
        st.markdown(f"<img class='login-logo' src='{logo_src}' />", unsafe_allow_html=True)

    st.markdown("<div class='login-title'>Exposé Herstellung</div>", unsafe_allow_html=True)
    st.markdown("<div class='login-sub'>Cosimo Exposé Studio · Geschützter Zugang</div>", unsafe_allow_html=True)
    st.markdown("<div class='login-badge'><span class='login-dot'></span><span>Nur für eingeladene Nutzer</span></div>", unsafe_allow_html=True)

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
# app.py — Cosimo Exposé Studio (DEUTSCH) + PPTX Generator (GOOGLE-ONLY)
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
# ✅ LOCALHOST UI — CLEAN (nur Deutsch) — kompakter (weniger Rand)
# ============================================================
UI_BG = "#F2F2F2"
UI_CARD = "#FFFFFF"
UI_CARD_2 = "#F7F7F7"
UI_LINE = "rgba(0,0,0,0.08)"
UI_TEXT = "#111111"
UI_MUTED = "rgba(0,0,0,0.58)"
UI_ACC = "#E00518"
UI_HEAD = "#E7E7E7"  # Titelbereich 1 Nummer dunkler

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

      /* ✅ Noch weniger Außenabstand => mehr Platz */
      .block-container {{
        padding-top: 0.70rem !important;
        padding-bottom: 1.35rem !important;
        padding-left: 0.55rem !important;
        padding-right: 0.55rem !important;
        max-width: 1320px !important;
      }}

      .cos-shell {{
        border: 1px solid {UI_LINE};
        border-radius: 18px;
        background: linear-gradient(180deg, {UI_CARD} 0%, {UI_CARD_2} 100%);
        box-shadow: 0 18px 60px rgba(0,0,0,0.10);
        padding: 14px 14px;
      }}
      .cos-header {{
        display:flex; align-items:center; justify-content:space-between; gap:16px;
        padding: 12px 12px;
        border-radius: 14px;
        background: {UI_HEAD};
        border: 1px solid {UI_LINE};
      }}
      .cos-title {{
        font-size: 22px; font-weight: 900; letter-spacing: -0.02em; margin:0; color:{UI_TEXT};
      }}
      .cos-sub {{
        margin-top: 4px; color: rgba(0,0,0,0.62); font-size: 13px;
      }}

      .stepbar {{
        display:flex; gap:10px; flex-wrap:wrap; margin-top: 14px; margin-bottom: 10px;
      }}
      .stepchip {{
        display:inline-flex; align-items:center; gap:10px;
        padding: 10px 12px;
        border-radius: 999px;
        border: 1px solid {UI_LINE};
        background: rgba(255,255,255,0.92);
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
# ✅ PPTX COLORS (Deutsch / professionell)
# ============================================================
ACC_RED = RGBColor(224, 5, 24)                 # #E00518 (Linie)
TABLE_GREY = RGBColor(158, 157, 158)           # #9e9d9e (Tabellenkopf)

BG_LIGHT = RGBColor(245, 245, 245)
HEADER_BG_DARK = RGBColor(235, 235, 235)       # Titelbereich 1 Nummer dunkler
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
        return "—"
    if meters < 1000:
        return f"{int(round(meters))}{NBSP}m"
    km = meters / 1000.0
    return f"{km:.1f}".replace(".", ",") + f"{NBSP}km"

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
# GOOGLE MAPS HELPERS (Deutsch)
# ============================================================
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

def _make_map_placeholder_png(text: str, w: int = 1280, h: int = 720) -> BytesIO:
    img = PILImage.new("RGBA", (w, h), (236, 236, 236, 255))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 42)
    except Exception:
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
    """
    ✅ Zielscheibe (Standort) wird IMMER gezeichnet.
    ✅ Distanzpunkte/Nummern nur, wenn show_poi_badges=True.
    ✅ Nummern deutlich größer + besserer Kontrast (Makro/Mikro)
    """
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

    # ✅ größere Schrift (besser sichtbar)
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 64)
    except Exception:
        try:
            font = ImageFont.truetype("Arial.ttf", 64)
        except Exception:
            font = ImageFont.load_default()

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

    # POI-Badges (1–6) — größer
    badge_r = 34
    for i, p in enumerate((pois or [])[:6], start=1):
        plat, plng = p.get("lat"), p.get("lng")
        if plat is None or plng is None:
            continue
        x, y = world_to_img(plat, plng)

        # weißer Halo
        draw.ellipse((x - (badge_r + 12), y - (badge_r + 12), x + (badge_r + 12), y + (badge_r + 12)), fill=(255, 255, 255, 235))
        # roter Kreis
        draw.ellipse((x - badge_r, y - badge_r, x + badge_r, y + badge_r), fill=RED)

        txt = str(i)
        bbox = draw.textbbox((0, 0), txt, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

        # Outline/Shadow für maximale Lesbarkeit
        draw.text((x - tw / 2 + 2, y - th / 2 + 2), txt, fill=(0, 0, 0, 140), font=font)
        draw.text((x - tw / 2 - 1, y - th / 2 - 1), txt, fill=(0, 0, 0, 90), font=font)
        draw.text((x - tw / 2, y - th / 2), txt, fill=(255, 255, 255, 255), font=font)

    out = BytesIO()
    img.save(out, format="PNG")
    out.seek(0)
    return out

def try_build_map_with_fallback(lat: float, lng: float, zoom: int, pois: List[Dict], show_distances: bool) -> BytesIO:
    """
    ✅ Wenn show_distances=False: trotzdem Zielscheibe (Standort) anzeigen.
    """
    try:
        base = gmaps_static_image(center=f"{lat},{lng}", zoom=zoom, maptype="hybrid")
        return overlay_markers_on_static_map(
            base, lat, lng, zoom, pois,
            show_poi_badges=bool(show_distances),
            project_color=(224, 5, 24, 255),
        )
    except Exception as e:
        msg = str(e)
        if "403" in msg:
            msg = "Google Maps: 403 (Billing/Restriktionen/Key)"
        elif "400" in msg:
            msg = "Google Maps: 400 (Parameter/Size/Zoom)"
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
        rgb = None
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
    header_fill=TABLE_GREY, header_text=RGBColor(255, 255, 255),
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
            is_total = (rows[r][0] == "Summe") if r < len(rows) else False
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
                            "Keine Standorte gefunden",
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

        add_text_autofit_compact(slide, inner_x + 0.075, cy + 0.01, name_col_w - 0.11, top_h - 0.02,
                                 name, start_size=9.0, min_size=6.8, color=TEXT, bold=True, align=PP_ALIGN.LEFT)
        add_text_autofit_compact(slide, inner_x + 0.075 + name_col_w, cy + 0.01, dist_col_w - 0.12, top_h - 0.02,
                                 d, start_size=8.8, min_size=6.8, color=TEXT, bold=False, align=PP_ALIGN.RIGHT)
        add_text_autofit_compact(slide, inner_x + 0.075, cy + top_h, inner_w - 0.15, bot_h,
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
        """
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

# Step chips row + buttons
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
# Step 1 — Adresse & Basis + Karten-Zoom + Marker-Schalter (Makro/Mikro)
# ============================================================
def ss_init(key, value):
    if key not in st.session_state:
        st.session_state[key] = value

ss_init("expose_type", "Bank")
ss_init("street_name", "Babelsberger Straße")
ss_init("house_no", "30/32")
ss_init("city", "Potsdam")
ss_init("district", "Stadtmitte")
ss_init("projektart", "Neubau Hotel und Apartments")
ss_init("show_house_on", ["Deckblatt", "Eckdaten", "Makro", "Mikro", "Flurkarte", "Visualisierungen", "Grundriss"])

ss_init("macro_zoom", 9)
ss_init("micro_zoom", 17)

ss_init("macro_show_markers", True)
ss_init("micro_show_markers", True)

if st.session_state.step == 1:
    st.markdown("<div class='h2'>1) Adresse & Basis</div>", unsafe_allow_html=True)

    topA, topB = st.columns([1, 1], gap="large")
    with topA:
        st.session_state.expose_type = st.selectbox("Exposé-Typ", ["Intern", "Bank"], index=0 if st.session_state.expose_type == "Intern" else 1)
    with topB:
        st.caption("")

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

    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown("<div class='h2'>Karten-Einstellung</div>", unsafe_allow_html=True)
    st.markdown("<div class='small-muted'>Zoom + optional Distanzpunkte. Zielscheibe (Standort) wird immer angezeigt.</div>", unsafe_allow_html=True)

    z1, z2 = st.columns([1, 1], gap="large")
    with z1:
        st.session_state.macro_zoom = st.slider("Makrolage: Zoom (weiter weg = kleinere Zahl)", min_value=4, max_value=16, value=int(st.session_state.macro_zoom))
    with z2:
        st.session_state.micro_zoom = st.slider("Mikrolage: Zoom (näher dran = größere Zahl)", min_value=14, max_value=20, value=int(st.session_state.micro_zoom))

    c1, c2 = st.columns([1, 1], gap="large")
    with c1:
        st.session_state.macro_show_markers = st.checkbox("Makrolage: Distanzen anzeigen (1–6)", value=bool(st.session_state.macro_show_markers))
    with c2:
        st.session_state.micro_show_markers = st.checkbox("Mikrolage: Distanzen anzeigen (1–6)", value=bool(st.session_state.micro_show_markers))

    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown("<div class='h2'>Karten-Vorschau</div>", unsafe_allow_html=True)
    st.markdown("<div class='small-muted'>Vorschau entspricht der PowerPoint (Hybrid-Karte).</div>", unsafe_allow_html=True)

    try:
        lat, lng, _ = geocode(full_address_for_maps(st.session_state.street_name, st.session_state.house_no, st.session_state.city))
        macro_pois = pick_pois_for_macro(lat, lng)
        micro_pois = pick_pois_for_micro(lat, lng)

        pL, pR = st.columns([1, 1], gap="large")
        with pL:
            st.markdown("<div class='small-muted'><b>Makrolage</b></div>", unsafe_allow_html=True)
            m = try_build_map_with_fallback(lat, lng, zoom=int(st.session_state.macro_zoom), pois=macro_pois, show_distances=bool(st.session_state.macro_show_markers))
            st.image(m, use_container_width=True)
        with pR:
            st.markdown("<div class='small-muted'><b>Mikrolage</b></div>", unsafe_allow_html=True)
            mi = try_build_map_with_fallback(lat, lng, zoom=int(st.session_state.micro_zoom), pois=micro_pois, show_distances=bool(st.session_state.micro_show_markers))
            st.image(mi, use_container_width=True)
    except Exception as e:
        st.error(f"Karten-Vorschau nicht möglich: {e}")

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
    hdr = ["Nutzung", "BGF (m²)", "NF (m²)", "Einheiten", "NM / Monat", "NM / Einheit", "NM / m²", "NME p.a."]
    out = []
    for htxt in hdr:
        htxt = (htxt or "")
        htxt = htxt.replace(" (m²)", f"{NBSP}(m²)")
        htxt = htxt.replace(" / m²", f"{NBSP}/{NBSP}m²")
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

    def add_row(label, bgf, nf, units, nm_month, nm_unit, nm_m2, nme_pa):
        rows.append([
            label,
            area(bgf, 0) if bgf else "—",
            area(nf, 0) if nf else "—",
            str(units) if units else "—",
            euro(nm_month, 0) if nm_month else "—",
            euro(nm_unit, 0) if nm_unit else "—",
            euro(nm_m2, 2) if nm_m2 else "—",
            euro(nme_pa, 0) if nme_pa else "—",
        ])

    if st.session_state.use_hotel:
        nm_month = float(st.session_state.hotel_units) * float(st.session_state.hotel_rent_per) if st.session_state.hotel_units and st.session_state.hotel_rent_per else 0.0
        nme_pa = nme_from_units(st.session_state.hotel_units, st.session_state.hotel_rent_per)
        nm_per_unit = float(st.session_state.hotel_rent_per) if st.session_state.hotel_rent_per else 0.0
        nm_per_m2 = safe_div(nm_month, float(st.session_state.hotel_nf)) if st.session_state.hotel_nf else 0.0
        label = "Hotel" + ("*" if st.session_state.note_hotel_rented else "")
        add_row(label, st.session_state.hotel_bgf, st.session_state.hotel_nf, st.session_state.hotel_units, nm_month, nm_per_unit, nm_per_m2, nme_pa)

    if st.session_state.use_serviced:
        nm_month = float(st.session_state.serv_units) * float(st.session_state.serv_rent_per) if st.session_state.serv_units and st.session_state.serv_rent_per else 0.0
        nme_pa = nme_from_units(st.session_state.serv_units, st.session_state.serv_rent_per)
        nm_per_unit = float(st.session_state.serv_rent_per) if st.session_state.serv_rent_per else 0.0
        nm_per_m2 = safe_div(nm_month, float(st.session_state.serv_nf)) if st.session_state.serv_nf else 0.0
        label = "Serviced Apartments" + ("*" if st.session_state.note_serv_rented else "")
        add_row(label, st.session_state.serv_bgf, st.session_state.serv_nf, st.session_state.serv_units, nm_month, nm_per_unit, nm_per_m2, nme_pa)

    if st.session_state.use_eg_gewerbe:
        nm_month = float(st.session_state.eg_nf) * float(st.session_state.eg_rent_per_m2) if st.session_state.eg_nf and st.session_state.eg_rent_per_m2 else 0.0
        nme_pa = nme_from_area(st.session_state.eg_nf, st.session_state.eg_rent_per_m2)
        nm_per_unit = safe_div(nm_month, float(st.session_state.eg_units)) if st.session_state.eg_units else 0.0
        nm_per_m2 = float(st.session_state.eg_rent_per_m2) if st.session_state.eg_rent_per_m2 else 0.0
        label = "Gewerbe" + ("**" if st.session_state.note_eg_in_letting else "")
        add_row(label, st.session_state.eg_bgf, st.session_state.eg_nf, st.session_state.eg_units, nm_month, nm_per_unit, nm_per_m2, nme_pa)

    if st.session_state.use_tg:
        def add_parking_row(name: str, spots: int):
            nm_month = float(spots) * float(st.session_state.tg_rent_per) if spots and st.session_state.tg_rent_per else 0.0
            nme_pa = nme_from_parking(spots, st.session_state.tg_rent_per)
            rows.append([f"Stellplätze ({name})", "—", "—",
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
        "Summe",
        area(sum_bgf, 0) if sum_bgf else "—",
        area(sum_nf, 0) if sum_nf else "—",
        "",
        euro(total_month, 0) if total_month else "—",
        "",
        euro(nm_per_m2_total, 2) if nm_per_m2_total else "—",
        euro(total_year, 0) if total_year else "—",
    ])

    if (st.session_state.note_hotel_rented and st.session_state.use_hotel) or (st.session_state.note_serv_rented and st.session_state.use_serviced):
        foot.append("* vermietet")
    if st.session_state.note_eg_in_letting and st.session_state.use_eg_gewerbe:
        foot.append("** derzeit in Vermietung")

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
# Step 3 — Uploads (✅ keine Bildvorschau, nur Dateinamen)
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

ss_init("deckbild", None)
ss_init("visu_imgs", [])
ss_init("flurkarte", None)
ss_init("bauten_imgs", [])
ss_init("floorplans", [])

if st.session_state.step == 3:
    st.markdown("<div class='h2'>3) Bilder Upload</div>", unsafe_allow_html=True)
    st.markdown("<div class='small-muted'>Uploads werden nicht als Vorschau angezeigt – nur Dateinamen (sauberer Workflow).</div>", unsafe_allow_html=True)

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
            "Bautenstand (bis 8 pro Folie)",
            ["png", "jpg", "jpeg"],
            accept_multiple_files=True,
            key="bau",
        )
        floorplans = st.file_uploader(
            "Grundrisse (mehrere) – pro Folie 1",
            ["png", "jpg", "jpeg"],
            accept_multiple_files=True,
            key="fp",
        )
        show_filenames(bauten_imgs or [], "Bautenstand")
        show_filenames(floorplans or [], "Grundrisse")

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
        "EG Nutzfläche (m²)": float(eg_nf) if use_eg_gewerbe else 0.0,
        "BGF gesamt (m²)": float((hotel_bgf if use_hotel else 0) + (serv_bgf if use_serviced else 0) + (eg_bgf if use_eg_gewerbe else 0)),
        "NF gesamt (m²)": float((hotel_nf if use_hotel else 0) + (serv_nf if use_serviced else 0) + (eg_nf if use_eg_gewerbe else 0)),
    }
    prompt = (
        "Schreibe einen professionellen, bankfähigen Fließtext (1 kurzer Absatz, max. 95–120 Wörter) "
        "für die Exposé-Seite „Vorhabensbeschreibung / Eckdaten“. "
        "Nutze ausschließlich die Daten. Erfinde nichts. Keine Bulletpoints, keine Sternchen.\n\n"
        f"Daten:\n{facts}\n\n"
        "Hinweis: Falls Werte fehlen/0 sind, formuliere neutral ohne Zahlen."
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
    prompt = (
        "Schreibe einen kurzen, bankfähigen Zusatzabsatz (max. 70–90 Wörter) "
        "zur Unternehmensbeschreibung. Keine Bulletpoints. Keine erfundenen Zahlen. "
        "Neutral, seriös, passend für ein Immobilien-Exposé.\n\n"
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

    BG = PALETTE["BG"]
    HEADBG = PALETTE["HEADER_BG"]
    LINEC = PALETTE["LINE"]
    ACC = PALETTE["ACC"]
    GREY = PALETTE["GREY"]
    SOFT = PALETTE["SOFT"]
    TEXT = PALETTE["TEXT_DARK"]
    TILE = PALETTE["TILE"]

    logo_png = build_logo_png()

    nowb = datetime.now(ZoneInfo("Europe/Berlin"))
    stand_val = nowb.strftime("%d.%m.%Y")

    # ✅ Noch weniger Seitenabstand (mehr Platz auf allen Seiten)
    TOP_H = 1.05
    CONTENT_X = 0.35
    RIGHT_MARGIN = 0.35
    CONTENT_W = W - CONTENT_X - RIGHT_MARGIN

    def header2(slide, title_txt: str, subtitle_txt: str = ""):
        set_bg(slide, BG)
        rect(slide, 0, 0, W, TOP_H, fill=HEADBG, line=LINEC, lw=1)
        rect(slide, 0, TOP_H - 0.06, W, 0.06, fill=ACC, line=ACC, lw=0)

        logo_w, logo_h = 2.00, 0.70
        logo_x = W - RIGHT_MARGIN - logo_w
        title_w = max(6.0, (logo_x - CONTENT_X - 0.22))

        add_textbox(slide, CONTENT_X, 0.18, title_w, 0.52, title_txt, size=21.0, bold=True, color=TEXT)
        if subtitle_txt:
            add_textbox(slide, CONTENT_X, 0.70, title_w, 0.30, subtitle_txt, size=11.0, color=GREY)

        add_logo(slide, logo_png, slide_w=W, x_override=logo_x, y_override=0.22, w_override=logo_w, h_override=logo_h)

    def header_last(slide, title_txt: str, subtitle_txt: str = ""):
        header2(slide, title_txt, subtitle_txt)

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

    def company_businesscard_overlay(slide, x, y, w, h, lines: List[str], show_title: bool = True):
        card = rect(slide, x, y, w, h, fill=TILE, line=LINEC, lw=1)
        _set_shape_fill_transparency(card, alpha=0.12)
        rect(slide, x, y, 0.08, h, fill=ACC, line=ACC, lw=0)

        if show_title:
            add_textbox(slide, x + 0.16, y + 0.14, w - 0.26, 0.28, "Unternehmen", size=11.0, bold=True, color=TEXT)
            add_text_autofit(slide, x + 0.16, y + 0.44, w - 0.26, h - 0.56, "\n".join(lines), start_size=11.0, min_size=8.2, color=TEXT, align=PP_ALIGN.LEFT)
        else:
            add_text_autofit(slide, x + 0.16, y + 0.14, w - 0.26, h - 0.26, "\n".join(lines), start_size=11.0, min_size=8.2, color=TEXT, align=PP_ALIGN.LEFT)

    # buffers from session
    deckbild = st.session_state.get("deckbild", None)
    visu_imgs = st.session_state.get("visu_imgs", [])
    flurkarte = st.session_state.get("flurkarte", None)
    bauten_imgs = st.session_state.get("bauten_imgs", [])
    floorplans = st.session_state.get("floorplans", [])

    deck_buf = image_fill_box_no_round(deckbild, 3200, 2100) if deckbild else None
    visu_list_uploads = uniq_by_content([u for u in (visu_imgs or []) if u])
    all_visus = visu_list_uploads[:]

    managing_director = "Geschäftsführer: Dipl.-Ing. Oral Coskun"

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
    # Slide 1 — Deckblatt
    # ========================================================
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    header2(s1, st.session_state.projektart, f"{st.session_state.city}")

    rect(s1, CONTENT_X, 1.25, CONTENT_W, 6.00, fill=SOFT, line=LINEC, lw=1)
    add_picture(s1, deck_buf, CONTENT_X + 0.10, 1.35, CONTENT_W - 0.20, 5.80,
                placeholder_text="Kein Bild vorhanden.", placeholder_color=GREY)

    info_w, info_h = 5.20, 1.18
    info_x, info_y = CONTENT_X + 0.25, 5.90
    addr_box = rect(s1, info_x, info_y, info_w, info_h, fill=TILE, line=LINEC, lw=1)
    _set_shape_fill_transparency(addr_box, alpha=0.10)
    rect(s1, info_x, info_y, 0.08, info_h, fill=ACC, line=ACC, lw=0)

    addr_deck = build_address(st.session_state.street_name, st.session_state.house_no, include_house("Deckblatt", st.session_state.show_house_on))
    add_textbox(s1, info_x + 0.24, info_y + 0.12, info_w - 0.34, 0.42, addr_deck, size=13.0, bold=True, color=TEXT)
    add_textbox(s1, info_x + 0.24, info_y + 0.52, info_w - 0.34, 0.30, f"{st.session_state.district} · {st.session_state.city}", size=10.8, color=GREY)
    add_textbox(s1, info_x + 0.24, info_y + 0.82, info_w - 0.34, 0.26, f"Stand: {stand_val}", size=10.2, color=GREY)

    # ✅ Slide 1 rechts: Firmen-Daten-Hintergrund schmaler
    bc_w = 3.10
    company_businesscard_overlay(
        s1,
        CONTENT_X + CONTENT_W - bc_w, 1.35,
        bc_w, 2.25,
        build_company_lines_for_businesscard(managing_director),
        show_title=False,
    )

    # ========================================================
    # Slide 2 — Vorhabensbeschreibung / Eckdaten
    # ✅ Tabelle passt in Hintergrund (kein Überragen)
    # ========================================================
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    header2(
        s2,
        "Vorhabensbeschreibung / Eckdaten",
        f"{st.session_state.city} · {build_address(st.session_state.street_name, st.session_state.house_no, include_house('Eckdaten', st.session_state.show_house_on))}",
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
            ("BGF", area(sum_bgf, 0) if sum_bgf else "—"),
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

    # Left top: Beschreibung (ohne roten Seitenstreifen)
    desc_h = 1.55
    desc_x = left_x + PAD
    desc_y = below_y + PAD
    desc_w = left_w - 2 * PAD

    rect(s2, desc_x, desc_y, desc_w, desc_h, fill=TILE, line=LINEC, lw=1)

    add_textbox(s2, desc_x + 0.16, desc_y + 0.12, desc_w - 0.26, 0.28,
                "Vorhabensbeschreibung", size=11.2, bold=True, color=TEXT, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE)

    desc_text = build_project_description_text(
        st.session_state.street_name, st.session_state.house_no, st.session_state.city, st.session_state.district,
        st.session_state.projektart,
        st.session_state.use_hotel, st.session_state.use_serviced, st.session_state.use_eg_gewerbe, st.session_state.use_tg,
        st.session_state.hotel_units, st.session_state.serv_units, st.session_state.eg_nf,
        st.session_state.hotel_bgf, st.session_state.serv_bgf, st.session_state.eg_bgf,
        st.session_state.hotel_nf, st.session_state.serv_nf
    )

    add_text_autofit(
        s2, desc_x + 0.16, desc_y + 0.44, desc_w - 0.26, desc_h - 0.56,
        desc_text, start_size=9.6, min_size=7.8, color=TEXT, align=PP_ALIGN.JUSTIFY, v_anchor=MSO_ANCHOR.TOP
    )

    # Left bottom: Table (✅ reserviert Platz für Fußnote => kein Überragen)
    rows, foot, _tot = build_table_rows_full_ui()

    table_x = left_x + PAD
    table_y = desc_y + desc_h + GAP_Y
    table_w = left_w - 2 * PAD

    foot_h = 0.22 if foot else 0.0
    foot_gap = 0.05 if foot else 0.0

    table_h = below_h - (table_y - below_y) - PAD - (foot_h + foot_gap)
    table_h = max(1.10, table_h)

    rect(s2, table_x, table_y, table_w, table_h, fill=TILE, line=LINEC, lw=1)
    add_table(
        s2,
        x=table_x + 0.06, y=table_y + 0.06,
        w=table_w - 0.12, h=table_h - 0.12,
        rows=rows,
        header_fill=TABLE_GREY, header_text=RGBColor(255, 255, 255),
        zebra_a=RGBColor(255, 255, 255), zebra_b=RGBColor(248, 248, 248),
        text_color=RGBColor(20, 20, 20), border_hex="D0D0D0"
    )

    if foot:
        add_textbox(s2, table_x, table_y + table_h + foot_gap, table_w, foot_h,
                    " · ".join(foot),
                    size=9.0, color=GREY, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE, pad=6)

    # Right: Bilder
    img_pad = PAD
    inner_rx = right_x + img_pad
    inner_ry = below_y + img_pad
    inner_rw = right_w - 2 * img_pad
    inner_rh = below_h - 2 * img_pad
    img_gap = 0.18
    each_h = (inner_rh - img_gap) / 2

    rect(s2, inner_rx, inner_ry, inner_rw, each_h, fill=TILE, line=LINEC, lw=1)
    add_picture(s2, deck_buf, inner_rx + 0.06, inner_ry + 0.06, inner_rw - 0.12, each_h - 0.12,
                placeholder_text="Kein Bild vorhanden.", placeholder_color=GREY)

    v2 = image_fill_box_no_round(all_visus[0], 3200, 1800) if len(all_visus) >= 1 else None
    rect(s2, inner_rx, inner_ry + each_h + img_gap, inner_rw, each_h, fill=TILE, line=LINEC, lw=1)
    add_picture(s2, v2, inner_rx + 0.06, inner_ry + each_h + img_gap + 0.06, inner_rw - 0.12, each_h - 0.12,
                placeholder_text="Kein Bild vorhanden.", placeholder_color=GREY)

    # ========================================================
    # Slide 3/4 — Makro / Mikro
    # ========================================================
    lat, lng, _ = geocode(full_address_for_maps(st.session_state.street_name, st.session_state.house_no, st.session_state.city))
    macro_pois = pick_pois (pick_pois_for_macro(lat, lng))  # noqa: F821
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
        legend_h = 0.22
        legend_gap = 0.05
        list_h = 2.63 - (legend_h + legend_gap)

        rect(slide, list_x, list_y, list_w, list_h, fill=TILE, line=LINEC, lw=1)
        draw_poi_list_vertical(slide, list_x, list_y, list_w, list_h, pois, PALETTE)
        add_textbox(slide, list_x, list_y + list_h + legend_gap, list_w, legend_h,
                    "Legende: 1–6 entsprechen der Distanzliste.",
                    size=8.6, color=GREY, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE, pad=6)

        rect(slide, right_x, 1.35, right_w, 5.90, fill=SOFT, line=LINEC, lw=1)
        mp = try_build_map_with_fallback(lat, lng, zoom=zoom, pois=pois, show_distances=bool(show_distances))
        add_picture(slide, mp, right_x + 0.10, 1.45, right_w - 0.20, 5.70)

    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    macro_prompt = (
        f"Erstelle einen bankentauglichen Zusatztext zur Makrolage (120–170 Wörter) "
        f"für {build_address(st.session_state.street_name, st.session_state.house_no, True)}, {st.session_state.city}. "
        f"Fokus: Einbindung in Stadt/Region, überregionale Anbindung (Straße/Schiene), Umfeld. Keine erfundenen Zahlen."
    )
    info_left_map_right(
        s3,
        "Makrolage / Analyse",
        f"{st.session_state.city} · {build_address(st.session_state.street_name, st.session_state.house_no, include_house('Makro', st.session_state.show_house_on))}",
        zoom=int(st.session_state.macro_zoom),
        pois=pick_pois_for_macro(lat, lng),
        prompt_txt=macro_prompt,
        show_distances=bool(st.session_state.macro_show_markers),
    )

    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    micro_prompt = (
        f"Erstelle einen bankentauglichen Zusatztext zur Mikrolage (120–170 Wörter) "
        f"für {build_address(st.session_state.street_name, st.session_state.house_no, True)}, {st.session_state.city} ({st.session_state.district}). "
        f"Fokus: Nahversorgung, ÖPNV, Umfeld, Nutzungsqualität. Keine erfundenen Zahlen."
    )
    info_left_map_right(
        s4,
        "Mikrolage / Analyse",
        f"{st.session_state.city} · {build_address(st.session_state.street_name, st.session_state.house_no, include_house('Mikro', st.session_state.show_house_on))}",
        zoom=int(st.session_state.micro_zoom),
        pois=micro_pois,
        prompt_txt=micro_prompt,
        show_distances=bool(st.session_state.micro_show_markers),
    )

    # ========================================================
    # Flurkarte
    # ========================================================
    if flurkarte:
        s5 = prs.slides.add_slide(prs.slide_layouts[6])
        header2(s5, "Aktuelle Flurkarte", f"{st.session_state.city} · {build_address(st.session_state.street_name, st.session_state.house_no, include_house('Flurkarte', st.session_state.show_house_on))}")
        rect(s5, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
        pic = image_fill_box_no_round(flurkarte, 3600, 2200)
        rect(s5, CONTENT_X + 0.10, 1.45, CONTENT_W - 0.20, 5.70, fill=TILE, line=LINEC, lw=1)
        add_picture(s5, pic, CONTENT_X + 0.16, 1.51, CONTENT_W - 0.32, 5.58)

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
            rect(s, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)

            batch = imgs[:8]
            imgs = imgs[8:]
            n = len(batch)
            x0, y0 = CONTENT_X + 0.10, 1.45
            area_w, area_h = CONTENT_W - 0.20, 5.70
            gapg = 0.20

            # ✅ max 3 Spalten (nicht schmal)
            cols = 3 if n >= 3 else n
            rowsN = int(math.ceil(n / cols)) if cols else 1
            rowsN = min(rowsN, 3)

            cell_w = (area_w - gapg * (cols - 1)) / cols
            cell_h = (area_h - gapg * (rowsN - 1)) / rowsN

            for i in range(n):
                r = i // cols
                c = i % cols
                x = x0 + c * (cell_w + gapg)
                y = y0 + r * (cell_h + gapg)
                rect(s, x, y, cell_w, cell_h, fill=TILE, line=LINEC, lw=1)
                pic = image_fill_box_no_round(batch[i], 2800, 1600)
                add_picture(s, pic, x + 0.06, y + 0.06, cell_w - 0.12, cell_h - 0.12)

    # ✅ Visualisierung: alle Bilder groß, gleiche Größe; Deckblatt nur leicht größer; volle Seitenfüllung
    def gallery_visuals_smart(title_txt: str, deck: Optional[BytesIO], uploads: List):
        bufs: List[BytesIO] = []
        hero_buf: Optional[BytesIO] = None

        if deck:
            hero_buf = deck

        for u in uploads or []:
            if u:
                b = image_fill_box_no_round(u, 3200, 1800)
                if b:
                    bufs.append(b)

        # Falls kein Deckbild vorhanden, nimm erstes Bild als “Hero”
        if hero_buf is None and bufs:
            hero_buf = bufs.pop(0)

        if hero_buf is None:
            return

        def add_grid_slide(title: str, hero: Optional[BytesIO], grid: List[BytesIO]):
            s = prs.slides.add_slide(prs.slide_layouts[6])
            header2(s, title, f"{st.session_state.city} · {st.session_state.projektart}")
            rect(s, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)

            x0, y0 = CONTENT_X + 0.10, 1.45
            area_w, area_h = CONTENT_W - 0.20, 5.70
            gap = 0.20

            if hero and grid:
                rest_n = len(grid)
                rest_cols = 3 if rest_n >= 3 else rest_n
                rest_rows = int(math.ceil(rest_n / rest_cols))

                # Hero nur leicht größer (nicht schmal, volle Breite)
                hero_h = area_h * (0.48 if rest_n >= 4 else 0.52)
                hero_h = min(hero_h, area_h - 1.55)  # Sicherheitslimit
                hero_h = max(hero_h, area_h * 0.40)

                grid_y = y0 + hero_h + gap
                grid_h = area_h - hero_h - gap

                cell_w = (area_w - gap * (rest_cols - 1)) / rest_cols
                cell_h = (grid_h - gap * (rest_rows - 1)) / rest_rows

                rect(s, x0, y0, area_w, hero_h, fill=TILE, line=LINEC, lw=1)
                add_picture(s, hero, x0 + 0.06, y0 + 0.06, area_w - 0.12, hero_h - 0.12,
                            placeholder_text="Kein Bild vorhanden.", placeholder_color=GREY)

                for i, buf in enumerate(grid):
                    r = i // rest_cols
                    c = i % rest_cols
                    x = x0 + c * (cell_w + gap)
                    y = grid_y + r * (cell_h + gap)
                    rect(s, x, y, cell_w, cell_h, fill=TILE, line=LINEC, lw=1)
                    add_picture(s, buf, x + 0.06, y + 0.06, cell_w - 0.12, cell_h - 0.12)

            else:
                # Nur Grid (oder nur Hero -> hero füllt alles)
                if hero and not grid:
                    rect(s, x0, y0, area_w, area_h, fill=TILE, line=LINEC, lw=1)
                    add_picture(s, hero, x0 + 0.06, y0 + 0.06, area_w - 0.12, area_h - 0.12)
                    return

                grid_n = len(grid)
                if grid_n == 0:
                    return
                cols = 3 if grid_n >= 3 else grid_n
                rowsN = int(math.ceil(grid_n / cols))
                cell_w = (area_w - gap * (cols - 1)) / cols
                cell_h = (area_h - gap * (rowsN - 1)) / rowsN
                for i, buf in enumerate(grid):
                    r = i // cols
                    c = i % cols
                    x = x0 + c * (cell_w + gap)
                    y = y0 + r * (cell_h + gap)
                    rect(s, x, y, cell_w, cell_h, fill=TILE, line=LINEC, lw=1)
                    add_picture(s, buf, x + 0.06, y + 0.06, cell_w - 0.12, cell_h - 0.12)

        # Erste Folie: Hero + bis zu 6 weitere (3x2 -> groß, nicht schmal)
        first_grid = bufs[:6]
        remaining = bufs[6:]
        add_grid_slide(title_txt, hero_buf, first_grid)

        # Weitere Folien: jeweils bis zu 6 Bilder (3x2), damit alles groß bleibt
        while remaining:
            batch = remaining[:6]
            remaining = remaining[6:]
            add_grid_slide(title_txt, None, batch)

    if bauten_imgs:
        gallery_construction("Bilder aktueller Bautenstand", bauten_imgs)

    if deck_buf or all_visus:
        gallery_visuals_smart("Visualisierungen", deck_buf, all_visus)

    # Grundrisse
    if floorplans:
        for fp in floorplans:
            s = prs.slides.add_slide(prs.slide_layouts[6])
            header2(s, "Grundriss", f"{st.session_state.city} · {build_address(st.session_state.street_name, st.session_state.house_no, include_house('Grundriss', st.session_state.show_house_on))}")
            rect(s, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
            rect(s, CONTENT_X + 0.10, 1.45, CONTENT_W - 0.20, 5.70, fill=TILE, line=LINEC, lw=1)
            pic = image_fill_box_no_round(fp, 3600, 2200)
            add_picture(s, pic, CONTENT_X + 0.16, 1.51, CONTENT_W - 0.32, 5.58)

    # Letzte Folie (Organigramm / Investor)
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
    header_last(s_last, "Investor / Organigramm", f"{company_name}")

    # ✅ weniger Rand links/rechts
    M = CONTENT_X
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
    rect(s_last, left_x + pad_in, top_y + pad_in, col_w - 2 * pad_in, top_h - 2 * pad_in, fill=TILE, line=LINEC, lw=1)
    add_text_autofit(
        s_last,
        left_x + pad_in + 0.06, top_y + pad_in + 0.06,
        col_w - 2 * pad_in - 0.12, top_h - 2 * pad_in - 0.12,
        org_text,
        start_size=10.0, min_size=7.0, color=TEXT, align=PP_ALIGN.JUSTIFY
    )

    if org_diagram_buf:
        dimg = image_fill_box_no_round(org_diagram_buf, 3000, 1800)
        inner_pad = 0.10
        rect(s_last, right_x + inner_pad, top_y + inner_pad, col_w - 2 * inner_pad, top_h - 2 * inner_pad, fill=TILE, line=LINEC, lw=1)
        add_picture(s_last, dimg, right_x + inner_pad + 0.05, top_y + inner_pad + 0.05, col_w - 2 * inner_pad - 0.10, top_h - 2 * inner_pad - 0.10)
    else:
        add_textbox(s_last, right_x + pad_in, top_y + (top_h / 2) - 0.25, col_w - 2 * pad_in, 0.5,
                    "Organigramm fehlt in /assets/organigramm.*", size=12.0, color=GREY, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)

    ref_y = top_y + top_h + 0.22
    ref_h = (content_y + content_h) - ref_y
    ref_x = M
    ref_w = full_w
    gap2 = 0.22
    card_w = (ref_w - 3 * gap2) / 4
    card_h = ref_h

    # ✅ Letzte Seite: 4 Bilder ohne weißen Hintergrund dahinter (nur leicht grau), mehr befüllt
    for i in range(4):
        x = ref_x + i * (card_w + gap2)
        y = ref_y
        rect(s_last, x, y, card_w, card_h, fill=SOFT, line=LINEC, lw=1)

        pad_card = 0.08
        img_buf = ref_imgs_bufs[i] if i < len(ref_imgs_bufs) else None
        if img_buf:
            pic = image_fill_box_no_round(img_buf, 2600, 1700)
            add_picture(
                s_last,
                pic,
                x + pad_card,
                y + pad_card,
                card_w - 2 * pad_card,
                card_h - 2 * pad_card,
            )
        else:
            add_textbox(s_last, x + pad_card, y + (card_h / 2) - 0.2, card_w - 2 * pad_card, 0.4,
                        "Kein Bild vorhanden.", size=10.5, color=GREY, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)

    out = BytesIO()
    prs.save(out)
    out.seek(0)
    fname = f"Expose_{sanitize_filename(st.session_state.street_name)}.pptx"
    return out, fname

# ============================================================
# Step 4 — Export
# ============================================================
if st.session_state.step == 4:
    st.markdown("<div class='h2'>4) Export</div>", unsafe_allow_html=True)
    st.markdown("<div class='small-muted'>Erstellt die PowerPoint und bietet sie direkt als Download an.</div>", unsafe_allow_html=True)

    cL, cR = st.columns([1.2, 1.0], gap="large")
    with cL:
        if st.button("📥 PowerPoint erstellen", use_container_width=True):
            prog = st.progress(0, text="Initialisiere Export …")
            try:
                status_ctx = None
                try:
                    status_ctx = st.status("Export läuft …", expanded=True)
                    status_ctx.update(state="running")
                    status_ctx.write("Daten prüfen …")
                except Exception:
                    status_ctx = None

                prog.progress(15, text="Daten prüfen …")
                time.sleep(0.05)

                prog.progress(35, text="Inhalte generieren (Texte/Tabellen) …")
                if status_ctx: status_ctx.write("Inhalte generieren (Texte/Tabellen) …")
                time.sleep(0.05)

                prog.progress(55, text="Karten rendern …")
                if status_ctx: status_ctx.write("Karten rendern …")
                time.sleep(0.05)

                prog.progress(75, text="PowerPoint bauen …")
                if status_ctx: status_ctx.write("PowerPoint bauen …")

                pptx_bytes, fname = build_pptx()

                prog.progress(100, text="Fertig ✅")
                if status_ctx:
                    status_ctx.update(label="Export fertig ✅", state="complete", expanded=False)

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
                try:
                    if status_ctx:
                        status_ctx.update(label="Export fehlgeschlagen", state="error", expanded=True)
                except Exception:
                    pass
                st.error(f"Erstellung fehlgeschlagen: {e}")

    with cR:
        st.markdown(
            "<div class='small-muted'>Hinweis: Inhalte werden aus deinen Eingaben erzeugt. "
            "Wenn Karten nicht verfügbar sind, wird automatisch ein Platzhalterbild genutzt.</div>",
            unsafe_allow_html=True,
        )

st.markdown("</div>", unsafe_allow_html=True)
