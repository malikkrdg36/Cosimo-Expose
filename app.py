# ============================================================
# COSIMO LOGIN GATE - SINGLE USER / PRODUCTIVE
# ============================================================
import os
import base64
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

      /* Inputs */
      .stTextInput label, .stNumberInput label, .stSelectbox label, .stTextArea label {{
        font-weight: 800 !important; color: {UI_TEXT} !important;
      }}
      .stTextInput input, .stTextArea textarea, .stNumberInput input {{
        border-radius: 10px !important;
        border: 1px solid rgba(0,0,0,0.12) !important;
        font-weight: 600;
      }}

      .stButton button {{
        border-radius: 10px !important;
        background: {UI_ACC} !important;
        border: 1px solid rgba(224,5,24,0.55) !important;
        font-weight: 900 !important;
        color:#fff !important;
        box-shadow: 0 12px 36px rgba(224,5,24,.18);
      }}

      .small-muted {{
        color: rgba(0,0,0,0.55); font-size: 12px;
      }}

      .divider {{
        height: 1px; background: rgba(0,0,0,0.06); margin: 8px 0 16px 0;
      }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
#  PALLETTE
# ============================================================
PALETTE = {
    "BG": RGBColor(246, 247, 249),
    "HEADER_BG": RGBColor(238, 240, 244),
    "LINE": RGBColor(215, 219, 226),
    "ACC": RGBColor(224, 5, 24),
    "TEXT_DARK": RGBColor(24, 24, 24),
    "GREY": RGBColor(105, 105, 105),
    "SOFT": RGBColor(248, 248, 250),
    "TILE": RGBColor(255, 255, 255),
}

# ============================================================
#  AI & API KEYS
# ============================================================
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GMAPS_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "")
MAPBOX_KEY = os.getenv("MAPBOX_TOKEN", "")

client = OpenAI(api_key=OPENAI_API_KEY)

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")

# ============================================================
#  UTILS
# ============================================================
NBSP = "\u00A0"

def ss_init(key: str, value):
    if key not in st.session_state:
        st.session_state[key] = value

def area(val, nd=2):
    try:
        v = float(val)
    except Exception:
        return "-"
    return f"{v:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")

def euro(val, nd=2):
    if val is None or val == "":
        return "-"
    try:
        v = float(val)
    except Exception:
        return "-"
    return f"{v:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".") + f"{NBSP}€"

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

def _load_pil_image(path_or_bytes) -> Optional[PILImage.Image]:
    if not path_or_bytes:
        return None
    try:
        if isinstance(path_or_bytes, PILImage.Image):
            return path_or_bytes.convert("RGBA")
        if hasattr(path_or_bytes, "read"):
            path_or_bytes.seek(0)
            return PILImage.open(path_or_bytes).convert("RGBA")
        if isinstance(path_or_bytes, (bytes, bytearray)):
            return PILImage.open(BytesIO(path_or_bytes)).convert("RGBA")
        if isinstance(path_or_bytes, str):
            return PILImage.open(path_or_bytes).convert("RGBA")
    except Exception:
        return None
    return None

def get_image_size(path_or_bytes) -> Tuple[Optional[int], Optional[int]]:
    img = _load_pil_image(path_or_bytes)
    if not img:
        return None, None
    return img.size

