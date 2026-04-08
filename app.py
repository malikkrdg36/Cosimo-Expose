import io
import math
import os
import re
import zipfile
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import openpyxl
import pandas as pd
import requests
import streamlit as st
from openpyxl.styles import Alignment as XLAlignment
from openpyxl.styles import Border as XLBorder
from openpyxl.styles import Font as XLFont
from openpyxl.styles import PatternFill as XLPatternFill
from openpyxl.styles import Side as XLSide
from openpyxl.utils import get_column_letter
from PIL import Image, ImageDraw, ImageFont, ImageOps
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


APP_TITLE = "Cosimo Expose Studio"
OUTPUT_BASENAME = "Expose"
REQUEST_TIMEOUT = 18
USER_AGENT = "CosimoExposeStudio/4.0"
DEFAULT_OPENAI_MODEL = "gpt-4o-mini"

FONT_NAME = "Calibri"
FONT_SIZE_BODY = 12
FONT_SIZE_SMALL = 10
FONT_SIZE_TITLE = 24
FONT_SIZE_SUBTITLE = 14

COLOR_BG = "#F3F5F7"
COLOR_SURFACE = "#FFFFFF"
COLOR_SURFACE_ALT = "#F7F8FA"
COLOR_LINE = "#DEE3E8"
COLOR_TEXT = "#1F2328"
COLOR_TEXT_SOFT = "#5B6570"
COLOR_ACCENT = "#E00518"
COLOR_ACCENT_DARK = "#A90A18"
COLOR_TABLE_HEADER = "#EDF1F4"
COLOR_TABLE_ALT = "#F8FAFB"
COLOR_TABLE_TOTAL = "#EEF2F5"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
EMU_PER_PX = 9525

USAGE_INPUT_COLUMNS = ["Nutzung", "Fin.Art", "Mietfläche", "Anzahl", "NM/m²"]
USAGE_PREVIEW_COLUMNS = ["Nutzung", "Fin.Art", "Mietfläche", "Anzahl", "ME ⌀", "NM/m²", "NM mtl.", "NM p.a."]


@dataclass
class GeoLocation:
    lat: float
    lng: float
    formatted_address: str = ""
    street: str = ""
    postal_code: str = ""
    city: str = ""
    state: str = ""
    country: str = ""


@dataclass
class PlaceResult:
    name: str
    lat: float
    lng: float
    address: str = ""
    place_id: str = ""
    distance_meters: Optional[int] = None
    distance_text: str = ""
    short_label: str = ""


FONT_CACHE: Dict[Tuple[int, bool], ImageFont.FreeTypeFont] = {}


def get_secret(key: str, default: str = "") -> str:
    try:
        if key in st.secrets and st.secrets[key]:
            return str(st.secrets[key])
    except Exception:
        pass
    return os.getenv(key, default)


