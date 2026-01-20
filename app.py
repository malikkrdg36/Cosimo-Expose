# ============================================================
# COSIMO LOGIN GATE - SINGLE USER / PRODUCTIVE
# ============================================================

import os
import base64
import time
import streamlit as st

LOGIN_USER = "cosimo"
LOGIN_PASS = "cs"

# ----------------------------
# Session Defaults
# ----------------------------
if "cosimo_logged_in" not in st.session_state:
    st.session_state.cosimo_logged_in = False
if "cosimo_failed" not in st.session_state:
    st.session_state.cosimo_failed = 0
if "cosimo_lock_until" not in st.session_state:
    st.session_state.cosimo_lock_until = 0.0


def cosimo_login():
    st.set_page_config(
        page_title="Cosimo Exposé Studio - Login",
        page_icon="🟥",
        layout="centered",
        initial_sidebar_state="collapsed",
    )

    assets_dir = (
        os.path.join(os.path.dirname(__file__), "assets")
        if "__file__" in globals()
        else "assets"
    )

    # ----------------------------
    # Logo suchen
    # ----------------------------
    login_logo_path = None
    for ext in ("png", "jpg", "jpeg"):
        p = os.path.join(assets_dir, f"logo.{ext}")
        if os.path.exists(p):
            login_logo_path = p
            break

    # ----------------------------
    # Styles
    # ----------------------------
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
            background:#FFFFFF;
            box-shadow:0 26px 80px rgba(0,0,0,.10);
            border:1px solid rgba(0,0,0,.08);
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

        .stTextInput label {
            color:#111 !important;
            font-weight:800 !important;
        }

        .stTextInput input{
            border-radius:12px !important;
            background:#FFFFFF !important;
            border:1px solid rgba(0,0,0,.14) !important;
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
            border:1px solid rgba(224,5,24,.65) !important;
            padding:0.78rem 1rem !important;
            box-shadow:0 16px 45px rgba(224,5,24,.22);
        }

        .stButton button:hover{
            filter:brightness(1.03);
            transform:translateY(-1px);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # ----------------------------
    # Login Lock
    # ----------------------------
    now = time.time()
    if now < st.session_state.cosimo_lock_until:
        wait = int(st.session_state.cosimo_lock_until - now)
        st.error(f"Zu viele Fehlversuche – bitte {wait} Sekunden warten.")
        st.stop()

    st.markdown("<div class='login-card'>", unsafe_allow_html=True)

    # ----------------------------
    # Logo anzeigen
    # ----------------------------
    if login_logo_path:
        try:
            with open(login_logo_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")
            ext = os.path.splitext(login_logo_path)[1].lstrip(".").lower()
            st.markdown(
                f"<div class='login-logo-wrap'><img src='data:image/{ext};base64,{b64}'></div>",
                unsafe_allow_html=True,
            )
        except Exception:
            st.image(login_logo_path, width=240)

    st.markdown(
        """
        <div class="login-sub">Exposé Studio – Geschützter Zugang</div>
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


# ----------------------------
# Login erzwingen
# ----------------------------
if not st.session_state.cosimo_logged_in:
    cosimo_login()
# ============================================================
# app.py – Cosimo Exposé Studio (DEUTSCH)
# TEIL 2: Imports + UI Design + API Keys
# ============================================================

import re
import math
import requests
from io import BytesIO
from typing import List, Dict, Tuple, Optional
from datetime import datetime
from zoneinfo import ZoneInfo

from PIL import Image as PILImage
from PIL import ImageDraw, ImageFont, ImageEnhance, ImageFilter

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn

from openai import OpenAI

# ============================================================
# UI THEME (Localhost Clean – nur Deutsch)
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
        font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI,
                     Roboto, Helvetica, Arial !important;
    }}

    .stApp {{
        background:{UI_BG};
    }}

    .cos-shell {{
        max-width:1080px;
        margin:0 auto;
        padding:30px 10px 80px 10px;
    }}

    .cos-header {{
        display:flex;
        align-items:center;
        gap:18px;
    }}

    .cos-title {{
        font-size:24px;
        font-weight:900;
        color:{UI_TEXT};
    }}

    .cos-sub {{
        font-size:13px;
        color:{UI_MUTED};
        margin-top:2px;
    }}

    .cos-card {{
        background:{UI_CARD};
        border-radius:14px;
        padding:18px 20px;
        border:1px solid rgba(0,0,0,0.06);
        box-shadow:0 8px 30px rgba(0,0,0,0.05);
        margin-bottom:18px;
    }}

    .cos-card-title {{
        font-size:15px;
        font-weight:800;
        margin-bottom:8px;
        color:{UI_TEXT};
    }}

    .cos-card-desc {{
        font-size:12px;
        color:{UI_MUTED};
        margin-bottom:14px;
    }}

    .cos-divider {{
        height:1px;
        background:{UI_LINE};
        margin:18px 0 22px 0;
    }}

    .pill {{
        background:{UI_HEAD};
        padding:8px 10px;
        border-radius:8px;
        font-size:12px;
        font-weight:600;
        color:{UI_TEXT};
        display:inline-block;
    }}

    .small-muted {{
        font-size:12px;
        color:{UI_MUTED};
    }}

    .stButton button {{
        font-weight:700 !important;
        border-radius:10px !important;
    }}

    .stTextInput input,
    .stNumberInput input,
    .stSelectbox select,
    .stTextArea textarea {{
        border-radius:10px !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# API KEYS
# Streamlit Secrets → ENV Fallback
# ============================================================

OPENAI_API_KEY = (
    st.secrets.get("OPENAI_API_KEY")
    or os.getenv("OPENAI_API_KEY")
    or ""
).strip()

GOOGLE_MAPS_API_KEY = (
    st.secrets.get("GOOGLE_MAPS_API_KEY")
    or os.getenv("GOOGLE_MAPS_API_KEY")
    or ""
).strip()

MAPBOX_API_KEY = (
    st.secrets.get("MAPBOX_API_KEY")
    or os.getenv("MAPBOX_API_KEY")
    or ""
).strip()

# Aliase (damit der restliche Code sauber bleibt)
OPENAI_KEY = OPENAI_API_KEY
GMAPS_KEY = GOOGLE_MAPS_API_KEY
MAPBOX_KEY = MAPBOX_API_KEY

# ============================================================
# OPENAI CLIENT
# ============================================================

client = OpenAI(api_key=OPENAI_API_KEY)

# ============================================================
# ASSETS DIRECTORY
# ============================================================

ASSETS_DIR = (
    os.path.join(os.path.dirname(__file__), "assets")
    if "__file__" in globals()
    else "assets"
)

# ============================================================
# COLOR HELPERS (PPTX)
# ============================================================

ACC_RED = RGBColor(224, 5, 24)
TABLE_GREY = RGBColor(120, 120, 120)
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
# BASIC HELPERS
# ============================================================

NBSP = "\u00A0"

def num_de(v: float, decimals: int = 0, suffix: str = "") -> str:
    fmt = f"{v:,.{decimals}f}"
    fmt = fmt.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{fmt}{suffix}"

def euro(v: float, decimals: int = 0) -> str:
    return num_de(v, decimals, f"{NBSP}€")

def area(v: float, decimals: int = 0) -> str:
    return num_de(v, decimals, f"{NBSP}m²")

def sanitize_filename(s: str) -> str:
    s = (s or "").strip()
    # '-' ans Ende (oder escapen), damit es nicht als Range interpretiert wird
    s = re.sub(r"[^\w \-]+", "", s, flags=re.U)
    s = re.sub(r"\s+", "_", s)
    return s or "Expose"

# ============================================================
# HELPER: TEXT & FORMAT
# ============================================================

def dist_fmt(meters: Optional[float]) -> str:
    if meters is None:
        return "-"
    if meters < 1000:
        return f"{int(round(meters))}{NBSP}m"
    km = meters / 1000.0
    return f"{km:.1f}".replace(".", ",") + f"{NBSP}km"


def trim_to_sentence(text: str, max_len: int) -> str:
    t = (text or "").strip().replace("\n", " ")
    if not max_len or len(t) <= max_len:
        return t

    clipped = t[:max_len].rstrip()
    last_break = max(
        clipped.rfind("."),
        clipped.rfind("!"),
        clipped.rfind("?"),
    )
    if last_break >= max(30, int(max_len * 0.55)):
        return clipped[: last_break + 1].rstrip()
    return clipped.rstrip(",;:")


def clip_text(text: str, max_len: int) -> str:
    t = (text or "").strip()
    if not max_len or len(t) <= max_len:
        return t
    trimmed = t[:max_len].rstrip()
    cut = trimmed.rfind(" ")
    if cut >= max(12, int(max_len * 0.6)):
        trimmed = trimmed[:cut]
    return trimmed.rstrip(",;:")


def uniq_by_content(uploads: List) -> List:
    out, seen = [], set()
    for u in uploads or []:
        try:
            u.seek(0)
            content = u.read()
            u.seek(0)
            h = hash(content)
        except Exception:
            h = id(u)
        if h in seen:
            continue
        seen.add(h)
        out.append(u)
    return out


# ============================================================
# IMAGE HELPERS
# ============================================================

def _remove_white_bg(img: PILImage.Image, threshold: int = 245) -> PILImage.Image:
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


def to_png_bytes_from_path(path: str, remove_white: bool = False) -> Optional[BytesIO]:
    if not path or not os.path.exists(path):
        return None
    try:
        img = PILImage.open(path).convert("RGBA")
        if remove_white:
            img = _remove_white_bg(img)
        buf = BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        return buf
    except Exception:
        return None


def crop_to_aspect(img: PILImage.Image, target_w: int, target_h: int) -> PILImage.Image:
    target_ratio = target_w / target_h
    w, h = img.size
    cur_ratio = w / h

    if cur_ratio > target_ratio:
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    else:
        new_h = int(w / target_ratio)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))

    return img.resize((target_w, target_h), PILImage.LANCZOS)


def image_fill_box_no_round(
    uploaded_or_buf,
    target_w: int = 2600,
    target_h: int = 1600,
) -> Optional[BytesIO]:
    if not uploaded_or_buf:
        return None
    try:
        if hasattr(uploaded_or_buf, "seek"):
            uploaded_or_buf.seek(0)
            img = PILImage.open(uploaded_or_buf).convert("RGBA")
        else:
            img = PILImage.open(uploaded_or_buf).convert("RGBA")

        if img.width < target_w or img.height < target_h:
            img = ImageEnhance.Contrast(img).enhance(1.05)
            img = img.filter(ImageFilter.SHARPEN)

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
        b = to_png_bytes_from_path(p)
        if b:
            return b
    return None


def load_background_png() -> Optional[BytesIO]:
    p = os.path.join(ASSETS_DIR, "background.png")
    return to_png_bytes_from_path(p)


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
        for ext in ("png", "jpg", "jpeg"):
            p = os.path.join(ASSETS_DIR, f"ref{i}.{ext}")
            b = to_png_bytes_from_path(p)
            if b:
                out.append(b)
                break
    return out


# ============================================================
# AI TEXT (DEUTSCH – BANKFÄHIG)
# ============================================================

def ai_text(prompt: str) -> str:
    system = (
        "Du bist ein sachlicher Immobilienanalyst für Banken und Investoren. "
        "Keine Markdown-Formatierung. Keine Bulletpoints. "
        "Klar, präzise, ohne Wiederholungen. "
        "Keine erfundenen Zahlen oder Fakten."
    )
    r = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.25,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
    )
    return (r.choices[0].message.content or "").strip()


def sanitize_ai(text: str, max_chars: int = 1600) -> str:
    t = text or ""
    t = re.sub(r"[#_>]+", "", t)
    t = re.sub(r"\n{3,}", "\n\n", t).strip()
    if max_chars and len(t) > max_chars:
        t = trim_to_sentence(t, max_chars)
    return t
# ============================================================
# CALCULATIONS / SAFE DIV
# ============================================================

def safe_div(a: float, b: float) -> float:
    return 0.0 if not b else float(a) / float(b)


# ============================================================
# ADDRESS HELPERS
# ============================================================

def full_address_for_maps(street_full: str, city: str) -> str:
    street_full = (street_full or "").strip()
    city = (city or "").strip()
    return f"{street_full}, {city}".strip().strip(",")


# ============================================================
# GOOGLE MAPS HELPERS (Deutsch)
# ============================================================

def _require_gmaps_key():
    if not GMAPS_KEY:
        raise RuntimeError("Google Maps API Key fehlt (GOOGLE_MAPS_API_KEY).")


def gmaps_get(url: str, params: dict, timeout: int = 25) -> dict:
    _require_gmaps_key()
    try:
        r = requests.get(url, params=params, timeout=timeout)
    except Exception as e:
        raise RuntimeError(f"Google API Anfrage fehlgeschlagen: {e}")

    if r.status_code != 200:
        raise RuntimeError(f"Google API HTTP {r.status_code}")

    try:
        return r.json()
    except Exception:
        raise RuntimeError("Google API Antwort ist kein gültiges JSON.")


def geocode(address: str) -> Tuple[float, float, str]:
    url = "https://maps.googleapis.com/maps/api/geocode/json"
    data = gmaps_get(url, {"address": address, "key": GMAPS_KEY, "language": "de"})

    status = data.get("status")
    if status != "OK":
        # REQUEST_DENIED ist typisch bei fehlender Freischaltung/Billing/Restriktionen
        msg = status or "UNKNOWN"
        err = data.get("error_message")
        if err:
            raise RuntimeError(f"Geocoding fehlgeschlagen: {msg} – {err}")
        raise RuntimeError(f"Geocoding fehlgeschlagen: {msg}")

    res = data["results"][0]
    loc = res["geometry"]["location"]
    return float(loc["lat"]), float(loc["lng"]), res.get("formatted_address", address)


def places_nearby(
    lat: float,
    lng: float,
    place_type: str,
    radius: int,
    max_results: int
) -> List[Dict]:
    url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
    data = gmaps_get(
        url,
        {
            "location": f"{lat},{lng}",
            "radius": int(radius),
            "type": place_type,
            "language": "de",
            "key": GMAPS_KEY,
        },
    )

    status = data.get("status")
    if status not in ("OK", "ZERO_RESULTS"):
        return []

    out: List[Dict] = []
    for rr in data.get("results", [])[:max_results]:
        loc = rr.get("geometry", {}).get("location", {}) or {}
        out.append(
            {
                "name": rr.get("name"),
                "lat": loc.get("lat"),
                "lng": loc.get("lng"),
                "types": rr.get("types", []),
            }
        )
    return out


def distance_matrix(
    origin_lat: float,
    origin_lng: float,
    dests: List[Tuple[float, float]],
    mode: str = "driving"
) -> List[Dict]:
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

    status = data.get("status")
    if status != "OK":
        return [{"distance_m": None} for _ in dests]

    rows = data.get("rows", [])
    if not rows or not rows[0].get("elements"):
        return [{"distance_m": None} for _ in dests]

    elements = rows[0]["elements"]
    out: List[Dict] = []
    for el in elements:
        if el.get("status") != "OK":
            out.append({"distance_m": None})
        else:
            out.append({"distance_m": float(el["distance"]["value"])})
    return out


# ============================================================
# POI NORMALIZATION + LABELS
# ============================================================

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


# ============================================================
# POI PICKERS (Macro/Micro) – immer max 6
# ============================================================

def pick_pois_for_macro(lat: float, lng: float) -> List[Dict]:
    candidates: List[Dict] = []
    candidates += [{"fallback_label": "Bahnhof", "p": p} for p in places_nearby(lat, lng, "train_station", 30000, 3)]
    candidates += [{"fallback_label": "Flughafen", "p": p} for p in places_nearby(lat, lng, "airport", 90000, 3)]
    candidates += [{"fallback_label": "Messe", "p": p} for p in places_nearby(lat, lng, "convention_center", 90000, 3)]

    uniq: List[Dict] = []
    seen = set()
    for c in candidates:
        name = (c.get("p", {}).get("name") or "").strip().lower()
        if not name or name in seen:
            continue
        seen.add(name)
        uniq.append(c)

    dests = [(c["p"]["lat"], c["p"]["lng"]) for c in uniq if c["p"].get("lat") and c["p"].get("lng")]
    dists = distance_matrix(lat, lng, dests, mode="driving")

    enriched: List[Dict] = []
    for i, c in enumerate(uniq):
        p = c["p"]
        label = label_from_types(p.get("types", []), c["fallback_label"])
        enriched.append(
            {
                "label": label,
                "name": normalize_place_name(p.get("name")),
                "lat": p.get("lat"),
                "lng": p.get("lng"),
                "distance_m": dists[i]["distance_m"] if i < len(dists) else None,
            }
        )

    enriched.sort(key=lambda x: (x["distance_m"] is None, x["distance_m"] if x["distance_m"] is not None else 10**12))
    return enriched[:6]


def pick_pois_for_micro(lat: float, lng: float) -> List[Dict]:
    tr = places_nearby(lat, lng, "train_station", 7000, 4)
    su = places_nearby(lat, lng, "supermarket", 2500, 6)
    ho = places_nearby(lat, lng, "lodging", 6000, 6)

    def dist_list(pl: List[Dict], label: str, mode: str = "walking") -> List[Dict]:
        dests = [(p["lat"], p["lng"]) for p in pl if p.get("lat") and p.get("lng")]
        d = distance_matrix(lat, lng, dests, mode=mode)
        out: List[Dict] = []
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

    flat: List[Dict] = []
    flat += dist_list(tr, "Bahnhof", "walking")
    flat += dist_list(su, "Supermarkt", "walking")
    flat += dist_list(ho, "Hotel", "driving")

    flat.sort(key=lambda x: (x["distance_m"] is None, x["distance_m"] if x["distance_m"] is not None else 10**12))
    return flat[:6]
# ============================================================
# MAPBOX STATIC + OVERLAY
# ============================================================

def _require_mapbox_key():
    if not MAPBOX_KEY:
        raise RuntimeError("Mapbox API Key fehlt (MAPBOX_API_KEY).")


def mapbox_static_image(center: str, zoom: int, size: str = "640x360", scale: int = 2) -> BytesIO:
    _require_mapbox_key()

    zoom = int(max(0, min(22, int(zoom))))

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

    url = (
        f"https://api.mapbox.com/styles/v1/mapbox/satellite-streets-v12/static/"
        f"{lng},{lat},{zoom}/{width}x{height}{scale_suffix}"
    )
    params = {"access_token": MAPBOX_KEY}
    r = requests.get(url, params=params, timeout=25)
    if r.status_code != 200 or not r.content:
        raise RuntimeError(f"Mapbox Static Fehler (HTTP {r.status_code}).")
    return BytesIO(r.content)


def mapbox_static_image_3d(
    center: str,
    zoom: int,
    bearing: int = 25,
    pitch: int = 55,
    size: str = "640x360",
    scale: int = 2,
    style: str = "streets-v12",
) -> BytesIO:
    _require_mapbox_key()

    zoom = int(max(0, min(22, int(zoom))))
    bearing = int(max(0, min(360, int(bearing))))
    pitch = int(max(0, min(60, int(pitch))))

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

    url = (
        "https://api.mapbox.com/styles/v1/"
        f"mapbox/{style}/static/{lng},{lat},{zoom},{bearing},{pitch}/{width}x{height}{scale_suffix}"
    )
    params = {"access_token": MAPBOX_KEY}
    r = requests.get(url, params=params, timeout=25)
    if r.status_code != 200 or not r.content:
        raise RuntimeError(f"Mapbox 3D Fehler (HTTP {r.status_code}).")
    return BytesIO(r.content)


# ============================================================
# Placeholder PNG
# ============================================================

def _make_map_placeholder_png(text: str, w: int = 1280, h: int = 720) -> BytesIO:
    img = PILImage.new("RGBA", (w, h), (236, 236, 236, 255))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("Arial.ttf", 42)
    except Exception:
        font = ImageFont.load_default()

    txt = (text or "").strip() or "Karte aktuell nicht verfügbar."
    words = txt.split()
    lines, cur = [], ""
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


# ============================================================
# Geo projection helpers (for overlay)
# ============================================================

def _latlng_to_pixel(lat: float, lng: float, zoom: int) -> Tuple[float, float]:
    siny = math.sin(lat * math.pi / 180.0)
    siny = min(max(siny, -0.9999), 0.9999)
    scale = 256 * (2 ** int(zoom))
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

    def world_to_img(lat: float, lng: float) -> Tuple[float, float]:
        xw, yw = _latlng_to_pixel(lat, lng, zoom)
        return (xw - tlx, yw - tly)

    draw = ImageDraw.Draw(img)
    badge_r = max(14, int(min(W, H) * 0.018))
    font_size = max(16, int(badge_r * 1.20))

    try:
        font = ImageFont.truetype("Arial.ttf", font_size)
    except Exception:
        font = ImageFont.load_default()

    RED = project_color
    ink = (20, 20, 20, 255)

    # Standort-Zielscheibe (immer)
    px, py = world_to_img(center_lat, center_lng)
    r_outer = max(16, int(badge_r * 1.15))
    r_inner = max(5, int(badge_r * 0.35))
    draw.ellipse(
        (px - (r_outer + 10), py - (r_outer + 10), px + (r_outer + 10), py + (r_outer + 10)),
        fill=(255, 255, 255, 210),
    )
    draw.ellipse(
        (px - r_outer, py - r_outer, px + r_outer, py + r_outer),
        outline=RED,
        width=max(3, int(badge_r * 0.28)),
    )
    draw.ellipse((px - r_inner, py - r_inner, px + r_inner, py + r_inner), fill=RED)

    if not show_poi_badges:
        out = BytesIO()
        img.save(out, format="PNG")
        out.seek(0)
        return out

    def draw_centered_text(x: float, y: float, text: str, fill):
        try:
            draw.text((x, y), text, fill=fill, font=font, anchor="mm")
        except TypeError:
            bbox = draw.textbbox((0, 0), text, font=font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            draw.text((x - tw / 2, y - th / 2), text, fill=fill, font=font)

    for i, p in enumerate((pois or [])[:6], start=1):
        plat, plng = p.get("lat"), p.get("lng")
        if plat is None or plng is None:
            continue
        x, y = world_to_img(float(plat), float(plng))
        draw.ellipse((x - (badge_r + 6), y - (badge_r + 6), x + (badge_r + 6), y + (badge_r + 6)), fill=(255, 255, 255, 230))
        draw.ellipse((x - badge_r, y - badge_r, x + badge_r, y + badge_r), fill=(255, 255, 255, 255), outline=RED, width=max(2, int(badge_r * 0.18)))
        draw_centered_text(x, y, str(i), fill=ink)

    out = BytesIO()
    img.save(out, format="PNG")
    out.seek(0)
    return out


def overlay_target_on_static_map(
    base_img_bytes: BytesIO,
    center_lat: float,
    center_lng: float,
    zoom: int,
    project_color=(224, 5, 24, 255),
) -> BytesIO:
    base_img_bytes.seek(0)
    img = PILImage.open(base_img_bytes).convert("RGBA")
    W, H = img.size

    cx, cy = _latlng_to_pixel(center_lat, center_lng, zoom)
    tlx = cx - W / 2.0
    tly = cy - H / 2.0

    def world_to_img(lat: float, lng: float) -> Tuple[float, float]:
        xw, yw = _latlng_to_pixel(lat, lng, zoom)
        return (xw - tlx, yw - tly)

    draw = ImageDraw.Draw(img)
    RED = project_color

    px, py = world_to_img(center_lat, center_lng)
    r_outer = max(18, int(min(W, H) * 0.022))
    r_inner = max(6, int(r_outer * 0.35))

    draw.ellipse((px - (r_outer + 10), py - (r_outer + 10), px + (r_outer + 10), py + (r_outer + 10)), fill=(255, 255, 255, 220))
    draw.ellipse((px - r_outer, py - r_outer, px + r_outer, py + r_outer), outline=RED, width=max(3, int(r_outer * 0.22)))
    draw.ellipse((px - r_inner, py - r_inner, px + r_inner, py + r_inner), fill=RED)

    out = BytesIO()
    img.save(out, format="PNG")
    out.seek(0)
    return out


def try_build_map_with_fallback(
    lat: float,
    lng: float,
    zoom: int,
    pois: List[Dict],
    show_distances: bool
) -> BytesIO:
    try:
        base = mapbox_static_image(center=f"{lat},{lng}", zoom=zoom, size="640x360", scale=2)
        # Overlay immer: Zielscheibe + optional 1-6 Nummern
        return overlay_markers_on_static_map(
            base,
            center_lat=lat,
            center_lng=lng,
            zoom=int(zoom),
            pois=pois,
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
    slide,
    x,
    y,
    w,
    h,
    text,
    size=12,
    bold=False,
    color=RGBColor(20, 20, 20),
    align=PP_ALIGN.LEFT,
    leading=1.10,
    pad=8,
    v_anchor=MSO_ANCHOR.TOP,
    font_name: Optional[str] = None,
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
    if font_name:
        run.font.name = font_name
    return tb


def add_text_autofit(
    slide,
    x,
    y,
    w,
    h,
    text,
    start_size=12,
    min_size=7.0,
    color=RGBColor(20, 20, 20),
    bold=False,
    align=PP_ALIGN.LEFT,
    v_anchor=MSO_ANCHOR.TOP,
    font_name: Optional[str] = None,
):
    size = float(start_size)
    while size >= float(min_size):
        chars_per_line = int((w * 12.0) * (11.0 / size))
        est_lines = _estimate_lines(text or "", max(10, chars_per_line))
        needed_h = est_lines * ((size / 72.0) * 1.14) + 0.20
        if needed_h <= h:
            break
        size -= 0.5

    return add_textbox(
        slide,
        x,
        y,
        w,
        h,
        text,
        size=size,
        bold=bold,
        color=color,
        align=align,
        v_anchor=v_anchor,
        font_name=font_name,
    )


def add_textbox_compact(
    slide,
    x,
    y,
    w,
    h,
    text,
    size=10.0,
    bold=False,
    color=RGBColor(20, 20, 20),
    align=PP_ALIGN.LEFT,
    leading=1.05,
    pad_lr=3,
    pad_tb=1,
    v_anchor=MSO_ANCHOR.MIDDLE,
    font_name: Optional[str] = None,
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
    if font_name:
        run.font.name = font_name
    return tb


def add_text_autofit_compact(
    slide,
    x,
    y,
    w,
    h,
    text,
    start_size=9.4,
    min_size=6.6,
    color=RGBColor(20, 20, 20),
    bold=False,
    align=PP_ALIGN.LEFT,
    font_name: Optional[str] = None,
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
        slide,
        x,
        y,
        w,
        h,
        text,
        size=size,
        bold=bold,
        color=color,
        align=align,
        font_name=font_name,
    )


def rect(slide, x, y, w, h, fill: RGBColor, line: Optional[RGBColor] = None, lw: float = 1.0):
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


def add_picture(
    slide,
    img_buf: Optional[BytesIO],
    x,
    y,
    w,
    h,
    placeholder_text: Optional[str] = None,
    placeholder_color: RGBColor = RGBColor(110, 110, 110),
):
    if not img_buf:
        if placeholder_text:
            add_textbox(
                slide,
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
        return None
    img_buf.seek(0)
    return slide.shapes.add_picture(img_buf, Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def add_logo(
    slide,
    logo_png: Optional[BytesIO],
    slide_w: float = 13.333,
    x_override=None,
    y_override=None,
    w_override=None,
    h_override=None,
):
    if not logo_png:
        return
    logo_w = w_override if w_override else 1.60
    logo_h = h_override if h_override else 0.65
    x = x_override if x_override is not None else (slide_w - 0.55 - logo_w)
    y = y_override if y_override is not None else 0.18
    logo_png.seek(0)
    slide.shapes.add_picture(logo_png, Inches(x), Inches(y), width=Inches(logo_w), height=Inches(logo_h))


def _set_shape_fill_transparency(shape, alpha: float):
    """
    alpha: 0.0 = komplett transparent, 1.0 = komplett deckend
    """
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

        # PPT: 100000 = opaque → Transparenz = 100000 - a
        alpha_el.set("val", str(100000 - a))
    except Exception:
        pass


def add_3d_value(
    slide,
    x,
    y,
    w,
    h,
    text,
    size=28,
    main=RGBColor(20, 20, 20),
    shadow=RGBColor(210, 210, 210),
    dx=0.02,
    dy=0.02,
    bold=False,
    align=PP_ALIGN.LEFT,
    font_name: Optional[str] = None,
):
    add_textbox(
        slide,
        x + dx,
        y + dy,
        w,
        h,
        text,
        size=size,
        bold=bold,
        color=shadow,
        align=align,
        v_anchor=MSO_ANCHOR.TOP,
        font_name=font_name,
    )
    add_textbox(
        slide,
        x,
        y,
        w,
        h,
        text,
        size=size,
        bold=bold,
        color=main,
        align=align,
        v_anchor=MSO_ANCHOR.TOP,
        font_name=font_name,
    )


# ============================================================
# PPTX TABLE BORDER + TABLE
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
    slide,
    x,
    y,
    w,
    h,
    rows: List[List[str]],
    header_fill=TABLE_GREY,
    header_text=RGBColor(255, 255, 255),
    zebra_a=RGBColor(255, 255, 255),
    zebra_b=RGBColor(248, 248, 248),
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
            run.font.size = Pt(8.0 if r == 0 else 8.2)

            is_total = (rows[r][0] == "Summe") if r < len(rows) else False
            run.font.bold = True if (r == 0 or is_total) else False
            run.font.color.rgb = header_text if r == 0 else text_color

            cell.fill.solid()
            cell.fill.fore_color.rgb = header_fill if r == 0 else (zebra_a if (r % 2 == 0) else zebra_b)

            _set_cell_border(cell, color=border_hex, width="12700")

    return tbl


# ============================================================
# OPTIONAL: POI LIST (vertikal – PPTX)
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
        add_textbox_compact(
            slide,
            inner_x,
            inner_y,
            inner_w,
            inner_h,
            "Keine Standorte gefunden",
            size=10.0,
            color=GREY,
            align=PP_ALIGN.CENTER,
        )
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

        add_textbox_compact(
            slide,
            inner_x,
            cy,
            bar_w,
            row_h,
            str(i),
            size=9.2,
            bold=True,
            color=RGBColor(255, 255, 255),
            align=PP_ALIGN.CENTER,
        )

        name = clip_text((p.get("name") or "").strip() or "-", 42)
        label = clip_text((p.get("label") or "").strip(), 32)
        d = dist_fmt(p.get("distance_m"))

        top_h = row_h * 0.60
        bot_h = row_h - top_h

        add_text_autofit_compact(
            slide,
            inner_x + bar_w + 0.03,
            cy + 0.01,
            name_col_w - 0.11,
            top_h - 0.02,
            name,
            start_size=9.0,
            min_size=6.8,
            color=TEXT,
            bold=True,
            align=PP_ALIGN.LEFT,
        )
        add_text_autofit_compact(
            slide,
            inner_x + bar_w + 0.03 + name_col_w,
            cy + 0.01,
            dist_col_w - 0.12,
            top_h - 0.02,
            d,
            start_size=8.8,
            min_size=6.8,
            color=TEXT,
            bold=False,
            align=PP_ALIGN.RIGHT,
        )
        add_text_autofit_compact(
            slide,
            inner_x + bar_w + 0.03,
            cy + top_h,
            inner_w - bar_w - 0.06,
            bot_h,
            label,
            start_size=7.9,
            min_size=6.5,
            color=GREY,
            bold=False,
            align=PP_ALIGN.LEFT,
        )
# ============================================================
# TEIL 7A/7D — UI Steps 1–4 + (später) PPTX BUILD + Export
# Abschnitt: Navigation + Header + Cards + STEP 1 (Adresse/Karten)
# ============================================================

# ----------------------------
# UI: small logo path
# ----------------------------
def get_logo_path_ui() -> Optional[str]:
    for ext in ("png", "jpg", "jpeg"):
        p = os.path.join(ASSETS_DIR, f"logo.{ext}")
        if os.path.exists(p):
            return p
    return None


# ----------------------------
# Step navigation
# ----------------------------
if "step" not in st.session_state:
    st.session_state.step = 1


def set_step(n: int):
    st.session_state.step = int(n)


# ----------------------------
# Fixed company data
# ----------------------------
company_name = "Cosimo Investment Group GmbH"
company_street = "Stapeltor 8"
company_zip_city = "47051 Duisburg"
company_phone = "T +49 203 92960-0"
company_web = "www.cosimo-group.de"
company_email = "info@cosimo-group.de"
company_register = "Amtsgericht Duisburg - HRB 7035"


# ----------------------------
# Header shell
# ----------------------------
logo_path_ui = get_logo_path_ui()

st.markdown('<div class="cos-shell">', unsafe_allow_html=True)

hL, hR = st.columns([1.55, 0.45], gap="large")

with hL:
    st.markdown('<div class="cos-header">', unsafe_allow_html=True)
    st.markdown(
        """
        <div>
          <div class="cos-title">Cosimo Exposé Studio</div>
          <div class="cos-sub">Enterprise-Expos • Strukturierter Wizard • Export als PPTX</div>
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


# ----------------------------
# Session init helper + card helpers
# ----------------------------
def ss_init(key: str, value):
    if key not in st.session_state:
        st.session_state[key] = value


def card_start(title: str, desc: str = ""):
    st.markdown("<div class='cos-card'>", unsafe_allow_html=True)
    st.markdown(f"<div class='cos-card-title'>{title}</div>", unsafe_allow_html=True)
    if desc:
        st.markdown(f"<div class='cos-card-desc'>{desc}</div>", unsafe_allow_html=True)


def card_end():
    st.markdown("</div>", unsafe_allow_html=True)


# ----------------------------
# Mini-Fix: try_build_map_with_fallback (mit Overlay 1-6 + Zielscheibe)
# (Falls du die Funktion oben schon hast: diese Version überschreibt sie sauber)
# ----------------------------
def try_build_map_with_fallback(
    lat: float,
    lng: float,
    zoom: int,
    pois: List[Dict],
    show_distances: bool,
) -> BytesIO:
    try:
        base = mapbox_static_image(center=f"{lat},{lng}", zoom=int(zoom), size="640x360", scale=2)
        # Zielscheibe + optional 1-6
        if show_distances:
            return overlay_markers_on_static_map(
                base,
                center_lat=lat,
                center_lng=lng,
                zoom=int(zoom),
                pois=pois or [],
                show_poi_badges=True,
                project_color=(224, 5, 24, 255),
            )
        return overlay_target_on_static_map(
            base,
            center_lat=lat,
            center_lng=lng,
            zoom=int(zoom),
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
# Step 1 - Adresse & Basis + Karten-Zoom + Marker-Schalter
# ============================================================
ss_init("expose_type", "Bank")
ss_init("street_full", "Babelsberger Straße 30/32")
ss_init("city", "Potsdam")
ss_init("district", "Stadtmitte")
ss_init("projektart", "Neubau - Mixed Use")
ss_init("project_status", "Neubauprojekt")

ss_init("macro_zoom", 9)
ss_init("micro_zoom", 17)
ss_init("macro_show_markers", True)
ss_init("micro_show_markers", True)

if st.session_state.step == 1:
    card_start("Adresse & Basis", "Zentrale Projektdaten für die Titelseiten und Karten.")
    a1, a3, a4 = st.columns([1.55, 1.0, 1.0], gap="large")
    with a1:
        st.session_state.street_full = st.text_input(
            "Straße inkl. Hausnummer",
            value=st.session_state.street_full,
        )
    with a3:
        st.session_state.city = st.text_input("Stadt", value=st.session_state.city)
    with a4:
        st.session_state.district = st.text_input(
            "Stadtteil/Bezirk",
            value=st.session_state.district,
        )

    st.session_state.projektart = st.text_input(
        "Projektart (Titel)",
        value=st.session_state.projektart,
    )
    st.session_state.project_status = st.selectbox(
        "Projektstatus",
        options=["Neubauprojekt", "Bestandsprojekt"],
        index=0 if st.session_state.project_status == "Neubauprojekt" else 1,
    )
    card_end()

    card_start(
        "Karten-Einstellung",
        "Zoom + optionale Distanzpunkte. Die Zielscheibe (Standort) wird immer angezeigt.",
    )
    z1, z2 = st.columns([1, 1], gap="large")
    with z1:
        st.session_state.macro_zoom = st.slider(
            "Makrolage: Zoom (weiter weg = kleinere Zahl)",
            min_value=4,
            max_value=16,
            value=int(st.session_state.macro_zoom),
        )
    with z2:
        st.session_state.micro_zoom = st.slider(
            "Mikrolage: Zoom (näher dran = größere Zahl)",
            min_value=12,
            max_value=20,
            value=int(st.session_state.micro_zoom),
        )

    c1, c2 = st.columns([1, 1], gap="large")
    with c1:
        st.session_state.macro_show_markers = st.checkbox(
            "Makrolage: Distanzen anzeigen (1-6)",
            value=bool(st.session_state.macro_show_markers),
        )
    with c2:
        st.session_state.micro_show_markers = st.checkbox(
            "Mikrolage: Distanzen anzeigen (1-6)",
            value=bool(st.session_state.micro_show_markers),
        )
    card_end()

    card_start("Karten-Vorschau", "Vorschau entspricht der PowerPoint (Mapbox + Overlay).")
    try:
        lat, lng, _ = geocode(full_address_for_maps(st.session_state.street_full, st.session_state.city))
        macro_pois = pick_pois_for_macro(lat, lng)
        micro_pois = pick_pois_for_micro(lat, lng)

        pL, pR = st.columns([1, 1], gap="large")

        with pL:
            st.markdown("<div class='small-muted'><b>Makrolage</b></div>", unsafe_allow_html=True)
            m = try_build_map_with_fallback(
                lat,
                lng,
                zoom=int(st.session_state.macro_zoom),
                pois=macro_pois,
                show_distances=bool(st.session_state.macro_show_markers),
            )
            st.image(m, use_container_width=True)
            if macro_pois:
                dist_rows = [
                    {"Nr.": i + 1, "Ort": (p.get("name") or "—"), "Distanz": dist_fmt(p.get("distance_m"))}
                    for i, p in enumerate(macro_pois[:6])
                ]
                st.table(dist_rows)

        with pR:
            st.markdown("<div class='small-muted'><b>Mikrolage</b></div>", unsafe_allow_html=True)
            mi = try_build_map_with_fallback(
                lat,
                lng,
                zoom=int(st.session_state.micro_zoom),
                pois=micro_pois,
                show_distances=bool(st.session_state.micro_show_markers),
            )
            st.image(mi, use_container_width=True)
            if micro_pois:
                dist_rows = [
                    {"Nr.": i + 1, "Ort": (p.get("name") or "—"), "Distanz": dist_fmt(p.get("distance_m"))}
                    for i, p in enumerate(micro_pois[:6])
                ]
                st.table(dist_rows)

        # 3D Preview nur bei Bestand
        if st.session_state.project_status == "Bestandsprojekt":
            st.markdown("<div class='small-muted'><b>3D-Umgebungsansicht</b></div>", unsafe_allow_html=True)
            try:
                z3d = max(16, min(17, int(st.session_state.micro_zoom)))
                map3d_preview = mapbox_static_image_3d(
                    center=f"{lat},{lng}",
                    zoom=z3d,
                    bearing=30,
                    pitch=55,
                    size="640x360",
                    scale=2,
                    style="streets-v12",
                )
                map3d_preview = overlay_target_on_static_map(
                    map3d_preview,
                    lat,
                    lng,
                    zoom=z3d,
                    project_color=(224, 5, 24, 255),
                )
            except Exception:
                map3d_preview = _make_map_placeholder_png("3D-Karte aktuell nicht verfügbar.", w=1280, h=720)
            st.image(map3d_preview, use_container_width=True)

    except Exception as e:
        st.error(f"Karten-Vorschau nicht möglich: {e}")
    card_end()
# ============================================================
# TEIL 7B/7D — Step 2 (Tabelle / Eckdaten) + Helpers + UI
# ============================================================

# ============================================================
# Step 2 - Tabelle / Eckdaten (Kürzel) + BGF o.i./u.i. + GRZ/GFZ + freie Fußnote
# ============================================================
ss_init("site_area_m2", 0.0)         # Grundstücksfläche
ss_init("site_coverage_m2", 0.0)     # Grundfläche (überbaute Fläche) -> GRZ
ss_init("gross_floor_area_m2", 0.0)  # Geschossfläche -> GFZ
ss_init("free_footnote", "")         # frei editierbar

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
    "WE": {"bgf_oi": 3100.0, "bgf_ui": 120.0, "nf": 2600.0, "qty": 48, "bill": "pro_m2", "rate": 15.5, "marker": ""},
    "GE": {"bgf_oi": 1350.0, "bgf_ui": 90.0,  "nf": 1100.0, "qty": 5,  "bill": "pro_m2", "rate": 18.0, "marker": ""},
    "ST_oi": {"bgf_oi": 140.0, "bgf_ui": 0.0, "nf": 0.0,    "qty": 40, "bill": "pro_einheit", "rate": 65.0, "marker": ""},
}

ss_init(
    "unit_data",
    {
        u["id"]: {
            "code": u["code"],
            "label": u["label"],
            "bgf_oi": float(DEFAULT_UNIT_VALUES.get(u["id"], {}).get("bgf_oi", 0.0)),
            "bgf_ui": float(DEFAULT_UNIT_VALUES.get(u["id"], {}).get("bgf_ui", 0.0)),
            "nf": float(DEFAULT_UNIT_VALUES.get(u["id"], {}).get("nf", 0.0)),
            "qty": int(DEFAULT_UNIT_VALUES.get(u["id"], {}).get("qty", 0)),
            "bill": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("bill", "pro_einheit"),
            "rate": float(DEFAULT_UNIT_VALUES.get(u["id"], {}).get("rate", 0.0)),
            "marker": str(DEFAULT_UNIT_VALUES.get(u["id"], {}).get("marker", "")),
        }
        for u in UNIT_PRESETS
    },
)

BILLING = {
    "pro_einheit": "NM pro Einheit/Monat (€)",
    "pro_m2": "NM pro m²/Monat (€)",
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
        nm_month = (nf * rate) if (nf and rate) else 0.0
        nm_unit = (nm_month / qty) if qty else 0.0
        nm_m2 = rate
    else:  # pro_einheit
        nm_month = (qty * rate) if (qty and rate) else 0.0
        nm_unit = rate
        nm_m2 = (nm_month / nf) if nf else 0.0

    nme_pa = nm_month * 12.0

    return {
        "code": code,
        "label": label,
        "marker": marker,
        "bgf_oi": bgf_oi,
        "bgf_ui": bgf_ui,
        "bgf_total": bgf_total,
        "nf": nf,
        "qty": qty,
        "bill": bill,
        "rate": rate,
        "nm_month": nm_month,
        "nm_unit": nm_unit,
        "nm_m2": nm_m2,
        "nme_pa": nme_pa,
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
        "NME p.a.",
    ]
    rows = [header]

    sum_bgf = 0.0
    sum_nf = 0.0
    sum_nm_month = 0.0
    sum_nme = 0.0

    for u in UNIT_PRESETS:
        uid = u["id"]
        if uid not in (st.session_state.active_units or []):
            continue

        row = st.session_state.unit_data.get(uid, {})
        if not row:
            continue

        calc = compute_row(row)

        sum_bgf += calc["bgf_total"]
        sum_nf += calc["nf"]
        sum_nm_month += calc["nm_month"]
        sum_nme += calc["nme_pa"]

        label = f"{calc['code']} - {calc['label']}"
        if calc["marker"]:
            label += f" ({calc['marker']})"

        rows.append(
            [
                label,
                num_de(calc["bgf_oi"], 0),
                num_de(calc["bgf_ui"], 0),
                num_de(calc["bgf_total"], 0),
                num_de(calc["nf"], 0),
                num_de(calc["qty"], 0),
                euro(calc["nm_month"], 0),
                euro(calc["nm_unit"], 0),
                euro(calc["nm_m2"], 2),
                euro(calc["nme_pa"], 0),
            ]
        )

    rows.append(
        [
            "Summe",
            "",
            "",
            num_de(sum_bgf, 0),
            num_de(sum_nf, 0),
            "",
            euro(sum_nm_month, 0),
            "",
            "",
            euro(sum_nme, 0),
        ]
    )

    totals = {
        "sum_bgf": float(sum_bgf),
        "sum_nf": float(sum_nf),
        "sum_nm_month": float(sum_nm_month),
        "sum_nme": float(sum_nme),
    }
    return rows, totals


def build_company_lines_for_businesscard(managing_director: str) -> List[str]:
    lines: List[str] = []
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

    grz = (
        safe_div(float(st.session_state.site_coverage_m2 or 0.0), float(st.session_state.site_area_m2 or 0.0))
        if float(st.session_state.site_area_m2 or 0.0)
        else 0.0
    )
    gfz = (
        safe_div(float(st.session_state.gross_floor_area_m2 or 0.0), float(st.session_state.site_area_m2 or 0.0))
        if float(st.session_state.site_area_m2 or 0.0)
        else 0.0
    )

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
        "für die Exposé-Seite \"Vorhabensbeschreibung / Eckdaten\". "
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
        "Schreibe einen kurzen, bankfähigen Zusatzabsatz (max. 70-90 Wörter) "
        "zur Unternehmensbeschreibung. Keine Bulletpoints. Keine erfundenen Zahlen. "
        "Neutral, seriös, passend für ein Immobilien-Exposé.\n\n"
        f"Daten:\n{facts}"
    )
    return sanitize_ai(ai_text(prompt), max_chars=900)


# ============================================================
# Step 2 UI
# ============================================================
if st.session_state.step == 2:
    card_start("Tabelle / Eckdaten", "Nutzungen auswählen, dann Werte pflegen. Ausgabe wird bankfähig formatiert.")

    st.markdown("<div class='pill'>Nutzungen</div>", unsafe_allow_html=True)
    cols = st.columns(4, gap="small")

    unit_ids = [u["id"] for u in UNIT_PRESETS]
    selected = set(st.session_state.active_units or [])

    # kompakte Checkbox Grid
    for idx, u in enumerate(UNIT_PRESETS):
        with cols[idx % 4]:
            checked = st.checkbox(
                f"{u['code']} – {u['label']}",
                value=(u["id"] in selected),
                key=f"unit_select_{u['id']}",
            )
            if checked:
                selected.add(u["id"])
            else:
                selected.discard(u["id"])

    st.session_state.active_units = [uid for uid in unit_ids if uid in selected]

    st.markdown("<div class='cos-divider'></div>", unsafe_allow_html=True)
    st.markdown("<div class='pill'>Grundstück / Kennzahlen</div>", unsafe_allow_html=True)

    g1, g2, g3 = st.columns([1, 1, 1], gap="large")
    with g1:
        st.session_state.site_area_m2 = st.number_input(
            "Grundstücksfläche (m²)",
            min_value=0.0,
            value=float(st.session_state.site_area_m2 or 0.0),
            step=10.0,
        )
    with g2:
        st.session_state.site_coverage_m2 = st.number_input(
            "Grundfläche / überbaute Fläche (m²)",
            min_value=0.0,
            value=float(st.session_state.site_coverage_m2 or 0.0),
            step=10.0,
        )
    with g3:
        st.session_state.gross_floor_area_m2 = st.number_input(
            "Geschossfläche (m²) (für GFZ)",
            min_value=0.0,
            value=float(st.session_state.gross_floor_area_m2 or 0.0),
            step=10.0,
        )

    st.markdown("<div class='cos-divider'></div>", unsafe_allow_html=True)
    st.markdown("<div class='pill'>Positionen</div>", unsafe_allow_html=True)

    for u in UNIT_PRESETS:
        uid = u["id"]
        if uid not in (st.session_state.active_units or []):
            continue

        row = st.session_state.unit_data.get(uid, {})
        st.markdown(f"**{u['code']} – {u['label']}**")

        r1, r2, r3, r4 = st.columns([1, 1, 1, 1], gap="small")
        with r1:
            row["bgf_oi"] = st.number_input(
                f"BGF o.i. (m²) – {u['code']}",
                min_value=0.0,
                value=float(row.get("bgf_oi") or 0.0),
                step=10.0,
                key=f"bgf_oi_{uid}",
            )
        with r2:
            row["bgf_ui"] = st.number_input(
                f"BGF u.i. (m²) – {u['code']}",
                min_value=0.0,
                value=float(row.get("bgf_ui") or 0.0),
                step=10.0,
                key=f"bgf_ui_{uid}",
            )
        with r3:
            row["nf"] = st.number_input(
                f"NF (m²) – {u['code']}",
                min_value=0.0,
                value=float(row.get("nf") or 0.0),
                step=10.0,
                key=f"nf_{uid}",
            )
        with r4:
            row["qty"] = st.number_input(
                f"Anzahl – {u['code']}",
                min_value=0,
                value=int(row.get("qty") or 0),
                step=1,
                key=f"qty_{uid}",
            )

        r5, r6, r7 = st.columns([1.15, 1.0, 0.85], gap="small")
        with r5:
            row["bill"] = st.selectbox(
                f"Abrechnung – {u['code']}",
                options=["pro_einheit", "pro_m2"],
                index=0 if (row.get("bill") == "pro_einheit") else 1,
                format_func=lambda k: BILLING.get(k, k),
                key=f"bill_{uid}",
            )
        with r6:
            row["rate"] = st.number_input(
                f"Satz (€) – {u['code']}",
                min_value=0.0,
                value=float(row.get("rate") or 0.0),
                step=0.5,
                key=f"rate_{uid}",
            )
        with r7:
            row["marker"] = st.text_input(
                f"Marker (optional) – {u['code']}",
                value=str(row.get("marker") or ""),
                key=f"marker_{uid}",
            )

        st.session_state.unit_data[uid] = row
        st.markdown(
            "<hr style='border:none;border-top:1px solid rgba(0,0,0,0.06);margin:10px 0 14px 0;'>",
            unsafe_allow_html=True,
        )

    st.session_state.free_footnote = st.text_area(
        "Fußnote(n) (frei)",
        value=st.session_state.free_footnote,
        height=90,
    )

    # Preview Tabelle
    rows_preview, _totals_preview = build_table_rows_kurzeln()
    st.markdown("<div class='cos-divider'></div>", unsafe_allow_html=True)
    st.markdown("<div class='pill'>Preview</div>", unsafe_allow_html=True)
    st.dataframe(rows_preview, use_container_width=True)

    card_end()
# ============================================================
# TEIL 7C/7D — Step 3 (Bilder) + PPTX BUILD (Teil 1: Setup + Slides 1–5 + optional 3D/Flur)
# ============================================================

# ============================================================
# Step 3 - Bilder (Minimal-Upload UI)
# ============================================================
ss_init("deckbild", None)
ss_init("visu_imgs", [])
ss_init("flurkarte", None)
ss_init("bauten_imgs", [])
ss_init("floorplans", [])
ss_init("bautenstand_text", "")
ss_init("gallery_title_choice", "Bilder aktueller Bautenstand")

if st.session_state.step == 3:
    card_start("Bilder", "Uploads für Deckblatt, Visualisierungen, Flurkarte, Bautenstand und Grundrisse.")

    st.session_state.deckbild = st.file_uploader(
        "Deckblattbild",
        type=["png", "jpg", "jpeg"],
        key="u_deckbild",
    )

    st.session_state.visu_imgs = st.file_uploader(
        "Visualisierungen (mehrere)",
        type=["png", "jpg", "jpeg"],
        accept_multiple_files=True,
        key="u_visus",
    )

    st.session_state.flurkarte = st.file_uploader(
        "Aktuelle Flurkarte",
        type=["png", "jpg", "jpeg"],
        key="u_flur",
    )

    st.session_state.bauten_imgs = st.file_uploader(
        "Bautenstand (mehrere)",
        type=["png", "jpg", "jpeg"],
        accept_multiple_files=True,
        key="u_bauten",
    )

    st.session_state.floorplans = st.file_uploader(
        "Grundrisse (mehrere)",
        type=["png", "jpg", "jpeg"],
        accept_multiple_files=True,
        key="u_floor",
    )

    st.session_state.bautenstand_text = st.text_input(
        "Titel für Bautenstand-Slides (optional)",
        value=st.session_state.bautenstand_text,
    )

    st.session_state.gallery_title_choice = st.selectbox(
        "Standard-Titel Bautenstand (wenn oben leer)",
        options=[
            "Bilder aktueller Bautenstand",
            "Baufortschritt",
            "Aktueller Projektstand",
            "Bestand / Baustelle",
        ],
        index=0,
    )

    card_end()


# ============================================================
# PPTX BUILD (Teil 1 + Teil 7D integriert)
# ============================================================
def build_pptx() -> Tuple[BytesIO, str]:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    W, H = 13.333, 7.5

    THEME = {
        "font": "Segoe UI",
        "colors": {
            "bg": RGBColor(246, 246, 244),
            "surface": RGBColor(255, 255, 255),
            "soft": RGBColor(242, 242, 240),
            "line": RGBColor(226, 226, 224),
            "charcoal": RGBColor(17, 17, 17),
            "muted": RGBColor(104, 104, 104),
            "red": RGBColor(224, 5, 24),
            "ink": RGBColor(32, 32, 32),
        },
        "sizes": {
            "h1": 36,
            "h2": 24,
            "h3": 17,
            "body": 11,
            "meta": 9.4,
            "kpi": 26,
        },
        "spacing": {
            "xs": 0.05,
            "sm": 0.12,
            "md": 0.22,
            "lg": 0.36,
            "xl": 0.52,
            "xxl": 0.86,
        },
    }

    logo_png = build_logo_png()
    org_diagram_global = load_org_diagram()

    nowb = datetime.now(ZoneInfo("Europe/Berlin"))
    stand_val = nowb.strftime("%d.%m.%Y")

    GRID_COLS = 12
    GRID_MARGIN = 0.85
    GRID_GUTTER = 0.20
    COL_W = (W - 2 * GRID_MARGIN - GRID_GUTTER * (GRID_COLS - 1)) / GRID_COLS

    def col(col_index: int, span: int = 1) -> Tuple[float, float]:
        x = GRID_MARGIN + (col_index - 1) * (COL_W + GRID_GUTTER)
        w = (COL_W * span) + GRID_GUTTER * (span - 1)
        return x, w

    def safe_text(value: str, fallback: str = "—") -> str:
        txt = (value or "").strip()
        return txt if txt else fallback

    def format_location(district: str, city: str) -> str:
        parts = [p for p in [district, city] if (p or "").strip()]
        return ", ".join(parts) if parts else "—"

    def draw_header_minimal(slide, title: str, subtitle: str = ""):
        set_bg(slide, THEME["colors"]["bg"])
        add_textbox(
            slide,
            GRID_MARGIN,
            0.55,
            W - 2 * GRID_MARGIN,
            0.50,
            title,
            size=THEME["sizes"]["h2"],
            bold=True,
            color=THEME["colors"]["charcoal"],
            align=PP_ALIGN.LEFT,
            v_anchor=MSO_ANCHOR.TOP,
            font_name=THEME["font"],
        )
        if subtitle:
            add_textbox(
                slide,
                GRID_MARGIN,
                1.02,
                W - 2 * GRID_MARGIN,
                0.32,
                subtitle,
                size=THEME["sizes"]["meta"],
                color=THEME["colors"]["muted"],
                align=PP_ALIGN.LEFT,
                v_anchor=MSO_ANCHOR.TOP,
                font_name=THEME["font"],
            )

    def draw_section_label(slide, text: str, x: float, y: float, w: float, h: float):
        add_textbox(
            slide,
            x,
            y,
            w,
            h,
            (text or "").upper(),
            size=8.8,
            bold=True,
            color=THEME["colors"]["muted"],
            align=PP_ALIGN.LEFT,
            v_anchor=MSO_ANCHOR.MIDDLE,
            font_name=THEME["font"],
        )

    def draw_footer_minimal(slide, page_no: int, project_name: Optional[str] = None):
        label = f"{project_name} · {page_no}" if project_name else f"Seite {page_no}"
        add_textbox(
            slide,
            GRID_MARGIN,
            H - 0.42,
            W - 2 * GRID_MARGIN,
            0.22,
            label,
            size=8.6,
            color=THEME["colors"]["muted"],
            align=PP_ALIGN.RIGHT,
            v_anchor=MSO_ANCHOR.MIDDLE,
            font_name=THEME["font"],
        )

    def draw_brand_exclamation(slide, center_x: float, center_y: float, height: float, opacity: float):
        bar_h = height * 0.62
        bar_w = height * 0.08
        dot_size = height * 0.10

        top_y = center_y - (height / 2.0)
        bar_x = center_x - (bar_w / 2.0)
        dot_x = center_x - (dot_size / 2.0)
        dot_y = top_y + bar_h + dot_size * 0.35

        bar = rect(slide, bar_x, top_y, bar_w, bar_h, fill=THEME["colors"]["red"], line=THEME["colors"]["red"], lw=0)
        dot = rect(slide, dot_x, dot_y, dot_size, dot_size, fill=THEME["colors"]["red"], line=THEME["colors"]["red"], lw=0)

        _set_shape_fill_transparency(bar, alpha=opacity)
        _set_shape_fill_transparency(dot, alpha=opacity)

    def draw_organigram(slide, x: float, y: float, w: float, h: float):
        if not org_diagram_global:
            return
        add_picture(slide, org_diagram_global, x, y, w, h)

    def card(slide, x, y, w, h, fill=None, line=None, lw=1):
        return rect(
            slide,
            x,
            y,
            w,
            h,
            fill=fill or THEME["colors"]["surface"],
            line=line or THEME["colors"]["line"],
            lw=lw,
        )

    def add_bottom_gradient(slide, x: float, y: float, w: float, h: float):
        steps = 6
        for i in range(steps):
            seg_h = h / steps
            seg_y = y + (i * seg_h)
            box = rect(slide, x, seg_y, w, seg_h, fill=THEME["colors"]["charcoal"], line=THEME["colors"]["charcoal"], lw=0)
            alpha = 0.05 + (i * 0.08)
            _set_shape_fill_transparency(box, alpha=alpha)

    def draw_image_hero(slide, img, x, y, w, h, overlay: bool = False):
        add_picture(
            slide,
            img,
            x,
            y,
            w,
            h,
            placeholder_text="Kein Bild verfügbar.",
            placeholder_color=THEME["colors"]["muted"],
        )
        if overlay:
            add_bottom_gradient(slide, x, y + (h * 0.45), w, h * 0.55)

    def draw_chips(slide, items: List[str], x: float, y: float, w: float, h: float):
        if not items:
            return
        gap = 0.10
        chip_h = 0.34
        cur_x = x
        cur_y = y
        for item in items:
            label = trim_to_sentence(item, 24)
            chip_w = min(w, 0.22 + (len(label) * 0.09))
            if cur_x + chip_w > x + w:
                cur_x = x
                cur_y += chip_h + gap
                if cur_y + chip_h > y + h:
                    break
            card(slide, cur_x, cur_y, chip_w, chip_h, fill=THEME["colors"]["soft"], line=THEME["colors"]["line"], lw=0.6)
            add_textbox(
                slide,
                cur_x + 0.10,
                cur_y + 0.06,
                chip_w - 0.20,
                chip_h - 0.12,
                label,
                size=8.6,
                bold=True,
                color=THEME["colors"]["charcoal"],
                font_name=THEME["font"],
            )
            cur_x += chip_w + gap

    # ✅ FIX 1: draw_cards_grid ist INNERHALB build_pptx (hat Zugriff auf THEME + card)
    def draw_cards_grid(slide, cards_data, x, y, w, h, cols: int = 3):
        gap = THEME["spacing"]["md"]
        cols = max(2, min(cols, 3))
        rows = max(1, math.ceil(len(cards_data or []) / cols))

        cell_w = (w - gap * (cols - 1)) / cols
        cell_h = (h - gap * (rows - 1)) / rows

        for i, item in enumerate(cards_data or []):
            if not item:
                title, body = "", "—"
            elif isinstance(item, (list, tuple)) and len(item) >= 2:
                title = "" if item[0] is None else str(item[0])
                body = "" if item[1] is None else str(item[1])
            else:
                title, body = str(item), "—"

            r = i // cols
            c = i % cols
            cx = x + c * (cell_w + gap)
            cy = y + r * (cell_h + gap)

            card(slide, cx, cy, cell_w, cell_h)

            add_textbox(
                slide,
                cx + 0.18,
                cy + 0.16,
                cell_w - 0.36,
                0.34,
                title,
                size=10.2,
                bold=True,
                color=THEME["colors"]["charcoal"],
                font_name=THEME["font"],
            )

            add_text_autofit(
                slide,
                cx + 0.18,
                cy + 0.54,
                cell_w - 0.36,
                cell_h - 0.72,
                body,
                start_size=9.2,
                min_size=7.2,
                color=THEME["colors"]["muted"],
                align=PP_ALIGN.LEFT,
                v_anchor=MSO_ANCHOR.MIDDLE,
                font_name=THEME["font"],
            )

    # ✅ FIX 2: draw_distance_list ist NICHT in draw_cards_grid verschachtelt
    def draw_distance_list(slide, items: List[Dict], x: float, y: float, w: float, h: float):
        items = (items or [])[:6]
        if not items:
            card(slide, x, y, w, h)
            add_textbox(
                slide,
                x + 0.16,
                y + 0.16,
                w - 0.32,
                h - 0.32,
                "Keine Standorte gefunden",
                size=10.0,
                color=THEME["colors"]["muted"],
                align=PP_ALIGN.CENTER,
                v_anchor=MSO_ANCHOR.MIDDLE,
                font_name=THEME["font"],
            )
            return

        colsN = 2 if len(items) > 3 else 1
        rowsN = int(math.ceil(len(items) / colsN))
        gap = 0.12
        cell_w = (w - gap * (colsN - 1)) / colsN
        cell_h = (h - gap * (rowsN - 1)) / rowsN

        for idx, p in enumerate(items, start=1):
            r = (idx - 1) // colsN
            c = (idx - 1) % colsN
            cx = x + c * (cell_w + gap)
            cy = y + r * (cell_h + gap)

            card(slide, cx, cy, cell_w, cell_h, fill=THEME["colors"]["surface"], line=THEME["colors"]["line"], lw=0.8)

            badge = slide.shapes.add_shape(
                MSO_SHAPE.OVAL,
                Inches(cx + 0.16), Inches(cy + 0.16),
                Inches(0.28), Inches(0.28)
            )
            badge.fill.solid()
            badge.fill.fore_color.rgb = THEME["colors"]["surface"]
            badge.line.color.rgb = THEME["colors"]["red"]
            badge.line.width = Pt(1.1)

            add_textbox(
                slide,
                cx + 0.16,
                cy + 0.16,
                0.28,
                0.28,
                str(idx),
                size=9.2,
                bold=True,
                color=THEME["colors"]["charcoal"],
                align=PP_ALIGN.CENTER,
                v_anchor=MSO_ANCHOR.MIDDLE,
                font_name=THEME["font"],
            )

            name = trim_to_sentence((p.get("name") or "").strip() or "—", 48)
            label = trim_to_sentence((p.get("label") or "").strip(), 30)
            dist = dist_fmt(p.get("distance_m"))

            add_text_autofit_compact(
                slide,
                cx + 0.52,
                cy + 0.10,
                cell_w - 0.68,
                cell_h * 0.45,
                name,
                start_size=9.2,
                min_size=7.0,
                color=THEME["colors"]["charcoal"],
                bold=True,
                align=PP_ALIGN.LEFT,
                font_name=THEME["font"],
            )
            add_text_autofit_compact(
                slide,
                cx + 0.52,
                cy + cell_h * 0.48,
                cell_w - 0.68,
                cell_h * 0.30,
                label or "—",
                start_size=8.0,
                min_size=6.6,
                color=THEME["colors"]["muted"],
                align=PP_ALIGN.LEFT,
                font_name=THEME["font"],
            )
            add_text_autofit_compact(
                slide,
                cx + 0.52,
                cy + cell_h * 0.72,
                cell_w - 0.68,
                cell_h * 0.24,
                dist or "—",
                start_size=8.2,
                min_size=6.6,
                color=THEME["colors"]["charcoal"],
                align=PP_ALIGN.LEFT,
                font_name=THEME["font"],
            )

    # ---- Inputs / session values ----
    deckbild = st.session_state.get("deckbild", None)
    visu_imgs = st.session_state.get("visu_imgs", [])
    flurkarte = st.session_state.get("flurkarte", None)
    bauten_imgs = st.session_state.get("bauten_imgs", [])
    floorplans = st.session_state.get("floorplans", [])

    deck_buf = image_fill_box_no_round(deckbild, 3200, 2100) if deckbild else None
    visu_list_uploads = uniq_by_content([u for u in (visu_imgs or []) if u])
    all_visus = visu_list_uploads[:]

    managing_director = "Geschäftsführer: Dipl.-Ing. Oral Coskun"

    # Totals aus Step 2
    rows_table, totals = build_table_rows_kurzeln()
    sum_bgf = float(totals["sum_bgf"] or 0.0)
    sum_nf = float(totals["sum_nf"] or 0.0)
    total_month = float(totals["sum_nm_month"] or 0.0)
    total_year = float(totals["sum_nme"] or 0.0)
    footnote_free = (st.session_state.get("free_footnote") or "").strip()

    try:
        desc_text = build_project_description_text_kurzeln()
    except Exception:
        desc_text = ""
    summary_text = trim_to_sentence((desc_text or "").replace("\n", " "), 520)

    project_status = st.session_state.get("project_status", "Neubauprojekt")
    is_bestand = (project_status == "Bestandsprojekt")
    map3d_img = None

    # Maps + POIs
    try:
        lat, lng, _ = geocode(full_address_for_maps(st.session_state.street_full, st.session_state.city))
        macro_pois = pick_pois_for_macro(lat, lng)
        micro_pois = pick_pois_for_micro(lat, lng)

        macro_map = try_build_map_with_fallback(
            lat, lng,
            zoom=int(st.session_state.macro_zoom),
            pois=macro_pois,
            show_distances=bool(st.session_state.macro_show_markers),
        )
        micro_map = try_build_map_with_fallback(
            lat, lng,
            zoom=int(st.session_state.micro_zoom),
            pois=micro_pois,
            show_distances=bool(st.session_state.micro_show_markers),
        )

        if is_bestand:
            try:
                z3d = max(16, min(17, int(st.session_state.micro_zoom)))
                map3d_img = mapbox_static_image_3d(
                    center=f"{lat},{lng}",
                    zoom=z3d,
                    bearing=30,
                    pitch=55,
                    size="1024x576",
                    scale=2,
                    style="streets-v12",
                )
                map3d_img = overlay_target_on_static_map(
                    map3d_img,
                    lat,
                    lng,
                    zoom=z3d,
                    project_color=(224, 5, 24, 255),
                )
            except Exception:
                try:
                    map3d_img = mapbox_static_image(center=f"{lat},{lng}", zoom=16, size="1024x576", scale=2)
                    map3d_img = overlay_target_on_static_map(
                        map3d_img,
                        lat,
                        lng,
                        zoom=16,
                        project_color=(224, 5, 24, 255),
                    )
                except Exception:
                    map3d_img = _make_map_placeholder_png("3D-Karte aktuell nicht verfügbar.", w=1600, h=900)

    except Exception:
        lat, lng = 0.0, 0.0
        macro_pois, micro_pois = [], []
        macro_map = _make_map_placeholder_png("Karte aktuell nicht verfügbar.", w=1280, h=720)
        micro_map = _make_map_placeholder_png("Karte aktuell nicht verfügbar.", w=1280, h=720)
        if is_bestand:
            map3d_img = _make_map_placeholder_png("3D-Karte aktuell nicht verfügbar.", w=1600, h=900)

    # ---------------------------------------------------------
    # Slide 1 - Cover
    # ---------------------------------------------------------
    page_no = 1
    s1 = prs.slides.add_slide(prs.slide_layouts[6])

    if deck_buf:
        draw_image_hero(s1, deck_buf, 0, 0, W, H, overlay=True)
    else:
        set_bg(s1, THEME["colors"]["bg"])
        card(s1, GRID_MARGIN, 1.20, W - 2 * GRID_MARGIN, 4.80, fill=THEME["colors"]["surface"], line=THEME["colors"]["line"])

    deco = rect(s1, W - 0.90, 0.80, 0.05, H - 1.60, fill=THEME["colors"]["red"], line=THEME["colors"]["red"], lw=0)
    _set_shape_fill_transparency(deco, alpha=0.12)

    draw_brand_exclamation(s1, W * 0.78, H * 0.45, H * 0.70, 0.12)

    if logo_png:
        add_logo(s1, logo_png, slide_w=W, x_override=GRID_MARGIN, y_override=0.35, w_override=1.40, h_override=0.50)

    cover_title = trim_to_sentence(safe_text(st.session_state.projektart), 64)
    cover_address = trim_to_sentence(safe_text(st.session_state.street_full), 58)
    cover_location = format_location(st.session_state.district, st.session_state.city)

    add_textbox(
        s1,
        GRID_MARGIN,
        H - 2.60,
        W - 2 * GRID_MARGIN,
        0.90,
        cover_title,
        size=THEME["sizes"]["h1"],
        bold=True,
        color=THEME["colors"]["surface"] if deck_buf else THEME["colors"]["charcoal"],
        font_name=THEME["font"],
    )
    add_textbox(
        s1,
        GRID_MARGIN,
        H - 1.70,
        W - 2 * GRID_MARGIN,
        0.40,
        cover_address,
        size=THEME["sizes"]["h3"],
        bold=True,
        color=THEME["colors"]["surface"] if deck_buf else THEME["colors"]["ink"],
        font_name=THEME["font"],
    )
    add_textbox(
        s1,
        GRID_MARGIN,
        H - 1.20,
        W - 2 * GRID_MARGIN,
        0.30,
        cover_location,
        size=THEME["sizes"]["meta"],
        color=THEME["colors"]["surface"] if deck_buf else THEME["colors"]["muted"],
        font_name=THEME["font"],
    )
    add_textbox(
        s1,
        GRID_MARGIN,
        H - 0.86,
        W - 2 * GRID_MARGIN,
        0.24,
        f"Stand: {stand_val}",
        size=THEME["sizes"]["meta"],
        color=THEME["colors"]["surface"] if deck_buf else THEME["colors"]["muted"],
        font_name=THEME["font"],
    )
    page_no += 1

    # ---------------------------------------------------------
    # Slide 2 - Vorhabensbeschreibung
    # ---------------------------------------------------------
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s2, THEME["colors"]["bg"])

    left_x, left_w = col(1, 4)
    right_x, right_w = col(5, 8)

    draw_section_label(s2, "Vorhabensbeschreibung", left_x, 0.80, left_w, 0.30)
    add_textbox(
        s2,
        left_x,
        1.12,
        left_w,
        0.70,
        "Vorhabensbeschreibung",
        size=THEME["sizes"]["h2"],
        bold=True,
        color=THEME["colors"]["charcoal"],
        font_name=THEME["font"],
    )

    card(s2, right_x, 0.95, right_w, 5.80)
    desc_body = trim_to_sentence(summary_text or "—", 820)
    add_text_autofit(
        s2,
        right_x + 0.28,
        1.10,
        right_w - 0.56,
        5.40,
        desc_body,
        start_size=11.0,
        min_size=8.0,
        color=THEME["colors"]["charcoal"],
        align=PP_ALIGN.JUSTIFY,
        v_anchor=MSO_ANCHOR.MIDDLE,
        font_name=THEME["font"],
    )

    draw_footer_minimal(s2, page_no, st.session_state.projektart)
    draw_brand_exclamation(s2, W - 0.60, 0.60, 0.60, 0.18)
    draw_organigram(s2, GRID_MARGIN, H - 1.02, 2.10, 0.60)
    page_no += 1

    # ---------------------------------------------------------
    # Slide 3 - Eckdaten / Key Facts
    # ---------------------------------------------------------
    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    draw_header_minimal(s3, "Eckdaten / Key Facts", f"{st.session_state.city} · {st.session_state.street_full}")

    grz = safe_div(float(st.session_state.site_coverage_m2 or 0.0), float(st.session_state.site_area_m2 or 0.0)) if float(st.session_state.site_area_m2 or 0.0) else 0.0
    gfz = safe_div(float(st.session_state.gross_floor_area_m2 or 0.0), float(st.session_state.site_area_m2 or 0.0)) if float(st.session_state.site_area_m2 or 0.0) else 0.0

    facts_cards = [
        ("Projektart", trim_to_sentence(st.session_state.projektart, 28)),
        ("Status", safe_text(project_status)),
        ("Adresse", trim_to_sentence(f"{st.session_state.street_full}, {st.session_state.city}", 30)),
        ("Grundstück", area(float(st.session_state.site_area_m2 or 0.0), 0) if float(st.session_state.site_area_m2 or 0.0) else "—"),
        ("BGF gesamt", area(sum_bgf, 0) if sum_bgf else "—"),
        ("Nutzfläche", area(sum_nf, 0) if sum_nf else "—"),
        ("GRZ", f"{grz:.2f}".replace(".", ",") if grz else "—"),
        ("GFZ", f"{gfz:.2f}".replace(".", ",") if gfz else "—"),
        ("NM / Monat", euro(total_month, 0) if total_month else "—"),
        ("NME p.a.", euro(total_year, 0) if total_year else "—"),
        ("Positionen", str(max(0, len(rows_table) - 2))),
    ]

    table_rows = [["Eckdaten", "Wert"]]
    for label, value in facts_cards:
        table_rows.append([label, value])

    add_table(
        s3,
        GRID_MARGIN,
        1.55,
        W - 2 * GRID_MARGIN,
        4.80,
        table_rows,
        header_fill=THEME["colors"]["charcoal"],
        header_text=RGBColor(255, 255, 255),
        zebra_a=THEME["colors"]["surface"],
        zebra_b=THEME["colors"]["soft"],
        text_color=THEME["colors"]["charcoal"],
        border_hex="E0E0DE",
    )

    units_map = {u["id"]: u["label"] for u in UNIT_PRESETS}
    unit_labels = [units_map.get(uid, uid) for uid in (st.session_state.active_units or []) if uid in units_map]
    if unit_labels:
        draw_section_label(s3, "Nutzungsmix", GRID_MARGIN, 6.55, W - 2 * GRID_MARGIN, 0.24)
        draw_chips(s3, unit_labels, GRID_MARGIN, 6.80, W - 2 * GRID_MARGIN, 0.55)

    if footnote_free:
        card(s3, GRID_MARGIN, 7.02, W - 2 * GRID_MARGIN, 0.32)
        add_textbox(
            s3,
            GRID_MARGIN + 0.16,
            7.05,
            W - 2 * GRID_MARGIN - 0.32,
            0.24,
            trim_to_sentence(footnote_free, 180),
            size=8.8,
            color=THEME["colors"]["muted"],
            align=PP_ALIGN.LEFT,
            v_anchor=MSO_ANCHOR.MIDDLE,
            pad=4,
            font_name=THEME["font"],
        )

    draw_footer_minimal(s3, page_no, st.session_state.projektart)
    draw_brand_exclamation(s3, W - 0.60, 0.60, 0.60, 0.18)
    draw_organigram(s3, GRID_MARGIN, H - 1.02, 2.10, 0.60)
    page_no += 1

    # ---------------------------------------------------------
    # Slide 4 - Mikrolage
    # ---------------------------------------------------------
    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s4, THEME["colors"]["bg"])
    draw_section_label(s4, "Mikrolage", GRID_MARGIN, 0.60, W - 2 * GRID_MARGIN, 0.24)

    macro_prompt = (
        f"Erstelle einen bankentauglichen Zusatztext zur Makrolage (120-170 Wörter) "
        f"für {st.session_state.street_full}, {st.session_state.city}. "
        f"Fokus: Einbindung in Stadt/Region, überregionale Anbindung (Straße/Schiene), Umfeld. Keine erfundenen Zahlen."
    )
    micro_prompt = (
        f"Erstelle einen bankentauglichen Zusatztext zur Mikrolage (120-170 Wörter) "
        f"für {st.session_state.street_full}, {st.session_state.city} ({st.session_state.district}). "
        f"Fokus: Nahversorgung, ÖPNV, Umfeld, Nutzungsqualität. Keine erfundenen Zahlen."
    )

    try:
        macro_text = sanitize_ai(ai_text(macro_prompt), max_chars=1200)
    except Exception:
        macro_text = ""
    try:
        micro_text = sanitize_ai(ai_text(micro_prompt), max_chars=1200)
    except Exception:
        micro_text = ""

    img_x, img_w = col(1, 8)
    list_x, list_w = col(9, 4)

    draw_image_hero(s4, micro_map, img_x, 1.05, img_w, 5.90, overlay=False)

    card(s4, list_x, 1.05, list_w, 1.70)
    add_text_autofit(
        s4,
        list_x + 0.18,
        1.18,
        list_w - 0.36,
        1.40,
        trim_to_sentence(micro_text or "—", 460),
        start_size=9.0,
        min_size=7.0,
        color=THEME["colors"]["charcoal"],
        align=PP_ALIGN.LEFT,
        v_anchor=MSO_ANCHOR.MIDDLE,
        font_name=THEME["font"],
    )

    draw_distance_list(s4, micro_pois, list_x, 2.90, list_w, 4.05)

    draw_footer_minimal(s4, page_no, st.session_state.projektart)
    draw_brand_exclamation(s4, W - 0.60, 0.60, 0.60, 0.18)
    draw_organigram(s4, GRID_MARGIN, H - 1.02, 2.10, 0.60)
    page_no += 1

    # ---------------------------------------------------------
    # Slide 5 - Makrolage
    # ---------------------------------------------------------
    s5 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s5, THEME["colors"]["bg"])
    draw_section_label(s5, "Makrolage", GRID_MARGIN, 0.60, W - 2 * GRID_MARGIN, 0.24)

    draw_image_hero(s5, macro_map, img_x, 1.05, img_w, 5.90, overlay=False)

    card(s5, list_x, 1.05, list_w, 1.70)
    add_text_autofit(
        s5,
        list_x + 0.18,
        1.18,
        list_w - 0.36,
        1.40,
        trim_to_sentence(macro_text or "—", 460),
        start_size=9.0,
        min_size=7.0,
        color=THEME["colors"]["charcoal"],
        align=PP_ALIGN.LEFT,
        v_anchor=MSO_ANCHOR.MIDDLE,
        font_name=THEME["font"],
    )

    draw_distance_list(s5, macro_pois, list_x, 2.90, list_w, 4.05)

    draw_footer_minimal(s5, page_no, st.session_state.projektart)
    draw_brand_exclamation(s5, W - 0.60, 0.60, 0.60, 0.18)
    draw_organigram(s5, GRID_MARGIN, H - 1.02, 2.10, 0.60)
    page_no += 1

    # ---------------------------------------------------------
    # Optional Slide - Bestand 3D Umgebung
    # ---------------------------------------------------------
    if is_bestand and map3d_img:
        s3d = prs.slides.add_slide(prs.slide_layouts[6])
        draw_header_minimal(s3d, "3D Umgebung", f"{st.session_state.city} · {st.session_state.street_full}")
        draw_image_hero(s3d, map3d_img, GRID_MARGIN, 1.55, W - 2 * GRID_MARGIN, 5.40, overlay=False)
        draw_footer_minimal(s3d, page_no, st.session_state.projektart)
        draw_brand_exclamation(s3d, W - 0.60, 0.60, 0.60, 0.18)
        draw_organigram(s3d, GRID_MARGIN, H - 1.02, 2.10, 0.60)
        page_no += 1

    # ---------------------------------------------------------
    # Optional Slide - Flurkarte
    # ---------------------------------------------------------
    if flurkarte:
        s_flur = prs.slides.add_slide(prs.slide_layouts[6])
        draw_header_minimal(s_flur, "Flurkarte", f"{st.session_state.city} · {st.session_state.street_full}")
        pic = image_fill_box_no_round(flurkarte, 3600, 2200)
        draw_image_hero(s_flur, pic, GRID_MARGIN, 1.55, W - 2 * GRID_MARGIN, 5.40, overlay=False)
        draw_footer_minimal(s_flur, page_no, st.session_state.projektart)
        draw_brand_exclamation(s_flur, W - 0.60, 0.60, 0.60, 0.18)
        draw_organigram(s_flur, GRID_MARGIN, H - 1.02, 2.10, 0.60)
        page_no += 1

    # =========================================================
    # Galleries (Teil 7D integriert)
    # =========================================================
    def gallery_construction(title_txt: str, uploads: List, start_index: int) -> int:
        if not uploads:
            return start_index

        imgs = [u for u in uploads if u]
        page = int(start_index)

        while imgs:
            s = prs.slides.add_slide(prs.slide_layouts[6])
            draw_header_minimal(s, title_txt, f"{st.session_state.city} · {st.session_state.projektart}")

            batch = imgs[:8]
            imgs = imgs[8:]
            n = len(batch)

            x0, y0 = GRID_MARGIN, 1.55
            area_w, area_h = W - 2 * GRID_MARGIN, 5.40
            gapg = THEME["spacing"]["md"]

            if n <= 3:
                colsN, rowsN = n, 1
            elif n == 4:
                colsN, rowsN = 2, 2
            elif n in (5, 6):
                colsN, rowsN = 3, 2
            else:
                colsN, rowsN = 4, 2

            cell_w = (area_w - gapg * (colsN - 1)) / colsN
            cell_h = (area_h - gapg * (rowsN - 1)) / rowsN

            for i in range(n):
                r = i // colsN
                c = i % colsN

                if r == rowsN - 1:
                    last_row_count = n - (colsN * (rowsN - 1))
                    shift = (((colsN - last_row_count) * (cell_w + gapg)) / 2.0) if last_row_count < colsN else 0.0
                else:
                    shift = 0.0

                x = x0 + c * (cell_w + gapg) + shift
                y = y0 + r * (cell_h + gapg)

                pic = image_fill_box_no_round(batch[i], int(cell_w * 1000), int(cell_h * 1000))
                card(s, x, y, cell_w, cell_h)
                add_picture(s, pic, x + 0.06, y + 0.06, cell_w - 0.12, cell_h - 0.12)

            draw_footer_minimal(s, page, st.session_state.projektart)
            draw_brand_exclamation(s, W - 0.60, 0.60, 0.60, 0.18)
            draw_organigram(s, GRID_MARGIN, H - 1.02, 2.10, 0.60)
            page += 1

        return page

    def gallery_visuals_hero(title_txt: str, deck: Optional[BytesIO], uploads: List, start_index: int) -> int:
        vis: List = []
        if deck:
            vis.append(deck)
        for u in uploads or []:
            if u:
                vis.append(u)

        if not vis:
            return start_index

        page = int(start_index)
        remaining = vis[:]

        while remaining:
            sN = prs.slides.add_slide(prs.slide_layouts[6])
            draw_header_minimal(sN, title_txt, f"{st.session_state.city} · {st.session_state.projektart}")

            batch = remaining[:8]
            remaining = remaining[8:]
            n = len(batch)

            x0b, y0b = GRID_MARGIN, 1.55
            area_wb, area_hb = W - 2 * GRID_MARGIN, 5.40
            gapb = THEME["spacing"]["md"]

            if n <= 3:
                colsN, rowsN = n, 1
            elif n == 4:
                colsN, rowsN = 2, 2
            elif n in (5, 6):
                colsN, rowsN = 3, 2
            else:
                colsN, rowsN = 4, 2

            cell_w = (area_wb - gapb * (colsN - 1)) / colsN
            cell_h = (area_hb - gapb * (rowsN - 1)) / rowsN

            for i in range(n):
                r = i // colsN
                c = i % colsN
                x = x0b + c * (cell_w + gapb)
                y = y0b + r * (cell_h + gapb)

                img = image_fill_box_no_round(batch[i], int(cell_w * 1000), int(cell_h * 1000))
                card(sN, x, y, cell_w, cell_h)
                add_picture(sN, img, x + 0.06, y + 0.06, cell_w - 0.12, cell_h - 0.12)

            draw_footer_minimal(sN, page, st.session_state.projektart)
            draw_brand_exclamation(sN, W - 0.60, 0.60, 0.60, 0.18)
            draw_organigram(sN, GRID_MARGIN, H - 1.02, 2.10, 0.60)
            page += 1

        return page

    slide_index = int(page_no)

    if bauten_imgs:
        construction_title = (st.session_state.get("bautenstand_text") or "").strip()
        if not construction_title:
            construction_title = st.session_state.get("gallery_title_choice", "Bilder aktueller Bautenstand")
        slide_index = gallery_construction(construction_title, bauten_imgs, slide_index)

    if deck_buf or all_visus:
        slide_index = gallery_visuals_hero("Visualisierungen", deck_buf, all_visus, slide_index)

    # =========================================================
    # Unternehmen
    # =========================================================
    org_left_text_de = (
        "Cosimo Investment Group GmbH ist ein inhabergeführtes Familienunternehmen mit Sitz in Duisburg "
        "und seit 1995 erfolgreich im deutschen Immobilienmarkt tätig. Hauptgesellschafter und Geschäftsführer "
        "ist Herr Dipl.-Ing. Oral Coskun.\n\n"
        "Der Tätigkeitsschwerpunkt der Unternehmensgruppe liegt im Ankauf, der Planung, Projektentwicklung, "
        "baulichen Umsetzung sowie der mittel- bis langfristigen Bestandshaltung von Wohn- und Gewerbeimmobilien. "
        "Ergänzend erfolgt der Verkauf ausgewählter Projekte nach Fertigstellung.\n\n"
        "Die Cosimo Group deckt wesentliche Wertschöpfungsstufen gruppenintern ab - von der Projektentwicklung "
        "und Ingenieurleistung über die Bauausführung bis hin zum Asset- und Property-Management."
    )

    try:
        org_text_extra = build_company_about_text_extra(managing_director)
    except Exception:
        org_text_extra = ""

    org_text = trim_to_sentence((org_left_text_de + "\n\n" + (org_text_extra or "")).strip(), 1100)

    org_diagram_buf = load_org_diagram()
    ref_imgs_bufs = load_ref_images()

    s_company = prs.slides.add_slide(prs.slide_layouts[6])
    draw_header_minimal(s_company, "Unternehmen", company_name)

    left_x, left_w = col(1, 6)
    right_x, right_w = col(7, 6)

    card(s_company, left_x, 1.55, left_w, 5.40)
    add_text_autofit(
        s_company,
        left_x + 0.20,
        1.70,
        left_w - 0.40,
        5.00,
        org_text,
        start_size=10.2,
        min_size=7.4,
        color=THEME["colors"]["charcoal"],
        align=PP_ALIGN.JUSTIFY,
        v_anchor=MSO_ANCHOR.MIDDLE,
        font_name=THEME["font"],
    )

    hero_image = ref_imgs_bufs[0] if ref_imgs_bufs else org_diagram_buf
    card(s_company, right_x, 1.55, right_w, 5.40)
    if hero_image:
        pic = image_fill_box_no_round(hero_image, 3200, 2000)
        add_picture(s_company, pic, right_x + 0.08, 1.63, right_w - 0.16, 5.24)
    else:
        add_textbox(
            s_company,
            right_x + 0.12,
            1.60,
            right_w - 0.24,
            5.28,
            "Kein Bild verfügbar.",
            size=10.0,
            color=THEME["colors"]["muted"],
            align=PP_ALIGN.CENTER,
            v_anchor=MSO_ANCHOR.MIDDLE,
            font_name=THEME["font"],
        )

    draw_footer_minimal(s_company, slide_index, st.session_state.projektart)
    draw_brand_exclamation(s_company, W - 0.60, 0.60, 0.60, 0.18)
    draw_organigram(s_company, GRID_MARGIN, H - 1.02, 2.10, 0.60)
    slide_index += 1

    # =========================================================
    # Investment Highlights
    # =========================================================
    s_hi = prs.slides.add_slide(prs.slide_layouts[6])
    draw_header_minimal(s_hi, "Investment Highlights", f"{st.session_state.city} · {st.session_state.street_full}")

    highlights = [
        ("Standortqualität", trim_to_sentence("Stabile Nachfragebasis mit klarer Einbindung in das urbane Umfeld.", 120)),
        ("Nutzungskonzept", trim_to_sentence("Strukturierte Nutzungseinheiten mit nachvollziehbarer Flächenlogik.", 120)),
        ("Ertragsprofil", trim_to_sentence("Mietansätze und Flächenwerte ermöglichen transparente Cashflow-Planung.", 120)),
        ("Flächenstruktur", trim_to_sentence("Ausgewogene Relation von BGF und Nutzflächen für Investoren.", 120)),
        ("Projektstatus", trim_to_sentence("Dokumentierter Status und konsistente Datenbasis für Prüfung.", 120)),
        ("Marktfähigkeit", trim_to_sentence("Bankfähige Kennzahlen, klare Gliederung und belastbare Daten.", 120)),
    ]

    draw_cards_grid(
        s_hi,
        highlights,
        x=GRID_MARGIN,
        y=1.55,
        w=W - 2 * GRID_MARGIN,
        h=5.40,
        cols=3,
    )

    draw_footer_minimal(s_hi, slide_index, st.session_state.projektart)
    draw_brand_exclamation(s_hi, W - 0.60, 0.60, 0.60, 0.18)
    draw_organigram(s_hi, GRID_MARGIN, H - 1.02, 2.10, 0.60)
    slide_index += 1

    # =========================================================
    # Kontakt
    # =========================================================
    s_contact = prs.slides.add_slide(prs.slide_layouts[6])
    draw_header_minimal(s_contact, "Kontakt", company_name)

    left_x, left_w = col(1, 6)
    right_x, right_w = col(7, 6)

    card(s_contact, left_x, 1.70, left_w, 4.80)
    add_textbox(
        s_contact,
        left_x + 0.22,
        1.90,
        left_w - 0.44,
        0.40,
        managing_director,
        size=12.0,
        bold=True,
        color=THEME["colors"]["charcoal"],
        font_name=THEME["font"],
    )
    add_textbox(
        s_contact,
        left_x + 0.22,
        2.40,
        left_w - 0.44,
        0.30,
        safe_text(company_name),
        size=10.2,
        color=THEME["colors"]["muted"],
        font_name=THEME["font"],
    )

    contact_lines = [
        ("Telefon", safe_text(company_phone)),
        ("E-Mail", safe_text(company_email)),
        ("Adresse", f"{company_street}, {company_zip_city}"),
        ("Website", safe_text(company_web)),
    ]

    y_cursor = 2.95
    for label, value in contact_lines:
        add_textbox(
            s_contact,
            left_x + 0.22,
            y_cursor,
            left_w - 0.44,
            0.30,
            f"{label}: {value}",
            size=9.6,
            color=THEME["colors"]["charcoal"],
            font_name=THEME["font"],
        )
        y_cursor += 0.38

    card(s_contact, right_x, 1.70, right_w, 4.80)
    if logo_png:
        add_picture(s_contact, logo_png, right_x + 0.70, 2.35, right_w - 1.40, 2.20)
    else:
        add_textbox(
            s_contact,
            right_x + 0.20,
            2.60,
            right_w - 0.40,
            0.50,
            "Logo nicht verfügbar.",
            size=10.0,
            color=THEME["colors"]["muted"],
            align=PP_ALIGN.CENTER,
            v_anchor=MSO_ANCHOR.MIDDLE,
            font_name=THEME["font"],
        )

    draw_footer_minimal(s_contact, slide_index, st.session_state.projektart)
    draw_brand_exclamation(s_contact, W - 0.60, 0.60, 0.60, 0.18)
    draw_organigram(s_contact, GRID_MARGIN, H - 1.02, 2.10, 0.60)

    # =========================================================
    # Save PPTX + Return
    # =========================================================
    out = BytesIO()
    prs.save(out)
    out.seek(0)

    fname = f"Expose_{sanitize_filename(st.session_state.street_full)}.pptx"
    return out, fname


    # =========================================================
    # Save PPTX + Return
    # =========================================================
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
        if st.button("PowerPoint erstellen", use_container_width=True):
            prog = st.progress(0, text="Export wird vorbereitet")
            try:
                prog.progress(20, text="Daten werden geprüft")
                time.sleep(0.05)

                prog.progress(45, text="Inhalte werden aufgebaut")
                time.sleep(0.05)

                prog.progress(65, text="Karten werden vorbereitet")
                time.sleep(0.05)

                prog.progress(85, text="PowerPoint wird erstellt")
                pptx_bytes, fname = build_pptx()

                prog.progress(100, text="Fertig ✅")
                st.success("PowerPoint erstellt.")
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
            "<div class='small-muted'>Hinweis: Inhalte werden aus deinen Eingaben erzeugt. "
            "Wenn Karten nicht verfügbar sind, wird automatisch ein Platzhalterbild genutzt.</div>",
            unsafe_allow_html=True,
        )

    card_end()

st.markdown("</div>", unsafe_allow_html=True)