def _crop_to_aspect_ratio(img: PILImage.Image, target_ratio: float) -> PILImage.Image:
    if not img or not target_ratio:
        return img
    w, h = img.size
    if h == 0:
        return img
    current_ratio = w / h
    if abs(current_ratio - target_ratio) < 0.001:
        return img
    if current_ratio > target_ratio:
        new_w = int(h * target_ratio)
        left = max(0, (w - new_w) // 2)
        return img.crop((left, 0, left + new_w, h))
    new_h = int(w / target_ratio)
    top = max(0, (h - new_h) // 2)
    return img.crop((0, top, w, top + new_h))

def _pil_to_png_bytes(img: PILImage.Image) -> Optional[BytesIO]:
    if not img:
        return None
    buf = BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf

def smart_frame(box: Tuple[float, float, float, float], img_ratio: float, mode: str):
    x, y, w, h = box
    if mode != "contain" or not img_ratio or not w or not h:
        return box
    box_ratio = w / h
    if abs(box_ratio - img_ratio) < 0.01:
        return box
    if box_ratio > img_ratio:
        new_w = h * img_ratio
        new_h = h
    else:
        new_w = w
        new_h = w / img_ratio
    new_x = x + (w - new_w) / 2
    new_y = y + (h - new_h) / 2
    return new_x, new_y, new_w, new_h

def place_image(
    slide_or_canvas,
    img,
    x: float,
    y: float,
    w: float,
    h: float,
    mode: str = "cover",
    allow_resize_box: bool = False,
    placeholder_text: Optional[str] = None,
    placeholder_color=RGBColor(110, 110, 110),
):
    if not img:
        if placeholder_text:
            add_textbox(
                slide_or_canvas,
                x,
                y,
                w,
                h,
                placeholder_text,
                size=12,
                color=placeholder_color,
                align=PP_ALIGN.CENTER,
                v_anchor=MSO_ANCHOR.MIDDLE,
            )
        return None, (x, y, w, h)

    pil_img = _load_pil_image(img)
    if not pil_img:
        if placeholder_text:
            add_textbox(
                slide_or_canvas,
                x,
                y,
                w,
                h,
                placeholder_text,
                size=12,
                color=placeholder_color,
                align=PP_ALIGN.CENTER,
                v_anchor=MSO_ANCHOR.MIDDLE,
            )
        return None, (x, y, w, h)

    img_w, img_h = pil_img.size
    if not img_h:
        return None, (x, y, w, h)
    img_ratio = img_w / img_h
    target_box = (x, y, w, h)
    if mode == "contain":
        if allow_resize_box:
            target_box = smart_frame(target_box, img_ratio, mode)
        x, y, w, h = target_box
        pic_buf = _pil_to_png_bytes(pil_img)
        if pic_buf:
            pic_buf.seek(0)
            return slide_or_canvas.shapes.add_picture(
                pic_buf, Inches(x), Inches(y), width=Inches(w), height=Inches(h)
            ), target_box
        return None, target_box

    target_ratio = w / h if h else img_ratio
    cropped = _crop_to_aspect_ratio(pil_img, target_ratio)
    pic_buf = _pil_to_png_bytes(cropped)
    if pic_buf:
        pic_buf.seek(0)
        return slide_or_canvas.shapes.add_picture(
            pic_buf, Inches(x), Inches(y), width=Inches(w), height=Inches(h)
        ), target_box
    return None, target_box

def image_fill_box_no_round(uploaded_or_buf, target_w=2600, target_h=1600) -> Optional[BytesIO]:
    if not uploaded_or_buf:
        return None
    try:
        img = _load_pil_image(uploaded_or_buf)
        if not img:
            return None
        img = _crop_to_aspect_ratio(img, target_w / target_h)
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
            out.append({"distance_m": float(el["distance"]["value"])} )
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

def mapbox_size_for_box(box_w: float, box_h: float, max_px: int = 1280) -> Tuple[str, int, int]:
    ratio = box_w / box_h if box_h else 1.0
    if ratio >= 1:
        width = max_px
        height = max(1, int(round(max_px / ratio)))
    else:
        height = max_px
        width = max(1, int(round(max_px * ratio)))
    return f"{width}x{height}", width, height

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

def try_build_map_with_fallback(
    lat: float,
    lng: float,
    zoom: int,
    pois: List[Dict],
    show_distances: bool,
    size: Optional[str] = None,
    placeholder_size: Optional[Tuple[int, int]] = None,
) -> BytesIO:
    try:
        base = gmaps_static_image(center=f"{lat},{lng}", zoom=zoom, maptype="hybrid", size=size or "640x360", scale=2)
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
        if placeholder_size:
            return _make_map_placeholder_png(msg, w=placeholder_size[0], h=placeholder_size[1])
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
    run.font.bold = bool(bold)
    run.font.color.rgb = color
    run.font.name = "Arial"
    return tb

def add_text_autofit(
    slide, x, y, w, h, text, start_size=12, min_size=7.0, color=RGBColor(20, 20, 20),
    align=PP_ALIGN.LEFT, leading=1.10, pad=8, v_anchor=MSO_ANCHOR.TOP, bold=False
):
    txt = (text or "").strip()
    if not txt:
        return add_textbox(slide, x, y, w, h, "", size=start_size, color=color, align=align, v_anchor=v_anchor, bold=bold)
    chars_per_line = int(max(1, (w * 6.3)))  # heuristic
    lines = _estimate_lines(txt, chars_per_line)
    size = max(min_size, min(start_size, start_size - (lines - 1) * 0.6))
    return add_textbox(slide, x, y, w, h, txt, size=size, bold=bold, color=color, align=align, v_anchor=v_anchor)

def add_textbox_compact(
    slide, x, y, w, h, text, size=10.0, bold=False, color=RGBColor(20, 20, 20),
    align=PP_ALIGN.LEFT, leading=1.10, pad=6, v_anchor=MSO_ANCHOR.TOP
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Pt(pad)
    tf.margin_right = Pt(pad)
    tf.margin_top = Pt(4)
    tf.margin_bottom = Pt(4)
    tf.vertical_anchor = v_anchor

    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = leading

    run = p.add_run()
    run.text = text or ""
    run.font.size = Pt(size)
    run.font.bold = bool(bold)
    run.font.color.rgb = color
    run.font.name = "Arial"
    return tb

def add_text_autofit_compact(
    slide, x, y, w, h, text, start_size=9.4, min_size=6.6, color=RGBColor(20, 20, 20),
    align=PP_ALIGN.LEFT
):
    txt = (text or "").strip()
    if not txt:
        return add_textbox_compact(slide, x, y, w, h, "", size=start_size, color=color, align=align)
    chars_per_line = int(max(1, (w * 7.1)))
    lines = _estimate_lines(txt, chars_per_line)
    size = max(min_size, min(start_size, start_size - (lines - 1) * 0.5))
    return add_textbox_compact(slide, x, y, w, h, txt, size=size, bold=False, color=color, align=align)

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
        ln.set("noFill", "0")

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

        roundEl = ln.find(qn("a:round"))
        if roundEl is None:
            roundEl = OxmlElement("a:round")
            ln.append(roundEl)

        headEnd = ln.find(qn("a:headEnd"))
        if headEnd is None:
            headEnd = OxmlElement("a:headEnd")
            ln.append(headEnd)
        headEnd.set("type", "none")
        headEnd.set("w", "med")
        headEnd.set("len", "med")

        tailEnd = ln.find(qn("a:tailEnd"))
        if tailEnd is None:
            tailEnd = OxmlElement("a:tailEnd")
            ln.append(tailEnd)
        tailEnd.set("type", "none")
        tailEnd.set("w", "med")
        tailEnd.set("len", "med")

def add_table(
    slide, x, y, w, h, rows: List[List[str]],
    header_fill=RGBColor(224, 5, 24), header_text=RGBColor(255, 255, 255),
    zebra_a=RGBColor(255, 255, 255), zebra_b=RGBColor(245, 245, 245),
    text_color=RGBColor(20, 20, 20), border_hex="D0D0D0"
):
    if not rows or not rows[0]:
        return None
    n_rows = len(rows)
    n_cols = len(rows[0])

    tbl = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(h)).table
    for c in range(n_cols):
        tbl.columns[c].width = Inches(w / n_cols)

    for r in range(n_rows):
        for c in range(n_cols):
            cell = tbl.cell(r, c)
            cell.text = rows[r][c] if rows[r][c] is not None else ""
            cell.text_frame.word_wrap = True
            cell.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
            for p in cell.text_frame.paragraphs:
                p.font.name = "Arial"
                p.font.size = Pt(9.2 if r == 0 else 8.8)
                p.font.bold = True if r == 0 else False
                p.font.color.rgb = header_text if r == 0 else text_color
                p.alignment = PP_ALIGN.CENTER

            if r == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = header_fill
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = zebra_a if r % 2 == 0 else zebra_b

            _set_cell_border(cell, color=border_hex)

    return tbl

# ============================================================
# LIST POI CARD (PPTX)
# ============================================================
def draw_poi_list_vertical(slide, x, y, w, h, pois: List[Dict], palette):
    LINEC = palette["LINE"]
    TILE = palette["TILE"]
    ACC = palette["ACC"]
    SOFT = palette["SOFT"]
    GREY = palette["GREY"]

    rect(slide, x, y, w, h, fill=SOFT, line=LINEC, lw=1)
    inner_x = x + 0.10
    inner_y = y + 0.10
    inner_w = w - 0.20
    inner_h = h - 0.20

    if not pois:
        rect(slide, inner_x, inner_y, inner_w, inner_h, fill=TILE, line=LINEC, lw=1)
        add_textbox_compact(slide, inner_x, inner_y, inner_w, inner_h,
                            "Keine POIs gefunden.", size=10.0, color=GREY, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
        return

    n = min(6, len(pois))
    row_h = inner_h / n

    for i in range(n):
        cy = inner_y + i * row_h
        if i == 0:
            rect(slide, inner_x, cy, inner_w, row_h, fill=TILE, line=LINEC, lw=1)
            add_textbox_compact(slide, inner_x + 0.10, cy + 0.02, inner_w - 0.2, row_h - 0.04,
                                "POI Liste", size=9.2, bold=True, color=GREY, align=PP_ALIGN.LEFT)
            continue

        p = pois[i - 1]
        name = (p.get("name") or "-").strip()
        dist = dist_fmt(p.get("distance_m"))
        label = (p.get("label") or "").strip()

        rect(slide, inner_x, cy, inner_w, row_h, fill=TILE, line=LINEC, lw=1)
        bar_w = 0.22
        rect(slide, inner_x, cy, bar_w, row_h, fill=ACC, line=ACC, lw=0)
        add_textbox_compact(slide, inner_x, cy, bar_w, row_h, str(i), size=9.2, bold=True, color=RGBColor(255, 255, 255), align=PP_ALIGN.CENTER)

        name_col_w = inner_w * 0.60
        dist_col_w = inner_w * 0.20
        type_col_w = inner_w - name_col_w - dist_col_w

        top_h = row_h * 0.55
        bot_h = row_h - top_h

        add_text_autofit_compact(slide, inner_x + bar_w + 0.03, cy + 0.01, name_col_w - 0.11, top_h - 0.02,
                                 name, start_size=8.8, min_size=7.0, color=RGBColor(20, 20, 20), align=PP_ALIGN.LEFT)

        add_text_autofit_compact(slide, inner_x + bar_w + 0.03 + name_col_w, cy + 0.01, dist_col_w - 0.12, top_h - 0.02,
                                 dist, start_size=8.6, min_size=7.0, color=GREY, align=PP_ALIGN.LEFT)

        add_text_autofit_compact(slide, inner_x + bar_w + 0.03, cy + top_h, inner_w - bar_w - 0.06, bot_h,
                                 label, start_size=7.6, min_size=6.4, color=GREY, align=PP_ALIGN.LEFT)

# ============================================================
# UI HELPERS
# ============================================================
def card_start(title: str, desc: str = ""):
    st.markdown("<div class='cos-card'>", unsafe_allow_html=True)
    if title:
        st.markdown(f"<div class='cos-card-title'>{title}</div>", unsafe_allow_html=True)
    if desc:
        st.markdown(f"<div class='cos-card-desc'>{desc}</div>", unsafe_allow_html=True)

def card_end():
    st.markdown("</div>", unsafe_allow_html=True)

def step_chip(label: str, active: bool):
    cls = "step-chip active" if active else "step-chip"
    st.markdown(f"<div class='{cls}'>{label}</div>", unsafe_allow_html=True)

def show_filenames(files, title="Dateien"):
    if not files:
        return
    st.markdown(f"<div class='small-muted'><b>{title}:</b></div>", unsafe_allow_html=True)
    for f in files:
        st.markdown(f"<div class='small-muted'>• {f.name}</div>", unsafe_allow_html=True)

# ============================================================
#  SESSION INIT
# ============================================================
ss_init("step", 1)

# Step 1
ss_init("projektart", "Neubau")
ss_init("street_full", "Friedrichstr. 1")
ss_init("zip", "10117")
ss_init("city", "Berlin")
ss_init("district", "Mitte")
ss_init("estate_type", "Wohnung")
ss_init("floor_count", 5)
ss_init("year_built", 1998)
ss_init("site_area_m2", 2150)
ss_init("gross_floor_area_m2", 4100)
ss_init("site_coverage_m2", 980)

# Step 2
ss_init("units", [])
ss_init("free_footnote", "")

# Step 3
ss_init("macro_zoom", 10)
ss_init("micro_zoom", 15)
ss_init("macro_show_markers", True)
ss_init("micro_show_markers", True)
ss_init("deckbild", None)
ss_init("flurkarte", None)
ss_init("visu_imgs", [])
ss_init("bauten_imgs", [])
ss_init("floorplans", [])
ss_init("bautenstand_text", "")
ss_init("gallery_title_choice", "Bilder aktueller Bautenstand")

# ============================================================
# MAIN LAYOUT
# ============================================================
with st.container():
    st.markdown("<div class='cos-shell'>", unsafe_allow_html=True)

    st.markdown(
        f"""
        <div class='cos-header'>
          <div>
            <h1 class='cos-title'>Cosimo Expos Studio</h1>
            <div class='cos-sub'>Exposé generator (intern) – für Banken & Investoren</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div class='cos-stepper'>", unsafe_allow_html=True)
    step_chip("1. Projektdaten", st.session_state.step == 1)
    step_chip("2. Flächen & Mieten", st.session_state.step == 2)
    step_chip("3. Inhalte & Medien", st.session_state.step == 3)
    step_chip("4. Export", st.session_state.step == 4)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

# ============================================================
# STEP 1 - Projektdaten
# ============================================================
if st.session_state.step == 1:
    card_start("Projektdaten", "Grundinformationen zum Objekt.")
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.session_state.projektart = st.selectbox("Projektart", ["Neubau", "Bestand", "Revitalisierung"], index=["Neubau", "Bestand", "Revitalisierung"].index(st.session_state.projektart))
        st.session_state.street_full = st.text_input("Adresse (Straße + Nr.)", value=st.session_state.street_full)
        st.session_state.zip = st.text_input("PLZ", value=st.session_state.zip)
        st.session_state.city = st.text_input("Stadt", value=st.session_state.city)
        st.session_state.district = st.text_input("Stadtteil", value=st.session_state.district)
        st.session_state.estate_type = st.selectbox("Objekttyp", ["Wohnung", "Büro", "Gewerbe", "Mixed-Use"], index=["Wohnung", "Büro", "Gewerbe", "Mixed-Use"].index(st.session_state.estate_type))
    with c2:
        st.session_state.floor_count = st.number_input("Anzahl Etagen", min_value=1, max_value=80, value=int(st.session_state.floor_count))
        st.session_state.year_built = st.number_input("Baujahr", min_value=1850, max_value=datetime.now().year, value=int(st.session_state.year_built))
        st.session_state.site_area_m2 = st.number_input("Grundstücksfläche (m²)", min_value=0.0, value=float(st.session_state.site_area_m2))
        st.session_state.gross_floor_area_m2 = st.number_input("BGF gesamt (m²)", min_value=0.0, value=float(st.session_state.gross_floor_area_m2))
        st.session_state.site_coverage_m2 = st.number_input("Bebaute Fläche (m²)", min_value=0.0, value=float(st.session_state.site_coverage_m2))
    card_end()

    cA, cB = st.columns([1, 1])
    with cA:
        if st.button("Weiter", use_container_width=True):
            st.session_state.step = 2
            st.rerun()

# ============================================================
# STEP 2 - Flächen & Mieten
# ============================================================
if st.session_state.step == 2:
    card_start("Flächen & Mieten", "Erfasst die Vermietung / Einheiten.")
    if not st.session_state.units:
        st.session_state.units = [
            {"fläche": 200, "typ": "Büro", "miete": 12.0},
            {"fläche": 120, "typ": "Büro", "miete": 12.5},
        ]

    for i, unit in enumerate(st.session_state.units):
        with st.expander(f"Einheit {i+1}", expanded=True):
            unit["typ"] = st.selectbox("Nutzungsart", ["Büro", "Wohnen", "Gewerbe"], key=f"typ_{i}", index=["Büro", "Wohnen", "Gewerbe"].index(unit.get("typ", "Büro")))
            unit["fläche"] = st.number_input("Fläche (m²)", min_value=0.0, value=float(unit.get("fläche", 0.0)), key=f"fläche_{i}")
            unit["miete"] = st.number_input("Miete €/m²", min_value=0.0, value=float(unit.get("miete", 0.0)), key=f"miete_{i}")

    if st.button("Einheit hinzufügen", use_container_width=True):
        st.session_state.units.append({"fläche": 100, "typ": "Büro", "miete": 10.0})
        st.rerun()

    st.session_state.free_footnote = st.text_area("Freitext-Fußnote (optional)", value=st.session_state.free_footnote, height=80)

    cA, cB = st.columns([1, 1])
    with cA:
        if st.button("Zurück", use_container_width=True):
            st.session_state.step = 1
            st.rerun()
    with cB:
        if st.button("Weiter", use_container_width=True):
            st.session_state.step = 3
            st.rerun()
    card_end()

# ============================================================
# STEP 3 - Inhalte & Medien
# ============================================================
if st.session_state.step == 3:
    card_start("Karten / Umgebung", "Zoom- und Marker-Optionen für Makro- und Mikrolage.")
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.session_state.macro_zoom = st.slider("Makrolage: Zoom (weiter weg = kleinere Zahl)", min_value=4, max_value=16, value=int(st.session_state.macro_zoom))
        st.session_state.macro_show_markers = st.toggle("Makrolage Marker anzeigen", value=bool(st.session_state.macro_show_markers))
    with c2:
        st.session_state.micro_zoom = st.slider("Mikrolage: Zoom (näher dran = grössere Zahl)", min_value=12, max_value=20, value=int(st.session_state.micro_zoom))
        st.session_state.micro_show_markers = st.toggle("Mikrolage Marker anzeigen", value=bool(st.session_state.micro_show_markers))
    card_end()

    card_start("Bilderstrecke", "Bilder für die Visualisierung / Bautenstand.")
    TITLE_CHOICES = [
        "Bilder aktueller Bautenstand",
        "Bilder aktueller Objektzustand",
        "Bestandsbilder - Zustand bei Ankauf",
    ]
    st.session_state.gallery_title_choice = st.selectbox(
        "Titel (Bilderstrecke)",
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

    cA, cB = st.columns([1, 1])
    with cA:
        if st.button("Zurück", use_container_width=True):
            st.session_state.step = 2
            st.rerun()
    with cB:
        if st.button("Weiter", use_container_width=True):
            st.session_state.step = 4
            st.rerun()

# ============================================================
# PPTX BUILD - HELPERS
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

    BG = PALETTE["BG"]
    HEADBG = PALETTE["HEADER_BG"]
    LINEC = PALETTE["LINE"]
    ACC = PALETTE["ACC"]
    GREY = PALETTE["GREY"]
    SOFT = PALETTE["SOFT"]
    TEXT = PALETTE["TEXT_DARK"]
    TILE = PALETTE["TILE"]

    logo_png = build_logo_png()
    background_png = load_background_png()

    nowb = datetime.now(ZoneInfo("Europe/Berlin"))
    stand_val = nowb.strftime("%d.%m.%Y")

    TOP_H = 1.05

    #  Einheitliche Ränder (links/rechts/oben/unten konsistent)
    M = 0.35
    CONTENT_X = M
    RIGHT_MARGIN = M
    CONTENT_W = W - CONTENT_X - RIGHT_MARGIN

    def add_background(slide):
        if background_png:
            background_png.seek(0)
            slide.shapes.add_picture(background_png, Inches(0), Inches(0), width=Inches(W), height=Inches(H))
        else:
            set_bg(slide, BG)

    def header2(slide, title_txt: str, subtitle_txt: str = ""):
        add_background(slide)
        rect(slide, 0, TOP_H - 0.06, W, 0.06, fill=ACC, line=ACC, lw=0)

        add_textbox(slide, CONTENT_X, 0.18, 9.10, 0.52, title_txt, size=21.0, bold=True, color=TEXT)
        if subtitle_txt:
            add_textbox(slide, CONTENT_X, 0.70, 9.10, 0.30, subtitle_txt, size=11.0, color=GREY)

        add_logo(slide, logo_png, slide_w=W, x_override=W - RIGHT_MARGIN - 2.00, y_override=0.22, w_override=2.00, h_override=0.70)

    def kpi_row_1x4(slide, tiles: List[Tuple[str, str]], x0, y0, w, h):
        gapx = 0.20
        cell_w = (w - gapx * 3) / 4
        for i in range(4):
            x = x0 + i * (cell_w + gapx)
            rect(slide, x, y0, cell_w, h, fill=TILE, line=LINEC, lw=1)
            rect(slide, x, y0, 0.08, h, fill=ACC, line=ACC, lw=0)
            label, value = tiles[i] if i < len(tiles) else ("", "-")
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

    deckbild = st.session_state.get("deckbild", None)
    visu_imgs = st.session_state.get("visu_imgs", [])
    flurkarte = st.session_state.get("flurkarte", None)
    bauten_imgs = st.session_state.get("bauten_imgs", [])
    floorplans = st.session_state.get("floorplans", [])

    deck_src = deckbild if deckbild else None
    visu_list_uploads = uniq_by_content([u for u in (visu_imgs or []) if u])
    all_visus = visu_list_uploads[:]

    managing_director = "Geschäftsführer: Dipl.-Ing. Oral Coskun"

    #  Totals aus Step2
    rows_table, totals = build_table_rows_kurzeln()
    sum_bgf = float(totals["sum_bgf"] or 0.0)
    sum_nf = float(totals["sum_nf"] or 0.0)
    total_month = float(totals["sum_nm_month"] or 0.0)
    total_year = float(totals["sum_nme"] or 0.0)
    footnote_free = (st.session_state.get("free_footnote") or "").strip()

    # Slide 1 - Deckblatt
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    header2(s1, st.session_state.projektart, f"{st.session_state.city}")

    image_y = TOP_H
    image_h = H - TOP_H
    place_image(
        s1,
        deck_src,
        0,
        image_y,
        W,
        image_h,
        mode="cover",
        placeholder_text="Kein Bild vorhanden.",
        placeholder_color=GREY,
    )

    info_w, info_h = 5.20, 1.18
    info_x, info_y = CONTENT_X + 0.25, 5.90
    addr_box = rect(s1, info_x, info_y, info_w, info_h, fill=TILE, line=LINEC, lw=1)
    _set_shape_fill_transparency(addr_box, alpha=0.10)
    rect(s1, info_x, info_y, 0.08, info_h, fill=ACC, line=ACC, lw=0)

    add_textbox(s1, info_x + 0.24, info_y + 0.12, info_w - 0.34, 0.42, st.session_state.street_full, size=13.0, bold=True, color=TEXT)
    add_textbox(s1, info_x + 0.24, info_y + 0.52, info_w - 0.34, 0.30, f"{st.session_state.district} - {st.session_state.city}", size=10.8, color=GREY)
    add_textbox(s1, info_x + 0.24, info_y + 0.82, info_w - 0.34, 0.26, f"Stand: {stand_val}", size=10.2, color=GREY)

    company_businesscard_overlay(
        s1,
        CONTENT_X + CONTENT_W - 3.20, 1.45,
        3.20, 1.85,
        build_company_lines_for_businesscard(managing_director),
        show_title=False,
    )

    # Slide 2 - Vorhabensbeschreibung / Eckdaten
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    header2(
        s2,
        "Vorhabensbeschreibung / Eckdaten",
        f"{st.session_state.city} - {st.session_state.street_full}",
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
            ("BGF gesamt", area(sum_bgf, 0) if sum_bgf else "-"),
            ("Nutzfläche", area(sum_nf, 0) if sum_nf else "-"),
            ("NM / Monat", euro(total_month, 0) if total_month else "-"),
            ("NME p.a.", euro(total_year, 0) if total_year else "-"),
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

    desc_text = build_project_description_text_kurzeln()

    add_text_autofit(
        s2, desc_x + 0.16, desc_y + 0.12, desc_w - 0.26, desc_h - 0.24,
        desc_text, start_size=9.6, min_size=7.8, color=TEXT, align=PP_ALIGN.JUSTIFY, v_anchor=MSO_ANCHOR.MIDDLE
    )

    table_x = left_x + PAD
    table_y = desc_y + desc_h + GAP_Y
    table_w = left_w - 2 * PAD
    table_h = below_h - (table_y - below_y) - PAD - 0.22

    rect(s2, table_x, table_y, table_w, table_h, fill=TILE, line=LINEC, lw=1)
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
    place_image(
        s2,
        deck_src,
        inner_rx + 0.06,
        inner_ry + 0.06,
        inner_rw - 0.12,
        each_h - 0.12,
        mode="cover",
        placeholder_text="Kein Bild vorhanden.",
        placeholder_color=GREY,
    )

    v2 = all_visus[0] if len(all_visus) >= 1 else None
    rect(s2, inner_rx, inner_ry + each_h + img_gap, inner_rw, each_h, fill=TILE, line=LINEC, lw=1)
    place_image(
        s2,
        v2,
        inner_rx + 0.06,
        inner_ry + each_h + img_gap + 0.06,
        inner_rw - 0.12,
        each_h - 0.12,
        mode="cover",
        placeholder_text="Kein Bild vorhanden.",
        placeholder_color=GREY,
    )

    # Slide 3/4 - Makro / Mikro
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

        rect(slide, list_x, list_y, list_w, list_h, fill=TILE, line=LINEC, lw=1)
        draw_poi_list_vertical(slide, list_x, list_y, list_w, list_h, pois, PALETTE)

        rect(slide, right_x, 1.35, right_w, 5.90, fill=SOFT, line=LINEC, lw=1)
        map_box = (right_x + 0.10, 1.45, right_w - 0.20, 5.70)
        size_str, px_w, px_h = mapbox_size_for_box(map_box[2], map_box[3])
        mp = try_build_map_with_fallback(
            lat,
            lng,
            zoom=zoom,
            pois=pois,
            show_distances=bool(show_distances),
            size=size_str,
            placeholder_size=(px_w, px_h),
        )
        place_image(slide, mp, *map_box, mode="cover")

    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    macro_prompt = (
        f"Erstelle einen bankentauglichen Zusatztext zur Makrolage (120-170 Wörter) "
        f"für {st.session_state.street_full}, {st.session_state.city}. "
        f"Fokus: Einbindung in Stadt/Region, überregionale Anbindung (Straße/Schiene), Umfeld. Keine erfundenen Zahlen."
    )
    info_left_map_right(
        s3,
        "Makrolage / Analyse",
        f"{st.session_state.city} - {st.session_state.street_full}",
        zoom=int(st.session_state.macro_zoom),
        pois=macro_pois,
        prompt_txt=macro_prompt,
        show_distances=bool(st.session_state.macro_show_markers),
    )

    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    micro_prompt = (
        f"Erstelle einen bankentauglichen Zusatztext zur Mikrolage (120-170 Wörter) "
        f"fuer {st.session_state.street_full}, {st.session_state.city} ({st.session_state.district}). "
        f"Fokus: Nahversorgung, ÖPNV, Umfeld, Nutzungsqualität. Keine erfundenen Zahlen."
    )
    info_left_map_right(
        s4,
        "Mikrolage / Analyse",
        f"{st.session_state.city} - {st.session_state.street_full}",
        zoom=int(st.session_state.micro_zoom),
        pois=micro_pois,
        prompt_txt=micro_prompt,
        show_distances=bool(st.session_state.micro_show_markers),
    )

    # Flurkarte
    if flurkarte:
        s5 = prs.slides.add_slide(prs.slide_layouts[6])
        header2(s5, "Aktuelle Flurkarte", f"{st.session_state.city} - {st.session_state.street_full}")
        rect(s5, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
        max_box = (CONTENT_X + 0.10, 1.45, CONTENT_W - 0.20, 5.70)
        img_w, img_h = get_image_size(flurkarte)
        img_ratio = (img_w / img_h) if img_w and img_h else None
        frame_box = smart_frame(max_box, img_ratio, "contain") if img_ratio else max_box
        rect(s5, frame_box[0], frame_box[1], frame_box[2], frame_box[3], fill=TILE, line=LINEC, lw=1)
        place_image(
            s5,
            flurkarte,
            frame_box[0] + 0.06,
            frame_box[1] + 0.06,
            frame_box[2] - 0.12,
            frame_box[3] - 0.12,
            mode="contain",
            allow_resize_box=False,
        )

    # Galleries
    def gallery_construction(title_txt: str, uploads: List):
        if not uploads:
            return
        imgs = [u for u in uploads if u]
        while imgs:
            s = prs.slides.add_slide(prs.slide_layouts[6])
            header2(s, title_txt, f"{st.session_state.city} - {st.session_state.projektart}")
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
                place_image(
                    s,
                    batch[i],
                    x + 0.06,
                    y + 0.06,
                    cell_w - 0.12,
                    cell_h - 0.12,
                    mode="cover",
                )

    def gallery_visuals_hero(title_txt: str, deck: Optional[BytesIO], uploads: List):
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
            header2(sN, title_txt, f"{st.session_state.city} - {st.session_state.projektart}")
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
                place_image(
                    sN,
                    batch[i],
                    x + inner_pad,
                    y + inner_pad,
                    cell_w - (inner_pad * 2),
                    cell_h - (inner_pad * 2),
                    mode="cover",
                )
            first_batch = False

    if bauten_imgs:
        construction_title = (st.session_state.get("bautenstand_text") or "").strip()
        if not construction_title:
            construction_title = st.session_state.get("gallery_title_choice", "Bilder aktueller Bautenstand")
        gallery_construction(construction_title, bauten_imgs)

    if deck_src or all_visus:
        gallery_visuals_hero("Visualisierungen", deck_src, all_visus)

    # Grundrisse
    if floorplans:
        for fp in floorplans:
            s = prs.slides.add_slide(prs.slide_layouts[6])
            header2(s, "Grundriss", f"{st.session_state.city} - {st.session_state.street_full}")
            rect(s, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
            max_box = (CONTENT_X + 0.10, 1.45, CONTENT_W - 0.20, 5.70)
            img_w, img_h = get_image_size(fp)
            img_ratio = (img_w / img_h) if img_w and img_h else None
            frame_box = smart_frame(max_box, img_ratio, "contain") if img_ratio else max_box
            rect(s, frame_box[0], frame_box[1], frame_box[2], frame_box[3], fill=TILE, line=LINEC, lw=1)
            place_image(
                s,
                fp,
                frame_box[0] + 0.06,
                frame_box[1] + 0.06,
                frame_box[2] - 0.12,
                frame_box[3] - 0.12,
                mode="contain",
                allow_resize_box=False,
            )

    # Letzte Folie
    org_left_text_de = (
        "Cosimo Investment Group GmbH ist ein inhabergeführtes Familienunternehmen mit Sitz in Duisburg "
        "und seit 1995 erfolgreich im deutschen Immobilienmarkt tätig. Hauptgesellschafter und Geschäftsführer "
        "ist Herr Dipl.-Ing. Oral Coskun.\n\n"
        "Der Tätigkeitsschwerpunkt der Unternehmensgruppe liegt im Ankauf, der Planung, Projektentwicklung, "
        "baulichen Umsetzung sowie der mittel- bis langfristigen Bestandshaltung von Wohn- und Gewerbeimmobilien. "
        "Ergaäzend erfolgt der Verkauf ausgewählter Projekte nach Fertigstellung.\n\n"
        "Die Cosimo Group deckt wesentliche Wertschoepfungsstufen gruppenintern ab - von der Projektentwicklung "
        "und Ingenieurleistung über die Bauausführung bis hin zum Asset- und Property-Management."
    )

    org_text_extra = build_company_about_text_extra(managing_director)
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
        inner_pad = 0.10
        max_box = (right_x + inner_pad, top_y + inner_pad, col_w - 2 * inner_pad, top_h - 2 * inner_pad)
        img_w, img_h = get_image_size(org_diagram_buf)
        img_ratio = (img_w / img_h) if img_w and img_h else None
        frame_box = smart_frame(max_box, img_ratio, "contain") if img_ratio else max_box
        rect(s_last, frame_box[0], frame_box[1], frame_box[2], frame_box[3], fill=TILE, line=LINEC, lw=1)
        place_image(
            s_last,
            org_diagram_buf,
            frame_box[0] + 0.05,
            frame_box[1] + 0.05,
            frame_box[2] - 0.10,
            frame_box[3] - 0.10,
            mode="contain",
            allow_resize_box=False,
        )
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
            pad_img = 0.12
            place_image(
                s_last,
                img_buf,
                x + pad_img,
                y + pad_img,
                card_w - 2 * pad_img,
                card_h - 2 * pad_img,
                mode="cover",
            )
        else:
            add_textbox(s_last, x + 0.12, y + (card_h / 2) - 0.2, card_w - 0.24, 0.4,
                        "Kein Bild vorhanden.", size=10.5, color=GREY, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)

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