def normalize_space(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def is_blank(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and pd.isna(value):
        return True
    return normalize_space(value) == ""


def slugify(value: str) -> str:
    value = normalize_space(value).lower()
    value = value.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    value = re.sub(r"[^a-z0-9]+", "_", value)
    return value.strip("_") or "export"


def parse_number(value: Any) -> Optional[float]:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        if pd.isna(value):
            return None
        return float(value)
    s = str(value).strip()
    if not s:
        return None
    s = s.replace("€", "").replace("EUR", "").replace("Mio", "").replace("m²", "").replace("qm", "")
    s = s.replace("/m²", "").replace("pro Monat", "").replace("p.a.", "").replace(" ", "")
    if s.count(",") > 0 and s.count(".") > 0:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    else:
        if s.count(",") == 1 and s.count(".") == 0:
            s = s.replace(",", ".")
        elif s.count(".") > 1 and s.count(",") == 0:
            s = s.replace(".", "")
    try:
        return float(s)
    except Exception:
        return None


def de_number(value: Any, decimals: int = 0) -> str:
    number = parse_number(value)
    if number is None:
        return "-"
    text = f"{number:,.{decimals}f}"
    text = text.replace(",", "X").replace(".", ",").replace("X", ".")
    if decimals == 0:
        return text.split(",")[0]
    return text


def format_area(value: Any) -> str:
    number = parse_number(value)
    if number is None:
        return "-"
    return f"{de_number(number, 0)} m²"


def format_integer(value: Any) -> str:
    number = parse_number(value)
    if number is None:
        return "-"
    return de_number(round(number), 0)


def format_money(value: Any, decimals: int = 0) -> str:
    number = parse_number(value)
    if number is None:
        return "-"
    return f"{de_number(number, decimals)} €"


def format_money_mio(value: Any) -> str:
    number = parse_number(value)
    if number is None:
        return "-"
    return f"{de_number(number / 1_000_000.0, 2)} Mio €"


def format_distance(meters: Optional[int]) -> str:
    if meters is None:
        return "-"
    if meters < 1000:
        return f"{int(round(meters / 10.0) * 10)} m"
    return f"{de_number(meters / 1000.0, 1)} km"


def pick_first_existing(paths: Sequence[str]) -> Optional[str]:
    for path in paths:
        if path and os.path.exists(path):
            return path
    return None


def app_dir() -> str:
    try:
        return os.path.dirname(os.path.abspath(__file__))
    except Exception:
        return os.getcwd()


def logo_path() -> Optional[str]:
    root = app_dir()
    candidates = [
        os.path.join(root, "assets", "Logo.png"),
        os.path.join(root, "assets", "logo.png"),
        os.path.join(os.getcwd(), "assets", "Logo.png"),
        os.path.join(os.getcwd(), "assets", "logo.png"),
    ]
    return pick_first_existing(candidates)


def default_marker_path() -> Optional[str]:
    root = app_dir()
    candidates = [
        os.path.join(root, "assets", "marker.png"),
        os.path.join(root, "assets", "Marker.png"),
        "/mnt/data/image.png",
        "/mnt/data/user-WfSIVWILcYkX7yn8Mwxyrr7M/1b592924f01f4d23b740484199535daa/mnt/data/image.png",
    ]
    return pick_first_existing(candidates)


def default_logo_image() -> Optional[Image.Image]:
    path = logo_path()
    return open_image_from_any(path) if path else None


def default_marker_image() -> Optional[Image.Image]:
    path = default_marker_path()
    return open_image_from_any(path) if path else None


def get_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    key = (size, bold)
    if key in FONT_CACHE:
        return FONT_CACHE[key]
    candidates = []
    if bold:
        candidates.extend(
            [
                "/usr/share/fonts/truetype/msttcorefonts/calibrib.ttf",
                "/usr/share/fonts/truetype/msttcorefonts/Calibri_Bold.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            ]
        )
    else:
        candidates.extend(
            [
                "/usr/share/fonts/truetype/msttcorefonts/calibri.ttf",
                "/usr/share/fonts/truetype/msttcorefonts/Calibri.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/System/Library/Fonts/Supplemental/Arial.ttf",
            ]
        )
    for path in candidates:
        if os.path.exists(path):
            font = ImageFont.truetype(path, size=size)
            FONT_CACHE[key] = font
            return font
    font = ImageFont.load_default()
    FONT_CACHE[key] = font
    return font


def open_image_from_any(data: Any) -> Optional[Image.Image]:
    if data is None:
        return None
    try:
        if isinstance(data, Image.Image):
            return data.convert("RGBA")
        if hasattr(data, "getvalue"):
            return Image.open(io.BytesIO(data.getvalue())).convert("RGBA")
        if isinstance(data, (bytes, bytearray)):
            return Image.open(io.BytesIO(data)).convert("RGBA")
        if isinstance(data, str) and os.path.exists(data):
            return Image.open(data).convert("RGBA")
    except Exception:
        return None
    return None


def image_to_bytes(img: Image.Image, fmt: str = "PNG") -> bytes:
    buffer = io.BytesIO()
    img.save(buffer, format=fmt)
    return buffer.getvalue()


def fit_image_cover(img: Image.Image, width: int, height: int) -> Image.Image:
    source = img.convert("RGBA")
    sw, sh = source.size
    if sw <= 0 or sh <= 0:
        return Image.new("RGBA", (width, height), (255, 255, 255, 255))
    scale = max(width / sw, height / sh)
    nw = max(1, int(round(sw * scale)))
    nh = max(1, int(round(sh * scale)))
    resized = source.resize((nw, nh), Image.LANCZOS)
    left = max(0, (nw - width) // 2)
    top = max(0, (nh - height) // 2)
    return resized.crop((left, top, left + width, top + height))


def fit_image_contain(img: Image.Image, width: int, height: int, bg: Tuple[int, int, int, int] = (255, 255, 255, 0)) -> Image.Image:
    canvas = Image.new("RGBA", (width, height), bg)
    contained = ImageOps.contain(img.convert("RGBA"), (width, height), Image.LANCZOS)
    x = (width - contained.width) // 2
    y = (height - contained.height) // 2
    canvas.alpha_composite(contained, (x, y))
    return canvas


def make_placeholder_image(width: int, height: int, title: str, subtitle: str = "") -> Image.Image:
    img = Image.new("RGBA", (width, height), (245, 247, 250, 255))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((6, 6, width - 6, height - 6), radius=24, fill=(247, 248, 250, 255), outline=(220, 225, 230, 255), width=3)
    font_title = get_font(34, True)
    font_sub = get_font(18, False)
    tb = draw.textbbox((0, 0), title, font=font_title)
    tw = tb[2] - tb[0]
    th = tb[3] - tb[1]
    draw.text(((width - tw) / 2, height / 2 - th - 8), title, font=font_title, fill=COLOR_TEXT)
    if subtitle:
        sb = draw.textbbox((0, 0), subtitle, font=font_sub)
        sw = sb[2] - sb[0]
        sh = sb[3] - sb[1]
        draw.text(((width - sw) / 2, height / 2 + 8), subtitle, font=font_sub, fill=COLOR_TEXT_SOFT)
    return img


def rgba_from_hex(value: str, alpha: int = 255) -> Tuple[int, int, int, int]:
    value = value.strip().lstrip("#")
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16), alpha


def rgb_from_hex(value: str) -> RGBColor:
    value = value.strip().lstrip("#")
    return RGBColor(int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))


def sanitize_filename(value: str) -> str:
    value = normalize_space(value)
    value = value.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    value = re.sub(r"[^A-Za-z0-9._-]+", "_", value)
    value = value.strip("._")
    return value or OUTPUT_BASENAME


@st.cache_data(show_spinner=False)
def geocode_address_cached(address: str, api_key: str) -> Optional[GeoLocation]:
    address = normalize_space(address)
    if not address or not api_key:
        return None
    try:
        response = requests.get(
            "https://maps.googleapis.com/maps/api/geocode/json",
            params={"address": address, "key": api_key, "language": "de"},
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": USER_AGENT},
        )
        data = response.json()
        if data.get("status") != "OK" or not data.get("results"):
            return None
        result = data["results"][0]
        comp = result.get("address_components", [])
        street = ""
        house = ""
        postal_code = ""
        city = ""
        state = ""
        country = ""
        for c in comp:
            types = c.get("types", [])
            if "route" in types:
                street = c.get("long_name", "")
            if "street_number" in types:
                house = c.get("long_name", "")
            if "postal_code" in types:
                postal_code = c.get("long_name", "")
            if not city and ("locality" in types or "postal_town" in types or "administrative_area_level_3" in types):
                city = c.get("long_name", "")
            if not state and "administrative_area_level_1" in types:
                state = c.get("long_name", "")
            if not country and "country" in types:
                country = c.get("long_name", "")
        if not city:
            for c in comp:
                if "administrative_area_level_2" in c.get("types", []):
                    city = c.get("long_name", "")
                    break
        loc = result.get("geometry", {}).get("location", {})
        street_line = normalize_space(f"{street} {house}")
        return GeoLocation(
            lat=float(loc.get("lat")),
            lng=float(loc.get("lng")),
            formatted_address=result.get("formatted_address", address),
            street=street_line,
            postal_code=postal_code,
            city=city,
            state=state,
            country=country,
        )
    except Exception:
        return None


@st.cache_data(show_spinner=False)
def address_autocomplete_cached(input_text: str, api_key: str) -> List[str]:
    input_text = normalize_space(input_text)
    if len(input_text) < 3 or not api_key:
        return []
    try:
        response = requests.get(
            "https://maps.googleapis.com/maps/api/place/autocomplete/json",
            params={
                "input": input_text,
                "types": "address",
                "language": "de",
                "components": "country:de",
                "key": api_key,
            },
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": USER_AGENT},
        )
        data = response.json()
        if data.get("status") not in {"OK", "ZERO_RESULTS"}:
            return []
        return [str(item.get("description", "")) for item in data.get("predictions", []) if item.get("description")]
    except Exception:
        return []


@st.cache_data(show_spinner=False)
def google_nearby_search_cached(lat: float, lng: float, api_key: str, keyword: str = "", type_: str = "", radius: Optional[int] = None, max_results: int = 10) -> List[Dict[str, Any]]:
    if not api_key:
        return []
    params: Dict[str, Any] = {"location": f"{lat},{lng}", "language": "de", "key": api_key}
    if keyword:
        params["keyword"] = keyword
    if type_:
        params["type"] = type_
    if radius:
        params["radius"] = radius
    else:
        params["rankby"] = "distance"
    try:
        response = requests.get(
            "https://maps.googleapis.com/maps/api/place/nearbysearch/json",
            params=params,
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": USER_AGENT},
        )
        data = response.json()
        if data.get("status") not in {"OK", "ZERO_RESULTS"}:
            return []
        return list(data.get("results", []))[:max_results]
    except Exception:
        return []


@st.cache_data(show_spinner=False)
def google_distance_cached(origin_lat: float, origin_lng: float, dest_lat: float, dest_lng: float, api_key: str) -> Tuple[Optional[int], str]:
    if not api_key:
        meters = haversine_meters(origin_lat, origin_lng, dest_lat, dest_lng)
        return meters, format_distance(meters)
    try:
        response = requests.get(
            "https://maps.googleapis.com/maps/api/distancematrix/json",
            params={
                "origins": f"{origin_lat},{origin_lng}",
                "destinations": f"{dest_lat},{dest_lng}",
                "mode": "driving",
                "language": "de",
                "key": api_key,
            },
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": USER_AGENT},
        )
        data = response.json()
        element = data.get("rows", [{}])[0].get("elements", [{}])[0]
        if element.get("status") == "OK":
            meters = int(element.get("distance", {}).get("value", 0))
            text = normalize_space(str(element.get("distance", {}).get("text", "")).replace("\xa0", " "))
            return meters, text or format_distance(meters)
    except Exception:
        pass
    meters = haversine_meters(origin_lat, origin_lng, dest_lat, dest_lng)
    return meters, format_distance(meters)


@st.cache_data(show_spinner=False)
def fetch_mapbox_image_cached(lat: float, lng: float, zoom: float, width: int, height: int, api_key: str) -> bytes:
    if not api_key:
        return image_to_bytes(make_placeholder_image(width, height, "Mapbox API Key fehlt", "Kein Luftbild verfügbar"))
    style = "mapbox/satellite-streets-v12"
    url = f"https://api.mapbox.com/styles/v1/{style}/static/{lng},{lat},{zoom},0/{width}x{height}"
    try:
        response = requests.get(
            url,
            params={"access_token": api_key, "logo": "false", "attribution": "false"},
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": USER_AGENT},
        )
        if response.status_code == 200:
            return response.content
    except Exception:
        pass
    return image_to_bytes(make_placeholder_image(width, height, "Luftbild nicht verfügbar", "Mapbox Anfrage fehlgeschlagen"))


def haversine_meters(lat1: float, lng1: float, lat2: float, lng2: float) -> int:
    radius = 6371000
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return int(round(radius * c))


def mercator_project(lat: float, lng: float, zoom: float) -> Tuple[float, float]:
    siny = math.sin(math.radians(lat))
    siny = min(max(siny, -0.9999), 0.9999)
    scale = 512 * (2 ** zoom)
    x = (lng + 180.0) / 360.0 * scale
    y = (0.5 - math.log((1 + siny) / (1 - siny)) / (4 * math.pi)) * scale
    return x, y


def map_pixel_for_coord(center_lat: float, center_lng: float, zoom: float, width: int, height: int, lat: float, lng: float) -> Tuple[float, float]:
    cx, cy = mercator_project(center_lat, center_lng, zoom)
    px, py = mercator_project(lat, lng, zoom)
    return width / 2 + (px - cx), height / 2 + (py - cy)


def place_from_google_result(result: Dict[str, Any]) -> Optional[PlaceResult]:
    try:
        loc = result.get("geometry", {}).get("location", {})
        return PlaceResult(
            name=str(result.get("name", "")),
            lat=float(loc["lat"]),
            lng=float(loc["lng"]),
            address=str(result.get("vicinity", result.get("formatted_address", ""))),
            place_id=str(result.get("place_id", "")),
        )
    except Exception:
        return None


def dedupe_places(places: Sequence[PlaceResult]) -> List[PlaceResult]:
    seen: set = set()
    result: List[PlaceResult] = []
    for place in places:
        key = place.place_id or slugify(place.name)
        if key in seen:
            continue
        seen.add(key)
        result.append(place)
    return result


def is_relevant_airport_name(name: str) -> bool:
    n = normalize_space(name).lower()
    if not n:
        return False
    blacklist = ["büro", "office", "business", "club", "segel", "sport", "modell", "heli", "heliport", "privat", "private"]
    if any(word in n for word in blacklist):
        return False
    return True


def search_best_place(origin: GeoLocation, google_key: str, queries: Sequence[Dict[str, Any]], filter_func: Optional[Callable[[PlaceResult], bool]] = None) -> Optional[PlaceResult]:
    candidates: List[PlaceResult] = []
    for query in queries:
        raw_results = google_nearby_search_cached(origin.lat, origin.lng, google_key, query.get("keyword", ""), query.get("type", ""), query.get("radius"), query.get("max_results", 8))
        for raw in raw_results:
            place = place_from_google_result(raw)
            if place is None:
                continue
            if filter_func and not filter_func(place):
                continue
            dist_m, dist_t = google_distance_cached(origin.lat, origin.lng, place.lat, place.lng, google_key)
            place.distance_meters = dist_m
            place.distance_text = dist_t
            candidates.append(place)
        if candidates:
            break
    candidates = dedupe_places(candidates)
    candidates.sort(key=lambda x: (x.distance_meters if x.distance_meters is not None else 10**12, x.name))
    return candidates[0] if candidates else None


def search_multiple_places(origin: GeoLocation, google_key: str, queries: Sequence[Dict[str, Any]], limit: int, filter_func: Optional[Callable[[PlaceResult], bool]] = None) -> List[PlaceResult]:
    results: List[PlaceResult] = []
    for query in queries:
        raw_results = google_nearby_search_cached(origin.lat, origin.lng, google_key, query.get("keyword", ""), query.get("type", ""), query.get("radius"), query.get("max_results", max(limit * 3, 8)))
        for raw in raw_results:
            place = place_from_google_result(raw)
            if place is None:
                continue
            if filter_func and not filter_func(place):
                continue
            dist_m, dist_t = google_distance_cached(origin.lat, origin.lng, place.lat, place.lng, google_key)
            place.distance_meters = dist_m
            place.distance_text = dist_t
            results.append(place)
    results = dedupe_places(results)
    results.sort(key=lambda x: (x.distance_meters if x.distance_meters is not None else 10**12, x.name))
    return results[:limit]


def enrich_location_data(address: str, google_key: str) -> Tuple[Optional[GeoLocation], Dict[str, Any]]:
    origin = geocode_address_cached(address, google_key)
    if not origin:
        return None, {}
    city = origin.city or ""
    station = search_best_place(
        origin,
        google_key,
        [
            {"keyword": f"{city} Hauptbahnhof" if city else "Hauptbahnhof", "type": "train_station"},
            {"keyword": "Hauptbahnhof", "type": "train_station"},
            {"keyword": "Bahnhof", "type": "train_station"},
        ],
    )
    airport = search_best_place(
        origin,
        google_key,
        [
            {"keyword": f"Flughafen {city}" if city else "Flughafen", "type": "airport"},
            {"keyword": "Flughafen", "type": "airport", "radius": 150000},
            {"type": "airport", "radius": 200000},
        ],
        filter_func=lambda p: is_relevant_airport_name(p.name),
    )
    bus_stop = search_best_place(origin, google_key, [{"type": "bus_station"}, {"keyword": "Bushaltestelle", "type": "bus_station"}])
    rail_station = search_best_place(origin, google_key, [{"type": "train_station"}, {"keyword": "Bahnhof", "type": "train_station"}])
    supermarkets = search_multiple_places(origin, google_key, [{"type": "supermarket"}], 3)
    universities = search_multiple_places(origin, google_key, [{"type": "university"}, {"keyword": "Hochschule"}], 3)
    highlights = search_multiple_places(origin, google_key, [{"type": "tourist_attraction"}], 2)
    nearby_general = search_multiple_places(origin, google_key, [{"type": "supermarket"}, {"type": "pharmacy"}, {"type": "transit_station"}], 6)
    return origin, {
        "station": station,
        "airport": airport,
        "bus_stop": bus_stop,
        "rail_station": rail_station,
        "supermarkets": supermarkets,
        "universities": universities,
        "highlights": highlights,
        "nearby_general": nearby_general,
    }


def parse_address_lines(address: str, geo: Optional[GeoLocation]) -> Tuple[str, str]:
    if geo and (geo.street or geo.city or geo.postal_code):
        line1 = geo.street or normalize_space(address.split(",")[0] if address else "")
        line2 = normalize_space(f"{geo.postal_code} {geo.city}")
        if not line2:
            parts = [normalize_space(p) for p in address.split(",") if normalize_space(p)]
            line2 = parts[1] if len(parts) > 1 else ""
        return line1, line2
    parts = [normalize_space(p) for p in str(address or "").split(",") if normalize_space(p)]
    if len(parts) >= 2:
        return parts[0], parts[1]
    return normalize_space(address), ""


def default_usage_df() -> pd.DataFrame:
    rows = [{"Nutzung": "", "Fin.Art": "", "Mietfläche": None, "Anzahl": None, "NM/m²": None} for _ in range(6)]
    return pd.DataFrame(rows, columns=USAGE_INPUT_COLUMNS)


def normalize_usage_df(df: pd.DataFrame) -> pd.DataFrame:
    data = df.copy()
    for col in USAGE_INPUT_COLUMNS:
        if col not in data.columns:
            data[col] = None if col in {"Mietfläche", "Anzahl", "NM/m²"} else ""
    data = data[USAGE_INPUT_COLUMNS]
    data["Nutzung"] = data["Nutzung"].fillna("").astype(str)
    data["Fin.Art"] = data["Fin.Art"].fillna("").astype(str)
    for col in ["Mietfläche", "Anzahl", "NM/m²"]:
        data[col] = pd.to_numeric(data[col], errors="coerce")
    return data


def compute_usage_table(df: pd.DataFrame) -> pd.DataFrame:
    base = normalize_usage_df(df)
    rows: List[Dict[str, Any]] = []
    for _, row in base.iterrows():
        usage = normalize_space(row.get("Nutzung"))
        fin_art = normalize_space(row.get("Fin.Art"))
        area = parse_number(row.get("Mietfläche"))
        count = parse_number(row.get("Anzahl"))
        rate = parse_number(row.get("NM/m²"))
        me_avg = area / count if area is not None and count not in (None, 0) else None
        nm_monthly = area * rate if area is not None and rate is not None else None
        nm_yearly = nm_monthly * 12 if nm_monthly is not None else None
        rows.append(
            {
                "Nutzung": usage,
                "Fin.Art": fin_art,
                "Mietfläche_raw": area,
                "Anzahl_raw": count,
                "ME_raw": me_avg,
                "NM_m2_raw": rate,
                "NM_mtl_raw": nm_monthly,
                "NM_pa_raw": nm_yearly,
                "Mietfläche": format_area(area),
                "Anzahl": format_integer(count),
                "ME ⌀": format_area(me_avg),
                "NM/m²": f"{de_number(rate, 2)} €/m²" if rate is not None else "-",
                "NM mtl.": format_money(nm_monthly, 0),
                "NM p.a.": format_money_mio(nm_yearly),
            }
        )
    return pd.DataFrame(rows)


def non_empty_usage_rows(df: pd.DataFrame) -> pd.DataFrame:
    calc = compute_usage_table(df)
    if calc.empty:
        return calc
    keep_mask = []
    for _, row in calc.iterrows():
        keep = any(
            [
                normalize_space(row.get("Nutzung")) != "",
                normalize_space(row.get("Fin.Art")) != "",
                row.get("Mietfläche_raw") is not None and not pd.isna(row.get("Mietfläche_raw")),
                row.get("Anzahl_raw") is not None and not pd.isna(row.get("Anzahl_raw")),
                row.get("NM_m2_raw") is not None and not pd.isna(row.get("NM_m2_raw")),
            ]
        )
        keep_mask.append(keep)
    filtered = calc[pd.Series(keep_mask, index=calc.index)]
    return filtered.reset_index(drop=True)


def visible_usage_columns(calc: pd.DataFrame) -> List[str]:
    candidates = list(USAGE_PREVIEW_COLUMNS)
    visible: List[str] = []
    for col in candidates:
        if col == "Nutzung":
            visible.append(col)
            continue
        if col == "Fin.Art":
            if any(normalize_space(v) for v in calc.get(col, pd.Series(dtype=object)).fillna("")):
                visible.append(col)
            continue
        raw_col = {
            "Mietfläche": "Mietfläche_raw",
            "Anzahl": "Anzahl_raw",
            "ME ⌀": "ME_raw",
            "NM/m²": "NM_m2_raw",
            "NM mtl.": "NM_mtl_raw",
            "NM p.a.": "NM_pa_raw",
        }.get(col)
        if raw_col and raw_col in calc.columns:
            if calc[raw_col].notna().any():
                visible.append(col)
    return visible or ["Nutzung"]


def usage_totals(df: pd.DataFrame) -> Dict[str, float]:
    calc = compute_usage_table(df)
    return {
        "Mietfläche": float(calc["Mietfläche_raw"].fillna(0).sum()),
        "Anzahl": float(calc["Anzahl_raw"].fillna(0).sum()),
        "NM mtl.": float(calc["NM_mtl_raw"].fillna(0).sum()),
        "NM p.a.": float(calc["NM_pa_raw"].fillna(0).sum()),
    }


def infer_usage_profile(df: pd.DataFrame) -> str:
    calc = non_empty_usage_rows(df)
    labels = [normalize_space(x).lower() for x in calc.get("Nutzung", pd.Series(dtype=object)).tolist() if normalize_space(x)]
    if not labels:
        return "Immobilie"
    wohn = any(any(key in item for key in ["wohn", "apartment", "student", "micro living", "pflege"]) for item in labels)
    gewerbe = any(any(key in item for key in ["büro", "buero", "gewerbe", "handel", "logistik", "hotel", "lager", "praxis", "einzelhandel", "produktion"]) for item in labels)
    if wohn and gewerbe:
        return "gemischt genutzte Immobilie"
    if wohn:
        return "wohnwirtschaftlich geprägte Immobilie"
    return "gewerblich geprägte Immobilie"


def usage_mix_text(df: pd.DataFrame) -> str:
    calc = non_empty_usage_rows(df)
    labels = [normalize_space(x) for x in calc.get("Nutzung", pd.Series(dtype=object)).tolist() if normalize_space(x)]
    if not labels:
        return ""
    unique = []
    seen = set()
    for label in labels:
        key = label.lower()
        if key not in seen:
            seen.add(key)
            unique.append(label)
    if len(unique) == 1:
        return unique[0]
    if len(unique) == 2:
        return f"{unique[0]} und {unique[1]}"
    return ", ".join(unique[:-1]) + f" sowie {unique[-1]}"


def text_font_size(text: str, max_pt: int = 12, min_pt: int = 9) -> int:
    length = len(normalize_space(text))
    if length <= 820:
        return max_pt
    if length <= 1020:
        return max(max_pt - 1, min_pt)
    if length <= 1220:
        return max(max_pt - 2, min_pt)
    return min_pt


def build_project_text_paragraphs(address_line: str, grundstueck: str, mietflaeche: str, stellplaetze: str, df: pd.DataFrame, object_stage: str, leasing_status: str) -> List[List[Tuple[str, bool]]]:
    calc = non_empty_usage_rows(df)
    usage_profile = infer_usage_profile(df)
    usage_mix = usage_mix_text(df)
    total_units = usage_totals(df).get("Anzahl", 0)
    unit_text = f"insgesamt {format_integer(total_units)} Einheiten" if total_units > 0 else "eine differenzierte Nutzungsstruktur"
    stage_text = {
        "Bestand": "Bestandsimmobilie",
        "Projektentwicklung": "Projektentwicklung",
        "Neubau": "Neubauvorhaben",
    }.get(object_stage, "Immobilie")
    leasing_sentence = {
        "Aktiv bewirtschaftet und fortlaufend vermietet": "Die Immobilie wird aktiv bewirtschaftet und fortlaufend vermietet.",
        "Teilweise vermietet": "Die Immobilie befindet sich in einer laufenden Bewirtschaftungs- und Vermietungssituation.",
        "Vermietung im Aufbau": "Die Vermietungssituation befindet sich im weiteren Aufbau und in der laufenden Marktbearbeitung.",
    }.get(leasing_status, "Die Immobilie wird professionell gemanagt und strukturiert weiterentwickelt.")

    paragraph1 = [
        ("Gegenstand des Vorhabens ist die Bewirtschaftung einer ", False),
        (f"{usage_profile} ", False),
        (f"{stage_text} in ", False),
        (address_line or "dem angegebenen Standort", True),
        (".", False),
    ]

    paragraph2: List[Tuple[str, bool]] = [("Das Objekt befindet sich auf einem Grundstück mit einer Fläche von ca. ", False)]
    paragraph2.append((grundstueck or "-", True))
    paragraph2.append((" und umfasst ", False))
    paragraph2.append((unit_text, False))
    if usage_mix:
        paragraph2.append((" innerhalb der Nutzungsarten ", False))
        paragraph2.append((usage_mix, False))
    if mietflaeche and mietflaeche != "-":
        paragraph2.append((". Die gesamte Mietfläche beträgt ca. ", False))
        paragraph2.append((mietflaeche, True))
    else:
        paragraph2.append((".", False))
    if stellplaetze and stellplaetze != "-":
        paragraph2.append((" Ergänzt wird die Liegenschaft durch insgesamt ", False))
        paragraph2.append((stellplaetze, True))
        paragraph2.append((" Stellplätze, die die Erreichbarkeit und zusätzliche Nutzungsmöglichkeiten unterstützen.", False))
    else:
        paragraph2.append(("", False))

    paragraph3 = [(leasing_sentence + " ", False)]
    if usage_mix:
        paragraph3.append(("Durch die vorhandene Nutzungsstruktur mit den Bereichen ", False))
        paragraph3.append((usage_mix, False))
        paragraph3.append((" ergibt sich eine breit abgestützte und marktgängige Ertragsbasis.", False))
    else:
        paragraph3.append(("Die Struktur des Objekts bietet eine belastbare Grundlage für eine nachhaltige Bewirtschaftung.", False))

    paragraph4 = [
        ("Ziel ist die langfristige Sicherung und Optimierung der Mieterträge durch professionelles Asset- und Property-Management sowie die kontinuierliche Weiterentwicklung der Vermietungssituation. Perspektivisch kann - abhängig von der Marktsituation - eine strategische Veräußerung im Rahmen einer Exit-Option geprüft werden.", False)
    ]
    return [paragraph1, paragraph2, paragraph3, paragraph4]


def paragraphs_to_plain_text(paragraphs: Sequence[Sequence[Tuple[str, bool]]]) -> str:
    lines = []
    for paragraph in paragraphs:
        lines.append("".join(text for text, _ in paragraph))
    return "\n\n".join(lines)


def build_macro_text(address: str, geo: Optional[GeoLocation], nearby: Dict[str, Any]) -> str:
    line1, _ = parse_address_lines(address, geo)
    city = geo.city if geo else "dem angegebenen Standort"
    state = geo.state if geo and geo.state else "dem regionalen Umfeld"
    station: Optional[PlaceResult] = nearby.get("station")
    airport: Optional[PlaceResult] = nearby.get("airport")

    parts = []
    if line1:
        parts.append(f"Der Standort {line1} befindet sich im Stadtgebiet von {city} und profitiert von der Einbindung in ein gewachsenes regionales Umfeld innerhalb von {state}.")
    else:
        parts.append(f"Der Standort befindet sich in {city} und ist in ein etabliertes regionales Umfeld innerhalb von {state} eingebunden.")
    transport_sentence = "Die makrogeografische Positionierung unterstützt eine gute Erreichbarkeit innerhalb des regionalen und überregionalen Verkehrsnetzes."
    if station and airport:
        transport_sentence = f"Der nächstgelegene Hauptbahnhof {station.name} ist in ca. {station.distance_text} erreichbar. Der nächstgelegene größere Flughafen {airport.name} liegt in ca. {airport.distance_text} Entfernung und ergänzt die überregionale Anbindung."
    elif station:
        transport_sentence = f"Der nächstgelegene Hauptbahnhof {station.name} ist in ca. {station.distance_text} erreichbar und stärkt die regionale sowie überregionale Anbindung."
    elif airport:
        transport_sentence = f"Der nächstgelegene größere Flughafen {airport.name} liegt in ca. {airport.distance_text} Entfernung und unterstützt die überregionale Erreichbarkeit."
    parts.append(transport_sentence)
    parts.append(f"Insgesamt überzeugt die Makrolage durch die Verbindung aus funktionaler Erreichbarkeit, urbaner Einbindung und den strukturellen Vorteilen des Standorts {city}.")
    return "\n\n".join(parts)


def build_micro_text(address: str, geo: Optional[GeoLocation], nearby: Dict[str, Any], df: pd.DataFrame) -> str:
    city = geo.city if geo else "dem Stadtgebiet"
    bus: Optional[PlaceResult] = nearby.get("bus_stop")
    rail: Optional[PlaceResult] = nearby.get("rail_station")
    supermarkets: List[PlaceResult] = nearby.get("supermarkets", [])
    universities: List[PlaceResult] = nearby.get("universities", [])
    highlights: List[PlaceResult] = nearby.get("highlights", [])
    profile = infer_usage_profile(df)

    p1 = f"Die Liegenschaft in {address or 'dem angegebenen Objektstandort'} befindet sich in einem städtisch geprägten Umfeld innerhalb von {city}. Die Umgebung ist durch eine funktionale Mischung aus Bestandsnutzungen, Nahversorgung und Infrastrukturangeboten geprägt und passt damit zu einer {profile}."

    local_parts: List[str] = []
    if supermarkets:
        names = ", ".join([p.name for p in supermarkets[:2]])
        local_parts.append(f"Angebote des täglichen Bedarfs wie {names} sind kurzfristig erreichbar")
    if universities:
        local_parts.append("die Nähe zu Bildungs- und Hochschulstandorten stärkt die Standortqualität")
    if highlights:
        local_parts.append("ergänzende urbane Ziele und Anlaufpunkte befinden sich im erweiterten Umfeld")
    if local_parts:
        p2 = "Im näheren Umfeld " + "; ".join(local_parts) + "."
    else:
        p2 = "Im näheren Umfeld bestehen alltagsrelevante Versorgungs- und Infrastrukturangebote, die eine funktionale Standortqualität unterstützen."

    if bus and rail:
        p3 = f"Die ÖPNV-Anbindung ist mit der Bushaltestelle {bus.name} in ca. {bus.distance_text} sowie dem Bahnhof {rail.name} in ca. {rail.distance_text} als gut zu bewerten."
    elif bus:
        p3 = f"Die ÖPNV-Anbindung ist mit der Bushaltestelle {bus.name} in ca. {bus.distance_text} gut ausgeprägt."
    elif rail:
        p3 = f"Die Anbindung an den schienengebundenen Verkehr ist mit dem Bahnhof {rail.name} in ca. {rail.distance_text} gut gegeben."
    else:
        p3 = "Die verkehrliche Anbindung ist für die alltägliche Erreichbarkeit solide ausgeprägt."

    p4 = "Insgesamt überzeugt die Mikrolage durch kurze Wege, eine belastbare Infrastruktur und eine insgesamt marktgängige Positionierung im lokalen Umfeld."
    return "\n\n".join([p1, p2, p3, p4])


def render_table_image(calc: pd.DataFrame, width: int = 1700, height: int = 760) -> Image.Image:
    visible_rows = calc.copy()
    if visible_rows.empty:
        visible_rows = pd.DataFrame([{col: "-" for col in USAGE_PREVIEW_COLUMNS}])
        visible_rows["Nutzung"] = "Keine Einträge"
        visible_rows["Mietfläche_raw"] = None
        visible_rows["Anzahl_raw"] = None
        visible_rows["ME_raw"] = None
        visible_rows["NM_m2_raw"] = None
        visible_rows["NM_mtl_raw"] = None
        visible_rows["NM_pa_raw"] = None
    cols = visible_usage_columns(visible_rows)
    img = Image.new("RGBA", (width, height), rgba_from_hex(COLOR_SURFACE_ALT))
    draw = ImageDraw.Draw(img)
    margin = 22
    card = (margin, margin, width - margin, height - margin)
    draw.rounded_rectangle(card, radius=26, fill=rgba_from_hex(COLOR_SURFACE), outline=rgba_from_hex(COLOR_LINE), width=2)

    font_head = get_font(22, True)
    font_body = get_font(18, False)
    font_total = get_font(19, True)

    left, top, right, bottom = card
    table_left = left + 14
    table_top = top + 14
    table_right = right - 14
    table_bottom = bottom - 14
    table_width = table_right - table_left
    table_height = table_bottom - table_top
    header_h = 48
    footer_h = 44
    row_count = max(1, min(10, len(visible_rows)))
    row_h = max(34, int((table_height - header_h - footer_h) / row_count))

    base_widths = {
        "Nutzung": 0.24,
        "Fin.Art": 0.10,
        "Mietfläche": 0.13,
        "Anzahl": 0.09,
        "ME ⌀": 0.12,
        "NM/m²": 0.10,
        "NM mtl.": 0.11,
        "NM p.a.": 0.11,
    }
    total_ratio = sum(base_widths[col] for col in cols)
    col_widths = [base_widths[col] / total_ratio for col in cols]
    x_positions = [table_left]
    for frac in col_widths:
        x_positions.append(x_positions[-1] + int(table_width * frac))
    x_positions[-1] = table_right

    draw.rounded_rectangle((table_left, table_top, table_right, table_top + header_h), radius=18, fill=rgba_from_hex(COLOR_TABLE_HEADER))
    for idx, col in enumerate(cols):
        draw.text((x_positions[idx] + 10, table_top + 12), col, font=font_head, fill=COLOR_TEXT)

    y = table_top + header_h
    table_display = visible_rows.head(row_count).copy()
    for row_idx, (_, row) in enumerate(table_display.iterrows()):
        fill = rgba_from_hex(COLOR_TABLE_ALT if row_idx % 2 == 0 else COLOR_SURFACE)
        draw.rectangle((table_left, y, table_right, y + row_h), fill=fill)
        for col_idx, col in enumerate(cols):
            value = row.get(col, "-")
            text = "-" if is_blank(value) else str(value)
            bbox = draw.textbbox((0, 0), "Ag", font=font_body)
            ty = y + (row_h - (bbox[3] - bbox[1])) / 2 - 1
            draw.text((x_positions[col_idx] + 10, ty), text, font=font_body, fill=COLOR_TEXT)
        draw.line((table_left, y + row_h, table_right, y + row_h), fill=rgba_from_hex(COLOR_LINE), width=1)
        y += row_h

    totals = {
        "Mietfläche_raw": float(table_display["Mietfläche_raw"].fillna(0).sum()) if "Mietfläche_raw" in table_display else 0,
        "Anzahl_raw": float(table_display["Anzahl_raw"].fillna(0).sum()) if "Anzahl_raw" in table_display else 0,
        "NM_mtl_raw": float(table_display["NM_mtl_raw"].fillna(0).sum()) if "NM_mtl_raw" in table_display else 0,
        "NM_pa_raw": float(table_display["NM_pa_raw"].fillna(0).sum()) if "NM_pa_raw" in table_display else 0,
    }
    footer_y = table_bottom - footer_h
    draw.rectangle((table_left, footer_y, table_right, table_bottom), fill=rgba_from_hex(COLOR_TABLE_TOTAL))
    for idx, col in enumerate(cols):
        if col == "Nutzung":
            value = "Summe"
        elif col == "Mietfläche":
            value = format_area(totals["Mietfläche_raw"])
        elif col == "Anzahl":
            value = format_integer(totals["Anzahl_raw"])
        elif col == "NM mtl.":
            value = format_money(totals["NM_mtl_raw"], 0)
        elif col == "NM p.a.":
            value = format_money_mio(totals["NM_pa_raw"])
        else:
            value = "-"
        draw.text((x_positions[idx] + 10, footer_y + 10), value, font=font_total, fill=COLOR_TEXT)

    for x in x_positions[1:-1]:
        draw.line((x, table_top, x, table_bottom), fill=rgba_from_hex(COLOR_LINE), width=1)
    return img


def render_distance_panel_image(nearby: Dict[str, Any], width: int = 720, height: int = 980) -> Image.Image:
    img = Image.new("RGBA", (width, height), rgba_from_hex(COLOR_SURFACE))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((2, 2, width - 2, height - 2), radius=26, fill=rgba_from_hex(COLOR_SURFACE), outline=rgba_from_hex(COLOR_LINE), width=2)
    font_title = get_font(24, True)
    font_group = get_font(20, True)
    font_row = get_font(18, False)
    font_tag = get_font(15, True)
    draw.text((26, 20), "Standortentfernungen", font=font_title, fill=COLOR_TEXT)

    sections: List[Tuple[str, List[Tuple[str, str, str]]]] = []
    bus: Optional[PlaceResult] = nearby.get("bus_stop")
    rail: Optional[PlaceResult] = nearby.get("rail_station")
    universities: List[PlaceResult] = nearby.get("universities", [])
    highlights: List[PlaceResult] = nearby.get("highlights", [])
    supermarkets: List[PlaceResult] = nearby.get("supermarkets", [])

    sections.append(("ÖPNV", [("2a", bus.name if bus else "Bushaltestelle", bus.distance_text if bus else "-")]))
    sections[0][1].append(("2b", rail.name if rail else "Bahnhof", rail.distance_text if rail else "-"))
    sections.append(("Nahversorgung", [("1", supermarkets[0].name if supermarkets else "Nahversorgung", supermarkets[0].distance_text if supermarkets else "-")]))
    sections.append(("Universitäten und Hochschulen", [(f"3{chr(97 + i)}", p.name, p.distance_text) for i, p in enumerate(universities[:3])] or [("3a", "-", "-")]))
    sections.append(("Highlights", [(f"4{chr(97 + i)}", p.name, p.distance_text) for i, p in enumerate(highlights[:2])] or [("4a", "-", "-")]))

    y = 64
    for group_title, rows in sections:
        draw.text((26, y), group_title, font=font_group, fill=COLOR_TEXT)
        y += 36
        for tag, name, dist in rows:
            draw.ellipse((26, y + 2, 58, y + 34), fill=rgba_from_hex(COLOR_ACCENT_DARK))
            bbox = draw.textbbox((0, 0), tag, font=font_tag)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            draw.text((42 - tw / 2, y + 18 - th / 2 - 1), tag, font=font_tag, fill="white")
            draw.text((72, y + 5), name, font=font_row, fill=COLOR_TEXT)
            db = draw.textbbox((0, 0), dist, font=font_row)
            draw.text((width - 26 - (db[2] - db[0]), y + 5), dist, font=font_row, fill=COLOR_TEXT)
            draw.line((26, y + 42, width - 26, y + 42), fill=rgba_from_hex(COLOR_LINE), width=1)
            y += 52
        y += 12
    return img


def marker_fallback_image(size: int = 64) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    r = size // 2 - 4
    draw.ellipse((4, 4, 4 + r * 2, 4 + r * 2), fill=rgba_from_hex(COLOR_ACCENT), outline=(255, 255, 255, 255), width=3)
    draw.polygon([(size // 2, size - 4), (size // 2 - 10, size // 2 + 6), (size // 2 + 10, size // 2 + 6)], fill=rgba_from_hex(COLOR_ACCENT), outline=(255, 255, 255, 255))
    draw.ellipse((size // 2 - 8, size // 2 - 8, size // 2 + 8, size // 2 + 8), fill=(255, 255, 255, 255))
    return img


def paste_centered(base: Image.Image, overlay: Image.Image, x: int, y: int) -> None:
    ox = int(x - overlay.width / 2)
    oy = int(y - overlay.height / 2)
    base.alpha_composite(overlay, (ox, oy))


def draw_number_marker(draw: ImageDraw.ImageDraw, x: int, y: int, label: str) -> None:
    radius = 18
    draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=rgba_from_hex(COLOR_ACCENT_DARK), outline=(255, 255, 255, 255), width=2)
    font = get_font(16, True)
    bbox = draw.textbbox((0, 0), label, font=font)
    draw.text((x - (bbox[2] - bbox[0]) / 2, y - (bbox[3] - bbox[1]) / 2 - 1), label, font=font, fill="white")


def draw_map_overlay(base_img: Image.Image, origin: Optional[GeoLocation], zoom: float, sticker: Optional[Image.Image], numbered_places: Sequence[Tuple[str, PlaceResult]], draw_lines: bool = True) -> Tuple[Image.Image, Dict[str, Tuple[float, float]], Tuple[float, float]]:
    canvas = base_img.convert("RGBA")
    w, h = canvas.size
    draw = ImageDraw.Draw(canvas)
    center = (w / 2, h / 2)
    marker_positions: Dict[str, Tuple[float, float]] = {}
    if origin:
        for label, place in numbered_places:
            px, py = map_pixel_for_coord(origin.lat, origin.lng, zoom, w, h, place.lat, place.lng)
            marker_positions[label] = (px, py)
            if -40 <= px <= w + 40 and -40 <= py <= h + 40:
                if draw_lines:
                    draw.line((center[0], center[1], px, py), fill=rgba_from_hex(COLOR_ACCENT, 220), width=4)
                draw_number_marker(draw, int(px), int(py), label)
    project_marker = sticker if sticker is not None else marker_fallback_image(72)
    size = 72
    if max(project_marker.size) != size:
        project_marker = fit_image_contain(project_marker, size, size, (0, 0, 0, 0))
    paste_centered(canvas, project_marker, int(center[0]), int(center[1] - 12))
    return canvas, marker_positions, center


def prepare_map(origin: Optional[GeoLocation], mapbox_key: str, zoom: float, width: int, height: int, sticker: Optional[Image.Image], numbered_places: Sequence[Tuple[str, PlaceResult]], draw_lines: bool) -> Dict[str, Any]:
    if not origin:
        placeholder = make_placeholder_image(width, height, "Adresse prüfen", "Kein Kartenbild verfügbar")
        return {"image": placeholder, "center": (width / 2, height / 2), "marker_positions": {}}
    base = open_image_from_any(fetch_mapbox_image_cached(origin.lat, origin.lng, zoom, width, height, mapbox_key))
    if base is None:
        base = make_placeholder_image(width, height, "Karte nicht verfügbar")
    image, marker_positions, center = draw_map_overlay(base, origin, zoom, sticker, numbered_places, draw_lines)
    return {"image": image, "center": center, "marker_positions": marker_positions}


def add_full_bg(slide: Any, color: str = COLOR_BG) -> Any:
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, SLIDE_H)
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb_from_hex(color)
    shape.line.fill.background()
    return shape


def add_panel(slide: Any, left: float, top: float, width: float, height: float, fill: str = COLOR_SURFACE, line: str = COLOR_LINE) -> Any:
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb_from_hex(fill)
    shape.line.color.rgb = rgb_from_hex(line)
    shape.line.width = Pt(1)
    return shape


def add_textbox(slide: Any, left: float, top: float, width: float, height: float) -> Any:
    return slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))


def add_text_block(slide: Any, left: float, top: float, width: float, height: float, text: str, font_size: int = FONT_SIZE_BODY, bold: bool = False, color: str = COLOR_TEXT, align: PP_ALIGN = PP_ALIGN.JUSTIFY, valign: MSO_ANCHOR = MSO_ANCHOR.TOP, line_spacing: float = 1.15) -> Any:
    box = add_textbox(slide, left, top, width, height)
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = valign
    paragraphs = str(text or "").split("\n")
    for idx, line in enumerate(paragraphs):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_before = Pt(0)
        p.space_after = Pt(0)
        p.line_spacing = line_spacing
        run = p.add_run()
        run.text = line
        run.font.name = FONT_NAME
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.color.rgb = rgb_from_hex(color)
    return box


def add_rich_text_block(slide: Any, left: float, top: float, width: float, height: float, paragraphs: Sequence[Sequence[Tuple[str, bool]]], font_size: int = FONT_SIZE_BODY, color: str = COLOR_TEXT) -> Any:
    box = add_textbox(slide, left, top, width, height)
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    for idx, paragraph in enumerate(paragraphs):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.JUSTIFY
        p.space_before = Pt(0)
        p.space_after = Pt(6)
        p.line_spacing = 1.15
        for text, is_bold in paragraph:
            if text == "":
                continue
            run = p.add_run()
            run.text = text
            run.font.name = FONT_NAME
            run.font.size = Pt(font_size)
            run.font.bold = bool(is_bold)
            run.font.color.rgb = rgb_from_hex(color)
    return box


def add_picture(slide: Any, img: Image.Image, left: float, top: float, width: float, height: float, mode: str = "cover", background: Tuple[int, int, int, int] = (255, 255, 255, 0)) -> Any:
    w_px = max(1, int(round(Inches(width) / EMU_PER_PX)))
    h_px = max(1, int(round(Inches(height) / EMU_PER_PX)))
    prepared = fit_image_cover(img, w_px, h_px) if mode == "cover" else fit_image_contain(img, w_px, h_px, background)
    return slide.shapes.add_picture(io.BytesIO(image_to_bytes(prepared)), Inches(left), Inches(top), width=Inches(width), height=Inches(height))


def add_header(slide: Any, title: str, logo: Optional[Image.Image], page_number: int) -> None:
    add_text_block(slide, 0.55, 0.34, 6.8, 0.34, title, font_size=20, bold=True, color=COLOR_TEXT, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE)
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(0.78), Inches(12.2), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = rgb_from_hex(COLOR_LINE)
    line.line.fill.background()
    if logo is not None:
        add_picture(slide, logo, 11.65, 0.18, 1.0, 0.42, mode="contain")
    add_text_block(slide, 12.08, 7.05, 0.55, 0.22, str(page_number), font_size=9, color=COLOR_TEXT_SOFT, align=PP_ALIGN.RIGHT)


def add_metric_card(slide: Any, left: float, top: float, width: float, height: float, title: str, value: str) -> None:
    add_panel(slide, left, top, width, height, fill=COLOR_SURFACE_ALT)
    add_text_block(slide, left + 0.18, top + 0.12, width - 0.36, 0.22, title, font_size=10, bold=False, color=COLOR_TEXT_SOFT, align=PP_ALIGN.LEFT)
    add_text_block(slide, left + 0.18, top + 0.36, width - 0.36, height - 0.44, value, font_size=14, bold=True, color=COLOR_TEXT, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE)


def build_excel_workbook(df: pd.DataFrame, meta: Dict[str, str]) -> bytes:
    wb = openpyxl.Workbook()
    ws_meta = wb.active
    ws_meta.title = "Objektdaten"
    ws_meta["A1"] = "Titel"
    ws_meta["B1"] = meta.get("title", "")
    ws_meta["A2"] = "Adresse"
    ws_meta["B2"] = meta.get("address", "")
    ws_meta["A3"] = "Grundstücksgröße"
    ws_meta["B3"] = meta.get("grundstueck", "")
    ws_meta["A4"] = "Mietfläche"
    ws_meta["B4"] = meta.get("mietflaeche", "")
    ws_meta["A5"] = "BGF"
    ws_meta["B5"] = meta.get("bgf", "")
    ws_meta["A6"] = "Stellplätze"
    ws_meta["B6"] = meta.get("stellplaetze", "")

    ws = wb.create_sheet("Kennzahlen")
    headers = ["Nutzung", "Fin.Art", "Mietfläche", "Anzahl", "ME ⌀", "NM/m²", "NM mtl.", "NM p.a."]
    for idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=idx, value=header)
        cell.font = XLFont(name=FONT_NAME, bold=True)
        cell.fill = XLPatternFill("solid", fgColor="EDF1F4")
        cell.alignment = XLAlignment(horizontal="center", vertical="center")
    base = normalize_usage_df(df)
    start_row = 2
    for row_idx, (_, row) in enumerate(base.iterrows(), start=start_row):
        ws.cell(row=row_idx, column=1, value=normalize_space(row.get("Nutzung")))
        ws.cell(row=row_idx, column=2, value=normalize_space(row.get("Fin.Art")))
        ws.cell(row=row_idx, column=3, value=parse_number(row.get("Mietfläche")))
        ws.cell(row=row_idx, column=4, value=parse_number(row.get("Anzahl")))
        ws.cell(row=row_idx, column=5, value=f'=IFERROR(C{row_idx}/D{row_idx},"")')
        ws.cell(row=row_idx, column=6, value=parse_number(row.get("NM/m²")))
        ws.cell(row=row_idx, column=7, value=f'=IFERROR(C{row_idx}*F{row_idx},"")')
        ws.cell(row=row_idx, column=8, value=f'=IFERROR(G{row_idx}*12,"")')

    total_row = start_row + len(base)
    ws.cell(row=total_row, column=1, value="Summe")
    ws.cell(row=total_row, column=3, value=f"=SUM(C{start_row}:C{max(total_row - 1, start_row)})")
    ws.cell(row=total_row, column=4, value=f"=SUM(D{start_row}:D{max(total_row - 1, start_row)})")
    ws.cell(row=total_row, column=7, value=f"=SUM(G{start_row}:G{max(total_row - 1, start_row)})")
    ws.cell(row=total_row, column=8, value=f"=SUM(H{start_row}:H{max(total_row - 1, start_row)})")

    thin = XLSide(style="thin", color="DDE3E8")
    for row in ws.iter_rows(min_row=1, max_row=total_row, min_col=1, max_col=8):
        for cell in row:
            cell.font = XLFont(name=FONT_NAME, bold=cell.row in {1, total_row})
            cell.alignment = XLAlignment(horizontal="left", vertical="center")
            cell.border = XLBorder(left=thin, right=thin, top=thin, bottom=thin)
            if cell.column in {3, 4, 5, 6}:
                cell.number_format = '#,##0.00'
            if cell.column in {7, 8}:
                cell.number_format = '#,##0.00 €'
    for col_idx, width in {1: 28, 2: 14, 3: 15, 4: 12, 5: 15, 6: 14, 7: 16, 8: 16}.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = width
    ws.freeze_panes = "A2"

    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


def build_presentation(payload: Dict[str, Any]) -> bytes:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    logo = payload.get("logo_image")
    title_image = payload.get("title_image") or make_placeholder_image(1600, 900, "Titelbild fehlt", "Bitte Bild hochladen")
    lageplan_image = payload.get("lageplan_image")
    flurkarte_image = payload.get("flurkarte_image")
    luftbild_image = payload.get("luftbild_image")
    table_image = payload.get("table_image")
    macro_map = payload.get("macro_map_image")
    micro_map = payload.get("micro_map_image")
    distance_map = payload.get("distance_map_image")
    distance_panel = payload.get("distance_panel_image")
    project_paragraphs = payload.get("project_paragraphs", [])
    macro_text = payload.get("macro_text", "")
    micro_text = payload.get("micro_text", "")
    line1 = payload.get("address_line1", "")
    line2 = payload.get("address_line2", "")

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_full_bg(slide, COLOR_BG)
    if logo is not None:
        add_picture(slide, logo, 0.55, 0.35, 1.35, 0.6, mode="contain")
    add_text_block(slide, 1.4, 0.95, 10.5, 0.45, payload.get("title", "Titel"), font_size=26, bold=True, color=COLOR_TEXT, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text_block(slide, 1.4, 1.45, 10.5, 0.24, line1, font_size=12, color=COLOR_TEXT, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text_block(slide, 1.4, 1.72, 10.5, 0.24, line2, font_size=12, color=COLOR_TEXT_SOFT, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.9), Inches(2.05), Inches(9.5), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = rgb_from_hex(COLOR_LINE)
    line.line.fill.background()
    add_picture(slide, title_image, 0.0, 2.25, 13.333, 5.25, mode="cover")

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_full_bg(slide, COLOR_BG)
    add_header(slide, "Vorhabensbeschreibung", logo, 2)
    if lageplan_image is not None:
        add_panel(slide, 0.55, 1.05, 12.23, 6.0, fill=COLOR_SURFACE)
        add_panel(slide, 0.78, 1.3, 6.05, 5.48, fill=COLOR_SURFACE_ALT)
        add_rich_text_block(slide, 0.98, 1.52, 5.68, 5.05, project_paragraphs, font_size=text_font_size(paragraphs_to_plain_text(project_paragraphs)))
        add_panel(slide, 6.98, 1.3, 5.57, 5.48, fill=COLOR_SURFACE_ALT)
        add_picture(slide, lageplan_image, 7.13, 1.45, 5.27, 5.18, mode="cover")
    else:
        add_panel(slide, 0.55, 1.05, 12.23, 6.0, fill=COLOR_SURFACE)
        add_rich_text_block(slide, 0.9, 1.45, 11.55, 5.45, project_paragraphs, font_size=text_font_size(paragraphs_to_plain_text(project_paragraphs)))

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_full_bg(slide, COLOR_BG)
    add_header(slide, "Kennzahlen und Nutzung", logo, 3)
    add_metric_card(slide, 0.55, 1.05, 2.9, 0.95, "Grundstücksgröße", payload.get("grundstueck", "-"))
    add_metric_card(slide, 3.65, 1.05, 2.9, 0.95, "Mietfläche", payload.get("mietflaeche", "-"))
    add_metric_card(slide, 6.75, 1.05, 2.9, 0.95, "Einheiten", payload.get("anzahl_formatted", "-"))
    add_metric_card(slide, 9.85, 1.05, 2.93, 0.95, "Stellplätze", payload.get("stellplaetze", "-"))
    add_panel(slide, 0.55, 2.2, 12.23, 4.85, fill=COLOR_SURFACE)
    if table_image is not None:
        add_picture(slide, table_image, 0.75, 2.4, 11.83, 4.45, mode="contain")

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_full_bg(slide, COLOR_BG)
    add_header(slide, "Makrolage", logo, 4)
    add_panel(slide, 0.55, 1.05, 4.35, 6.0, fill=COLOR_SURFACE)
    add_panel(slide, 5.1, 1.05, 7.68, 6.0, fill=COLOR_SURFACE)
    add_text_block(slide, 0.85, 1.35, 3.75, 5.3, macro_text, font_size=text_font_size(macro_text), color=COLOR_TEXT)
    if macro_map is not None:
        add_picture(slide, macro_map, 5.3, 1.28, 7.28, 5.0, mode="cover")
    station_text = payload.get("station_text", "-")
    airport_text = payload.get("airport_text", "-")
    add_panel(slide, 5.3, 6.35, 7.28, 0.5, fill=COLOR_SURFACE_ALT)
    add_text_block(slide, 5.5, 6.47, 3.45, 0.18, f"1 Hauptbahnhof: {station_text}", font_size=10, color=COLOR_TEXT, align=PP_ALIGN.LEFT)
    add_text_block(slide, 8.95, 6.47, 3.4, 0.18, f"2 Flughafen: {airport_text}", font_size=10, color=COLOR_TEXT, align=PP_ALIGN.LEFT)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_full_bg(slide, COLOR_BG)
    add_header(slide, "Mikrolage", logo, 5)
    add_panel(slide, 0.55, 1.05, 4.35, 6.0, fill=COLOR_SURFACE)
    add_panel(slide, 5.1, 1.05, 7.68, 6.0, fill=COLOR_SURFACE)
    add_text_block(slide, 0.85, 1.35, 3.75, 5.3, micro_text, font_size=text_font_size(micro_text), color=COLOR_TEXT)
    if micro_map is not None:
        add_picture(slide, micro_map, 5.3, 1.28, 7.28, 5.55, mode="cover")

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_full_bg(slide, COLOR_BG)
    add_header(slide, "Standortentfernungen", logo, 6)
    add_panel(slide, 0.55, 1.05, 7.55, 6.0, fill=COLOR_SURFACE)
    add_panel(slide, 8.32, 1.05, 4.46, 6.0, fill=COLOR_SURFACE)
    if distance_map is not None:
        add_picture(slide, distance_map, 0.78, 1.28, 7.09, 5.55, mode="cover")
    if distance_panel is not None:
        add_picture(slide, distance_panel, 8.55, 1.28, 4.0, 5.55, mode="contain")

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_full_bg(slide, COLOR_BG)
    add_header(slide, "Flurkarte und Luftbild", logo, 7)
    has_flur = flurkarte_image is not None
    has_luft = luftbild_image is not None
    if has_flur and has_luft:
        add_panel(slide, 0.55, 1.05, 6.0, 6.0, fill=COLOR_SURFACE)
        add_panel(slide, 6.78, 1.05, 6.0, 6.0, fill=COLOR_SURFACE)
        add_text_block(slide, 0.85, 1.18, 2.0, 0.22, "Flurkarte", font_size=12, bold=True, color=COLOR_TEXT, align=PP_ALIGN.LEFT)
        add_text_block(slide, 7.08, 1.18, 2.0, 0.22, "Luftbild", font_size=12, bold=True, color=COLOR_TEXT, align=PP_ALIGN.LEFT)
        add_picture(slide, flurkarte_image, 0.78, 1.52, 5.54, 5.25, mode="contain")
        add_picture(slide, luftbild_image, 7.01, 1.52, 5.54, 5.25, mode="contain")
    elif has_flur or has_luft:
        add_panel(slide, 0.55, 1.05, 12.23, 6.0, fill=COLOR_SURFACE)
        img = flurkarte_image if has_flur else luftbild_image
        title = "Flurkarte" if has_flur else "Luftbild"
        add_text_block(slide, 0.85, 1.18, 2.0, 0.22, title, font_size=12, bold=True, color=COLOR_TEXT, align=PP_ALIGN.LEFT)
        if img is not None:
            add_picture(slide, img, 0.82, 1.5, 11.68, 5.3, mode="contain")
    else:
        add_panel(slide, 0.55, 1.05, 12.23, 6.0, fill=COLOR_SURFACE)
        add_text_block(slide, 0.9, 3.2, 11.5, 0.3, "Es wurden keine Bilder für Flurkarte oder Luftbild hochgeladen.", font_size=12, color=COLOR_TEXT_SOFT, align=PP_ALIGN.CENTER)

    extra_sections: Dict[str, List[Image.Image]] = payload.get("extra_sections", {})
    page_number = 8
    for section_title, images in extra_sections.items():
        clean_images = [img for img in images if img is not None]
        for start in range(0, len(clean_images), 4):
            group = clean_images[start:start + 4]
            slide = prs.slides.add_slide(prs.slide_layouts[6])
            add_full_bg(slide, COLOR_BG)
            add_header(slide, section_title, logo, page_number)
            page_number += 1
            if len(group) == 1:
                add_panel(slide, 0.55, 1.05, 12.23, 6.0, fill=COLOR_SURFACE)
                add_picture(slide, group[0], 0.8, 1.3, 11.73, 5.5, mode="contain")
            elif len(group) == 2:
                for idx, img in enumerate(group):
                    left = 0.55 + idx * 6.1
                    add_panel(slide, left, 1.05, 5.95, 6.0, fill=COLOR_SURFACE)
                    add_picture(slide, img, left + 0.18, 1.28, 5.59, 5.54, mode="contain")
            else:
                slots = [(0.55, 1.05), (6.55, 1.05), (0.55, 4.05), (6.55, 4.05)]
                for (left, top), img in zip(slots, group):
                    add_panel(slide, left, top, 5.72, 2.95, fill=COLOR_SURFACE)
                    add_picture(slide, img, left + 0.16, top + 0.16, 5.4, 2.63, mode="contain")

    out = io.BytesIO()
    prs.save(out)
    return out.getvalue()


def make_zip_bundle(files: Dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data in files.items():
            zf.writestr(name, data)
    return buffer.getvalue()


def init_state() -> None:
    defaults = {
        "started": False,
        "title": "",
        "address": "",
        "grundstueck": "",
        "mietflaeche": "",
        "bgf": "",
        "stellplaetze": "",
        "object_stage": "Bestand",
        "leasing_status": "Aktiv bewirtschaftet und fortlaufend vermietet",
        "usage_df": default_usage_df(),
        "export_ppt": None,
        "export_xlsx": None,
        "export_zip": None,
        "export_files": {},
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def start_screen() -> None:
    logo = default_logo_image()
    st.markdown(
        f"""
        <style>
        .stApp {{ background: {COLOR_BG}; }}
        .block-container {{ max-width: 980px; padding-top: 3rem; padding-bottom: 3rem; }}
        .start-card {{ background: linear-gradient(180deg, #ffffff 0%, #f8fafb 100%); border: 1px solid #dfe5ea; border-radius: 28px; box-shadow: 0 18px 40px rgba(16,24,40,.08); padding: 48px 42px; text-align: center; }}
        .start-title {{ font-size: 34px; font-weight: 700; color: #111827; margin: 10px 0 8px; }}
        .start-sub {{ font-size: 16px; color: #5b6570; max-width: 700px; margin: 0 auto 12px; line-height: 1.6; }}
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<div class="start-card">', unsafe_allow_html=True)
    if logo is not None:
        st.image(logo, width=240)
    else:
        st.markdown("<div style='font-size:52px'>🏢</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='start-title'>{APP_TITLE}</div>", unsafe_allow_html=True)
    st.markdown(
        "<div class='start-sub'>Erstelle aus den Eingaben im Localhost ein professionelles Immobilien-Exposé als PowerPoint-Datei mit sauberer Tabellenlogik, Karten, Fließtexten und hochwertigen Bildflächen.</div>",
        unsafe_allow_html=True,
    )
    st.write("")
    c1, c2, c3 = st.columns([1, 1.2, 1])
    with c2:
        if st.button("Exposé erstellen", type="primary", use_container_width=True):
            st.session_state.started = True
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


def build_ui() -> None:
    st.set_page_config(page_title=APP_TITLE, page_icon="🏙️", layout="wide")
    init_state()
    if not st.session_state.started:
        start_screen()
        return

    st.markdown(
        f"""
        <style>
        .stApp {{ background: {COLOR_BG}; }}
        .block-container {{ padding-top: 1.2rem; padding-bottom: 2.0rem; max-width: 1500px; }}
        .hero {{ background: linear-gradient(135deg, #ffffff 0%, #f7f9fb 100%); border: 1px solid #dfe5ea; border-radius: 24px; padding: 22px 24px; box-shadow: 0 10px 26px rgba(16,24,40,.06); margin-bottom: 16px; }}
        .hero h1 {{ margin: 0; color: #111827; font-size: 30px; }}
        .hero p {{ margin: 6px 0 0; color: #5b6570; font-size: 14px; }}
        .section-card {{ background: #ffffff; border: 1px solid #dfe5ea; border-radius: 22px; padding: 16px 18px; box-shadow: 0 6px 18px rgba(16,24,40,.04); margin-bottom: 14px; }}
        .section-title {{ font-size: 18px; font-weight: 700; color: #111827; margin-bottom: 10px; }}
        div[data-testid='stMetric'] {{ background: #ffffff; border: 1px solid #dfe5ea; border-radius: 18px; padding: 10px 14px; }}
        div[data-testid='stDataEditor'] {{ border-radius: 18px; overflow: hidden; border: 1px solid #dfe5ea; }}
        div[data-testid='stFileUploader'] section {{ border-radius: 18px !important; }}
        </style>
        <div class='hero'><h1>{APP_TITLE}</h1><p>Professionelle Streamlit-Anwendung zur Erstellung eines Immobilien-Exposés mit PowerPoint-Export, Tabellenlogik und Karten-Workflow.</p></div>
        """,
        unsafe_allow_html=True,
    )

    google_key = get_secret("GOOGLE_MAPS_API_KEY")
    mapbox_key = get_secret("MAPBOX_API_KEY")

    with st.sidebar:
        st.markdown("### Status")
        st.write(f"Google Maps: {'verfügbar' if google_key else 'fehlt'}")
        st.write(f"Mapbox: {'verfügbar' if mapbox_key else 'fehlt'}")
        if st.button("Zur Startseite", use_container_width=True):
            st.session_state.started = False
            st.rerun()

    tabs = st.tabs(["Grunddaten", "Nutzung & Kennzahlen", "Karten & Texte", "Uploads", "Export"])

    with tabs[0]:
        st.markdown('<div class="section-card"><div class="section-title">Projektstammdaten</div>', unsafe_allow_html=True)
        col1, col2 = st.columns([1.2, 1.0])
        title_value = col1.text_input("Titel", value=st.session_state.title, placeholder="z. B. Wohn- und Geschäftshaus")
        address_value = col2.text_input("Adresse", value=st.session_state.address, placeholder="Straße Hausnummer, PLZ Ort")
        st.session_state.title = title_value
        st.session_state.address = address_value

        suggestions = address_autocomplete_cached(address_value, google_key) if address_value else []
        if suggestions:
            s1, s2 = st.columns([2.4, 1])
            suggestion = s1.selectbox("Google-Adressvorschläge", ["Adressvorschlag auswählen"] + suggestions, index=0)
            if s2.button("Vorschlag übernehmen", use_container_width=True) and suggestion != "Adressvorschlag auswählen":
                st.session_state.address = suggestion
                st.rerun()

        row1 = st.columns(4)
        grundstueck = row1[0].text_input("Grundstücksgröße", value=st.session_state.grundstueck, placeholder="z. B. 1.527 m²")
        mietflaeche = row1[1].text_input("Mietfläche", value=st.session_state.mietflaeche, placeholder="z. B. 1.612 m²")
        bgf = row1[2].text_input("BGF", value=st.session_state.bgf, placeholder="z. B. 2.450 m²")
        stellplaetze = row1[3].text_input("Stellplätze", value=st.session_state.stellplaetze, placeholder="z. B. 20")
        st.session_state.grundstueck = grundstueck
        st.session_state.mietflaeche = mietflaeche
        st.session_state.bgf = bgf
        st.session_state.stellplaetze = stellplaetze

        row2 = st.columns(2)
        stage_idx = ["Bestand", "Projektentwicklung", "Neubau"].index(st.session_state.object_stage) if st.session_state.object_stage in ["Bestand", "Projektentwicklung", "Neubau"] else 0
        leasing_idx = ["Aktiv bewirtschaftet und fortlaufend vermietet", "Teilweise vermietet", "Vermietung im Aufbau"].index(st.session_state.leasing_status) if st.session_state.leasing_status in ["Aktiv bewirtschaftet und fortlaufend vermietet", "Teilweise vermietet", "Vermietung im Aufbau"] else 0
        st.session_state.object_stage = row2[0].selectbox("Objektstatus", ["Bestand", "Projektentwicklung", "Neubau"], index=stage_idx)
        st.session_state.leasing_status = row2[1].selectbox("Vermietungssituation", ["Aktiv bewirtschaftet und fortlaufend vermietet", "Teilweise vermietet", "Vermietung im Aufbau"], index=leasing_idx)
        st.markdown('</div>', unsafe_allow_html=True)

    with tabs[1]:
        st.markdown('<div class="section-card"><div class="section-title">Nutzungstabelle</div>', unsafe_allow_html=True)
        edited_df = st.data_editor(
            normalize_usage_df(st.session_state.usage_df),
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            key="usage_data_editor",
            column_config={
                "Nutzung": st.column_config.TextColumn("Nutzung", width="medium"),
                "Fin.Art": st.column_config.TextColumn("Fin.Art", width="small"),
                "Mietfläche": st.column_config.NumberColumn("Mietfläche", width="small", format="%.2f", step=1.0),
                "Anzahl": st.column_config.NumberColumn("Anzahl", width="small", format="%.0f", step=1.0),
                "NM/m²": st.column_config.NumberColumn("NM/m²", width="small", format="%.2f", step=0.01),
            },
        )
        st.session_state.usage_df = normalize_usage_df(pd.DataFrame(edited_df))
        calc = non_empty_usage_rows(st.session_state.usage_df)
        visible_cols = visible_usage_columns(calc if not calc.empty else compute_usage_table(st.session_state.usage_df))
        preview_calc = calc if not calc.empty else compute_usage_table(st.session_state.usage_df)
        st.markdown("#### Live-Vorschau")
        st.dataframe(preview_calc[visible_cols], use_container_width=True, hide_index=True)
        totals = usage_totals(st.session_state.usage_df)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Mietfläche gesamt", format_area(totals["Mietfläche"]))
        m2.metric("Einheiten gesamt", format_integer(totals["Anzahl"]))
        m3.metric("NM monatlich", format_money(totals["NM mtl."], 0))
        m4.metric("NM p.a.", format_money_mio(totals["NM p.a."]))
        st.caption("NM p.a. wird automatisch als NM monatlich x 12 berechnet. Leere Spalten werden im Exposé ausgeblendet.")
        st.markdown('</div>', unsafe_allow_html=True)

    title_image_file = None
    lageplan_file = None
    flurkarte_file = None
    luftbild_file = None
    sticker_file = None
    extra_uploads: Dict[str, List[Any]] = {}

    origin, nearby = enrich_location_data(st.session_state.address, google_key) if google_key and normalize_space(st.session_state.address) else (None, {})
    address_line1, address_line2 = parse_address_lines(st.session_state.address, origin)
    project_paragraphs = build_project_text_paragraphs(address_line1 or st.session_state.address, st.session_state.grundstueck or "-", st.session_state.mietflaeche or "-", st.session_state.stellplaetze or "-", st.session_state.usage_df, st.session_state.object_stage, st.session_state.leasing_status)
    macro_text = build_macro_text(st.session_state.address, origin, nearby)
    micro_text = build_micro_text(st.session_state.address, origin, nearby, st.session_state.usage_df)

    with tabs[2]:
        st.markdown('<div class="section-card"><div class="section-title">Karten und Textvorschau</div>', unsafe_allow_html=True)
        if origin:
            info = st.columns(4)
            info[0].metric("Stadt", origin.city or "-")
            info[1].metric("Bundesland", origin.state or "-")
            info[2].metric("Latitude", f"{origin.lat:.6f}")
            info[3].metric("Longitude", f"{origin.lng:.6f}")
        else:
            st.warning("Adresse konnte nicht geocodiert werden oder Google Maps API Key fehlt. Die App funktioniert weiterhin mit Platzhalterlogik.")
        zoom_cols = st.columns(4)
        macro_zoom = zoom_cols[0].slider("Zoom Makrolage", 9.0, 17.0, 11.3, 0.1)
        micro_zoom = zoom_cols[1].slider("Zoom Mikrolage", 13.0, 20.0, 16.9, 0.1)
        distance_zoom = zoom_cols[2].slider("Zoom Standortentfernungen", 11.0, 18.0, 14.4, 0.1)
        luftbild_zoom = zoom_cols[3].slider("Zoom Luftbild", 14.0, 20.0, 17.2, 0.1)

        sticker_preview = default_marker_image()
        macro_places: List[Tuple[str, PlaceResult]] = []
        if nearby.get("station"):
            macro_places.append(("1", nearby["station"]))
        if nearby.get("airport"):
            macro_places.append(("2", nearby["airport"]))

        distance_places: List[Tuple[str, PlaceResult]] = []
        if nearby.get("supermarkets"):
            distance_places.append(("1", nearby["supermarkets"][0]))
        if nearby.get("bus_stop"):
            distance_places.append(("2a", nearby["bus_stop"]))
        if nearby.get("rail_station"):
            distance_places.append(("2b", nearby["rail_station"]))
        for i, p in enumerate(nearby.get("universities", [])[:3]):
            distance_places.append((f"3{chr(97 + i)}", p))
        for i, p in enumerate(nearby.get("highlights", [])[:2]):
            distance_places.append((f"4{chr(97 + i)}", p))

        macro_map_data = prepare_map(origin, mapbox_key, macro_zoom, 1400, 900, sticker_preview, macro_places, True)
        micro_map_data = prepare_map(origin, mapbox_key, micro_zoom, 1400, 900, sticker_preview, [], False)
        distance_map_data = prepare_map(origin, mapbox_key, distance_zoom, 1400, 900, sticker_preview, distance_places, True)
        luftbild_map_data = prepare_map(origin, mapbox_key, luftbild_zoom, 1400, 900, sticker_preview, [], False)

        p1, p2, p3 = st.columns(3)
        p1.image(macro_map_data["image"], caption="Makrolage", use_container_width=True)
        p2.image(micro_map_data["image"], caption="Mikrolage", use_container_width=True)
        p3.image(distance_map_data["image"], caption="Standortentfernungen", use_container_width=True)

        t1, t2, t3 = st.columns(3)
        t1.text_area("Vorhabensbeschreibung", paragraphs_to_plain_text(project_paragraphs), height=280)
        t2.text_area("Makrolage", macro_text, height=280)
        t3.text_area("Mikrolage", micro_text, height=280)
        st.markdown('</div>', unsafe_allow_html=True)

    with tabs[3]:
        st.markdown('<div class="section-card"><div class="section-title">Bilder und Zusatzfolien</div>', unsafe_allow_html=True)
        up1, up2, up3 = st.columns(3)
        title_image_file = up1.file_uploader("Titelbild", type=["png", "jpg", "jpeg", "webp"], key="title_image_upload")
        lageplan_file = up2.file_uploader("Lageplan", type=["png", "jpg", "jpeg", "webp"], key="lageplan_upload")
        flurkarte_file = up3.file_uploader("Flurkarte", type=["png", "jpg", "jpeg", "webp"], key="flurkarte_upload")
        up4, up5 = st.columns(2)
        luftbild_file = up4.file_uploader("Eigenes Luftbild (optional)", type=["png", "jpg", "jpeg", "webp"], key="luftbild_upload")
        sticker_file = up5.file_uploader("Objekt-Sticker / Marker (optional)", type=["png", "jpg", "jpeg", "webp"], key="sticker_upload")
        extra_categories = st.multiselect("Zusatzfolien", ["Bilder", "Grundrisse", "Sonstiges"], default=[])
        for category in extra_categories:
            extra_uploads[category] = st.file_uploader(f"{category} hochladen", type=["png", "jpg", "jpeg", "webp"], accept_multiple_files=True, key=f"extra_{slugify(category)}") or []

        preview_cols = st.columns(4)
        preview_cols[0].image(open_image_from_any(title_image_file) or make_placeholder_image(600, 360, "Titelbild", "noch nicht hochgeladen"), caption="Titelbild", use_container_width=True)
        preview_cols[1].image(open_image_from_any(lageplan_file) or make_placeholder_image(600, 360, "Lageplan", "optional"), caption="Lageplan", use_container_width=True)
        preview_cols[2].image(open_image_from_any(flurkarte_file) or make_placeholder_image(600, 360, "Flurkarte", "optional"), caption="Flurkarte", use_container_width=True)
        preview_cols[3].image(open_image_from_any(sticker_file) or default_marker_image() or make_placeholder_image(300, 300, "Sticker"), caption="Sticker", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with tabs[4]:
        st.markdown('<div class="section-card"><div class="section-title">Export</div>', unsafe_allow_html=True)
        title_img = open_image_from_any(title_image_file)
        lageplan_img = open_image_from_any(lageplan_file)
        flurkarte_img = open_image_from_any(flurkarte_file)
        sticker_img = open_image_from_any(sticker_file) or default_marker_image()
        macro_map_data = prepare_map(origin, mapbox_key, macro_zoom, 1600, 900, sticker_img, macro_places, True)
        micro_map_data = prepare_map(origin, mapbox_key, micro_zoom, 1600, 900, sticker_img, [], False)
        distance_map_data = prepare_map(origin, mapbox_key, distance_zoom, 1600, 900, sticker_img, distance_places, True)
        luftbild_map_data = prepare_map(origin, mapbox_key, luftbild_zoom, 1600, 900, sticker_img, [], False)
        luftbild_img = open_image_from_any(luftbild_file) or luftbild_map_data["image"]
        table_img = render_table_image(non_empty_usage_rows(st.session_state.usage_df), width=1800, height=760)
        distance_panel_img = render_distance_panel_image(nearby, width=760, height=980)

        total_count = usage_totals(st.session_state.usage_df).get("Anzahl", 0)
        station_text = nearby.get("station").distance_text if nearby.get("station") else "-"
        airport_text = nearby.get("airport").distance_text if nearby.get("airport") else "-"

        filename_base = sanitize_filename(st.session_state.title or OUTPUT_BASENAME)
        ppt_name = f"{filename_base}.pptx"
        xlsx_name = f"{filename_base}_Kennzahlen.xlsx"
        zip_name = f"{filename_base}_Export.zip"

        if st.button("Exposé erstellen", type="primary", use_container_width=True):
            with st.spinner("Exposé wird erstellt..."):
                payload = {
                    "logo_image": default_logo_image(),
                    "title": st.session_state.title or "Immobilien-Exposé",
                    "address_line1": address_line1,
                    "address_line2": address_line2,
                    "grundstueck": st.session_state.grundstueck or "-",
                    "mietflaeche": st.session_state.mietflaeche or "-",
                    "bgf": st.session_state.bgf or "-",
                    "stellplaetze": st.session_state.stellplaetze or "-",
                    "anzahl_formatted": format_integer(total_count),
                    "title_image": title_img,
                    "lageplan_image": lageplan_img,
                    "flurkarte_image": flurkarte_img,
                    "luftbild_image": luftbild_img,
                    "table_image": table_img,
                    "macro_map_image": macro_map_data["image"],
                    "micro_map_image": micro_map_data["image"],
                    "distance_map_image": distance_map_data["image"],
                    "distance_panel_image": distance_panel_img,
                    "project_paragraphs": project_paragraphs,
                    "macro_text": macro_text,
                    "micro_text": micro_text,
                    "station_text": station_text,
                    "airport_text": airport_text,
                    "extra_sections": {k: [open_image_from_any(x) for x in v] for k, v in extra_uploads.items()},
                }
                ppt_bytes = build_presentation(payload)
                xlsx_bytes = build_excel_workbook(
                    st.session_state.usage_df,
                    {
                        "title": st.session_state.title,
                        "address": st.session_state.address,
                        "grundstueck": st.session_state.grundstueck,
                        "mietflaeche": st.session_state.mietflaeche,
                        "bgf": st.session_state.bgf,
                        "stellplaetze": st.session_state.stellplaetze,
                    },
                )
                zip_bytes = make_zip_bundle({ppt_name: ppt_bytes, xlsx_name: xlsx_bytes})
                st.session_state.export_ppt = ppt_bytes
                st.session_state.export_xlsx = xlsx_bytes
                st.session_state.export_zip = zip_bytes
                st.session_state.export_files = {"ppt_name": ppt_name, "xlsx_name": xlsx_name, "zip_name": zip_name}
                st.success("Exposé und Excel-Berechnungsblatt wurden erstellt.")

        if st.session_state.export_ppt:
            names = st.session_state.export_files
            d1, d2, d3 = st.columns(3)
            d1.download_button("PowerPoint herunterladen", data=st.session_state.export_ppt, file_name=names.get("ppt_name", ppt_name), mime="application/vnd.openxmlformats-officedocument.presentationml.presentation", use_container_width=True)
            d2.download_button("Excel-Berechnungsblatt herunterladen", data=st.session_state.export_xlsx, file_name=names.get("xlsx_name", xlsx_name), mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", use_container_width=True)
            d3.download_button("Alles als ZIP herunterladen", data=st.session_state.export_zip, file_name=names.get("zip_name", zip_name), mime="application/zip", use_container_width=True)
            st.caption("Die Excel-Datei enthält Formeln für ME ⌀, NM monatlich und NM p.a. Eine direkte Excel-Doppelklick-Bearbeitung innerhalb der PowerPoint ist mit python-pptx nicht robust abbildbar; daher wird das Berechnungsblatt separat und sauber exportiert.")
        st.markdown('</div>', unsafe_allow_html=True)


if __name__ == "__main__":
    build_ui()
