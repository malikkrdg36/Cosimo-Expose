 (cd "$(git rev-parse --show-toplevel)" && git apply --3way <<'EOF' 
diff --git a/app.py b/app.py
index 9047f428c1bf6d39b36a31ca0042ad92894b6016..ef6102b69811cf902aa385720e9094bd011127e8 100644
--- a/app.py
+++ b/app.py
@@ -1,4470 +1,2298 @@
-============================================================
-COSIMO LOGIN GATE — SINGLE USER / PRODUCTIVE
-============================================================
+# ============================================================
+# COSIMO LOGIN GATE - SINGLE USER / PRODUCTIVE
+# ============================================================
 import os
 import base64
 import streamlit as st
 import time
+
 LOGIN_USER = "cosimo"
 LOGIN_PASS = "cs"
 
 if "cosimo_logged_in" not in st.session_state:
-st.session_state.cosimo_logged_in = False
+    st.session_state.cosimo_logged_in = False
 if "cosimo_failed" not in st.session_state:
-st.session_state.cosimo_failed = 0
+    st.session_state.cosimo_failed = 0
 if "cosimo_lock_until" not in st.session_state:
-st.session_state.cosimo_lock_until = 0.0
+    st.session_state.cosimo_lock_until = 0.0
 
-def cosimo_login():
-st.set_page_config(
-page_title="Cosimo Exposé Studio – Login",
-page_icon="🟥",
-layout="centered",
-initial_sidebar_state="collapsed",
-)
 
-assets_dir = os.path.join(os.path.dirname(__file__), "assets") if "__file__" in globals() else "assets"
-login_logo_path = None
-for ext in ("png", "jpg", "jpeg"):
-    p = os.path.join(assets_dir, f"logo.{ext}")
-    if os.path.exists(p):
-        login_logo_path = p
-        break
+def cosimo_login():
+    st.set_page_config(
+        page_title="Cosimo Expos Studio - Login",
+        page_icon="",
+        layout="centered",
+        initial_sidebar_state="collapsed",
+    )
 
-st.markdown(
-    """
-    <style>
-    section[data-testid="stSidebar"] {display:none !important;}
-    div[data-testid="collapsedControl"] {display:none !important;}
-
-    .stApp{ background: #EFF1F4; }
-
-    .login-card{
-        max-width:460px;
-        margin:100px auto;
-        padding:34px 32px 30px 32px;
-        border-radius:20px;
-        background: #FFFFFF;
-        box-shadow: 0 26px 80px rgba(0,0,0,.10);
-        border: 1px solid rgba(0,0,0,.08);
-        text-align:center;
-    }
+    assets_dir = os.path.join(os.path.dirname(__file__), "assets") if "__file__" in globals() else "assets"
+    login_logo_path = None
+    for ext in ("png", "jpg", "jpeg"):
+        p = os.path.join(assets_dir, f"logo.{ext}")
+        if os.path.exists(p):
+            login_logo_path = p
+            break
 
-    .login-logo-img{
-        display:flex;
-        align-items:center;
-        justify-content:center;
-        margin:0 0 10px 0;
-    }
-    .login-logo-img img{
-        width:100%;
-        max-width:250px;
-        height:auto;
-    }
-    .login-sub{
-        color:rgba(0,0,0,.55);
-        font-size:13px;
-        margin:8px 0 18px 0;
-    }
+    st.markdown(
+        """
+        <style>
+        section[data-testid="stSidebar"] {display:none !important;}
+        div[data-testid="collapsedControl"] {display:none !important;}
+
+        .stApp{ background: #EFF1F4; }
+
+        .login-card{
+            max-width:460px;
+            margin:100px auto;
+            padding:34px 32px 30px 32px;
+            border-radius:20px;
+            background: #FFFFFF;
+            box-shadow: 0 26px 80px rgba(0,0,0,.10);
+            border: 1px solid rgba(0,0,0,.08);
+            text-align:center;
+        }
+
+        .login-logo-wrap img{
+            display:block;
+            margin:0 auto 10px auto;
+            max-width:260px;
+            width:100%;
+            height:auto;
+        }
+        .login-sub{
+            color:rgba(0,0,0,.55);
+            font-size:13px;
+            margin:8px 0 18px 0;
+        }
+
+        .login-micro{
+            color:rgba(0,0,0,.48);
+            font-size:12px;
+            margin:0 0 16px 0;
+        }
+
+        .stTextInput label {color:#111 !important; font-weight:800 !important;}
+        .stTextInput input{
+            border-radius:12px !important;
+            background:#FFFFFF !important;
+            border: 1px solid rgba(0,0,0,.14) !important;
+            font-weight:700;
+            color:#111 !important;
+            padding:0.58rem 0.75rem !important;
+        }
+        .stTextInput input:focus{
+            outline:none !important;
+            border:1px solid rgba(224,5,24,.60) !important;
+            box-shadow:0 0 0 4px rgba(224,5,24,.14) !important;
+        }
+
+        .stButton button{
+            border-radius:12px !important;
+            background:#E00518 !important;
+            color:white !important;
+            font-weight:900 !important;
+            border: 1px solid rgba(224,5,24,.65) !important;
+            padding:0.78rem 1rem !important;
+            box-shadow:0 16px 45px rgba(224,5,24,.22);
+        }
+        .stButton button:hover{filter:brightness(1.03); transform:translateY(-1px);}
+        </style>
+        """,
+        unsafe_allow_html=True,
+    )
 
-    .login-micro{
-        color:rgba(0,0,0,.48);
-        font-size:12px;
-        margin:0 0 16px 0;
-    }
+    now = time.time()
+    if now < st.session_state.cosimo_lock_until:
+        wait = int(st.session_state.cosimo_lock_until - now)
+        st.error(f" Zu viele Fehlversuche - bitte {wait} Sekunden warten.")
+        st.stop()
+
+    st.markdown("<div class='login-card'>", unsafe_allow_html=True)
+
+    if login_logo_path:
+        try:
+            with open(login_logo_path, "rb") as f:
+                b64 = base64.b64encode(f.read()).decode("utf-8")
+            ext = os.path.splitext(login_logo_path)[1].lstrip(".").lower()
+            st.markdown(
+                f"<div class='login-logo-wrap'><img src='data:image/{ext};base64,{b64}' alt='Logo'></div>",
+                unsafe_allow_html=True,
+            )
+        except Exception:
+            st.image(login_logo_path, width=240)
 
-    .stTextInput label {color:#111 !important; font-weight:800 !important;}
-    .stTextInput input{
-        border-radius:12px !important;
-        background:#FFFFFF !important;
-        border: 1px solid rgba(0,0,0,.14) !important;
-        font-weight:700;
-        color:#111 !important;
-        padding:0.58rem 0.75rem !important;
-    }
-    .stTextInput input:focus{
-        outline:none !important;
-        border:1px solid rgba(224,5,24,.60) !important;
-        box-shadow:0 0 0 4px rgba(224,5,24,.14) !important;
-    }
+    st.markdown(
+        """
+        <div class="login-sub">Expos Studio - Geschuetzter Zugang</div>
+        <div class="login-micro">Bitte melden Sie sich mit Ihren Zugangsdaten an.</div>
+        """,
+        unsafe_allow_html=True,
+    )
 
-    .stButton button{
-        border-radius:12px !important;
-        background:#E00518 !important;
-        color:white !important;
-        font-weight:900 !important;
-        border: 1px solid rgba(224,5,24,.65) !important;
-        padding:0.78rem 1rem !important;
-        box-shadow:0 16px 45px rgba(224,5,24,.22);
-    }
-    .stButton button:hover{filter:brightness(1.03); transform:translateY(-1px);}
-    </style>
-    """,
-    unsafe_allow_html=True,
-)
+    user = st.text_input("ID")
+    pwd = st.text_input("Passwort", type="password")
 
-now = time.time()
-if now < st.session_state.cosimo_lock_until:
-    wait = int(st.session_state.cosimo_lock_until - now)
-    st.error(f"⛔ Zu viele Fehlversuche – bitte {wait} Sekunden warten.")
+    if st.button("LOGIN", use_container_width=True):
+        if user == LOGIN_USER and pwd == LOGIN_PASS:
+            st.session_state.cosimo_logged_in = True
+            st.session_state.cosimo_failed = 0
+            st.session_state.cosimo_lock_until = 0.0
+            st.rerun()
+        else:
+            st.session_state.cosimo_failed += 1
+            st.error("Falsche ID oder Passwort")
+            if st.session_state.cosimo_failed >= 5:
+                st.session_state.cosimo_lock_until = time.time() + 60
+                st.session_state.cosimo_failed = 0
+                st.error(" 60 Sekunden gesperrt")
+
+    st.markdown("</div>", unsafe_allow_html=True)
     st.stop()
 
-st.markdown("<div class='login-card'>", unsafe_allow_html=True)
-
-if login_logo_path:
-    try:
-        with open(login_logo_path, "rb") as f:
-            encoded = base64.b64encode(f.read()).decode("utf-8")
-        ext = os.path.splitext(login_logo_path)[1].lstrip(".").lower()
-        mime = "png" if ext not in ("jpg", "jpeg") else "jpeg"
-        st.markdown(
-            f"<div class='login-logo-img'><img src='data:image/{mime};base64,{encoded}' /></div>",
-            unsafe_allow_html=True,
-        )
-    except Exception:
-        st.image(login_logo_path, width=240)
-
-st.markdown(
-    """
-    <div class="login-sub">Exposé Studio · Geschützter Zugang</div>
-    <div class="login-micro">Bitte melden Sie sich mit Ihren Zugangsdaten an.</div>
-    """,
-    unsafe_allow_html=True,
-)
-
-user = st.text_input("ID")
-pwd = st.text_input("Passwort", type="password")
 
-if st.button("LOGIN", use_container_width=True):
-    if user == LOGIN_USER and pwd == LOGIN_PASS:
-        st.session_state.cosimo_logged_in = True
-        st.session_state.cosimo_failed = 0
-        st.session_state.cosimo_lock_until = 0.0
-        st.rerun()
-    else:
-        st.session_state.cosimo_failed += 1
-        st.error("Falsche ID oder Passwort")
-        if st.session_state.cosimo_failed >= 5:
-            st.session_state.cosimo_lock_until = time.time() + 60
-            st.session_state.cosimo_failed = 0
-            st.error("⛔ 60 Sekunden gesperrt")
-
-st.markdown("</div>", unsafe_allow_html=True)
-st.stop()
 if not st.session_state.cosimo_logged_in:
-cosimo_login()
-============================================================
-app.py — Cosimo Exposé Studio (DEUTSCH) + PPTX Generator (GOOGLE-ONLY)
-============================================================
+    cosimo_login()
+
+# ============================================================
+# app.py - Cosimo Expos Studio (DEUTSCH) + PPTX Generator (GOOGLE-ONLY)
+# ============================================================
 import re
 import math
 import requests
 from io import BytesIO
 from typing import List, Dict, Tuple, Optional
 from datetime import datetime
 from zoneinfo import ZoneInfo
+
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
 
-============================================================
-✅ LOCALHOST UI — CLEAN (nur Deutsch)
-============================================================
+# ============================================================
+#  LOCALHOST UI - CLEAN (nur Deutsch)
+# ============================================================
 UI_BG = "#F6F7F9"
 UI_CARD = "#FFFFFF"
 UI_CARD_2 = "#FBFBFD"
 UI_LINE = "rgba(0,0,0,0.06)"
 UI_TEXT = "#121212"
 UI_MUTED = "rgba(0,0,0,0.55)"
 UI_ACC = "#E00518"
-UI_HEAD = "#EEF0F4" # Titelbereich 1 Nummer dunkler
+UI_HEAD = "#EEF0F4"  # Titelbereich 1 Nummer dunkler
+
 st.markdown(
-f"""
-<style>
-section[data-testid="stSidebar"] {{display:none !important;}}
-div[data-testid="collapsedControl"] {{display:none !important;}}
-
-  html, body, [class*="css"] {{
-    font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial !important;
-  }}
-  .stApp {{
-    background: {UI_BG};
-    color: {UI_TEXT};
-  }}
-
-  /* Weniger Außenabstand => mehr Platz */
-  .block-container {{
-    padding-top: 0.55rem !important;
-    padding-bottom: 1rem !important;
-    padding-left: 0.75rem !important;
-    padding-right: 0.75rem !important;
-    max-width: 1240px !important;
-  }}
-
-  .cos-shell {{
-    border: 1px solid {UI_LINE};
-    border-radius: 20px;
-    background: {UI_CARD};
-    box-shadow: 0 18px 60px rgba(0,0,0,0.08);
-    padding: 14px 14px 6px 14px;
-  }}
-  .cos-header {{
-    display:flex; align-items:center; justify-content:space-between; gap:16px;
-    padding: 14px 16px;
-    border-radius: 16px;
-    background: {UI_HEAD};
-    border: 1px solid {UI_LINE};
-  }}
-  .cos-title {{
-    font-size: 22px; font-weight: 900; letter-spacing: -0.02em; margin:0; color:{UI_TEXT};
-  }}
-  .cos-sub {{
-    margin-top: 4px; color: rgba(0,0,0,0.62); font-size: 12.5px;
-  }}
-  .cos-stepper {{
-    display:flex; gap:10px; align-items:center; flex-wrap:wrap; margin-top: 10px;
-  }}
-  .step-chip {{
-    padding: 6px 10px; border-radius: 999px; font-size: 11.5px; font-weight: 800;
-    border: 1px solid {UI_LINE}; background: {UI_CARD_2}; color: {UI_MUTED};
-  }}
-  .step-chip.active {{
-    background: rgba(224,5,24,0.12); color: {UI_ACC}; border-color: rgba(224,5,24,0.25);
-  }}
-
-  .cos-card {{
-    border: 1px solid {UI_LINE};
-    border-radius: 16px;
-    background: {UI_CARD};
-    padding: 16px;
-    box-shadow: 0 8px 24px rgba(0,0,0,0.04);
-    margin-bottom: 14px;
-  }}
-  .cos-card-title {{
-    font-weight: 900; font-size: 14px; margin: 0 0 6px 0; color: {UI_TEXT};
-  }}
-  .cos-card-desc {{
-    color:{UI_MUTED}; font-size: 12px; margin-bottom: 12px;
-  }}
-
-  .h2 {{
-    font-weight: 900; font-size: 16px; margin: 0 0 10px 0; color: {UI_TEXT};
-  }}
-  .small-muted {{
-    color:{UI_MUTED}; font-size: 12px;
-  }}
-  hr {{
-    display:none;
-  }}
-  .cos-divider {{
-    height:1px;
-    background:{UI_LINE};
-    margin:12px 0;
-    border-radius:999px;
-  }}
-
-  .stButton > button,
-  .stDownloadButton > button {{
-    border-radius: 12px !important;
-    border: 1px solid rgba(224,5,24,0.55) !important;
-    background: {UI_ACC} !important;
-    color: white !important;
-    font-weight: 800 !important;
-    padding: 0.70rem 0.95rem !important;
-    box-shadow: 0 12px 30px rgba(224,5,24,0.16);
-  }}
-  .stButton > button:hover,
-  .stDownloadButton > button:hover {{
-    filter: brightness(1.03);
-    transform: translateY(-1px);
-  }}
-
-  .stTextInput input, .stNumberInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {{
-    border-radius: 12px !important;
-    border: 1px solid rgba(0,0,0,0.12) !important;
-    background: #FFFFFF !important;
-    color: #111 !important;
-    font-weight: 650 !important;
-  }}
-  .stTextInput label, .stNumberInput label, .stTextArea label, .stSelectbox label {{
-    color: {UI_TEXT} !important;
-    font-weight: 850 !important;
-  }}
-  .stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus {{
-    outline: none !important;
-    border: 1px solid rgba(224,5,24,0.70) !important;
-    box-shadow: 0 0 0 4px rgba(224,5,24,0.14) !important;
-  }}
-
-  div[data-testid="stDataFrame"] {{
-    border-radius: 16px;
-    overflow: hidden;
-    border: 1px solid rgba(0,0,0,0.08);
-  }}
-
-  .stCaption {{ color: {UI_MUTED} !important; }}
-</style>
-""",
-unsafe_allow_html=True,
+    f"""
+    <style>
+      section[data-testid="stSidebar"] {{display:none !important;}}
+      div[data-testid="collapsedControl"] {{display:none !important;}}
+
+      html, body, [class*="css"] {{
+        font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial !important;
+      }}
+      .stApp {{
+        background: {UI_BG};
+        color: {UI_TEXT};
+      }}
+
+      /* Weniger Aussenabstand => mehr Platz */
+      .block-container {{
+        padding-top: 0.55rem !important;
+        padding-bottom: 1rem !important;
+        padding-left: 0.75rem !important;
+        padding-right: 0.75rem !important;
+        max-width: 1240px !important;
+      }}
+
+      .cos-shell {{
+        border: 1px solid {UI_LINE};
+        border-radius: 20px;
+        background: {UI_CARD};
+        box-shadow: 0 18px 60px rgba(0,0,0,0.08);
+        padding: 14px 14px 6px 14px;
+      }}
+      .cos-header {{
+        display:flex; align-items:center; justify-content:space-between; gap:16px;
+        padding: 14px 16px;
+        border-radius: 16px;
+        background: {UI_HEAD};
+        border: 1px solid {UI_LINE};
+      }}
+      .cos-title {{
+        font-size: 22px; font-weight: 900; letter-spacing: -0.02em; margin:0; color:{UI_TEXT};
+      }}
+      .cos-sub {{
+        margin-top: 4px; color: rgba(0,0,0,0.62); font-size: 12.5px;
+      }}
+      .cos-stepper {{
+        display:flex; gap:10px; align-items:center; flex-wrap:wrap; margin-top: 10px;
+      }}
+      .step-chip {{
+        padding: 6px 10px; border-radius: 999px; font-size: 11.5px; font-weight: 800;
+        border: 1px solid {UI_LINE}; background: {UI_CARD_2}; color: {UI_MUTED};
+      }}
+      .step-chip.active {{
+        background: rgba(224,5,24,0.12); color: {UI_ACC}; border-color: rgba(224,5,24,0.25);
+      }}
+
+      .cos-card {{
+        border: 1px solid {UI_LINE};
+        border-radius: 16px;
+        background: {UI_CARD};
+        padding: 16px;
+        box-shadow: 0 8px 24px rgba(0,0,0,0.04);
+        margin-bottom: 14px;
+      }}
+      .cos-card-title {{
+        font-weight: 900; font-size: 14px; margin: 0 0 6px 0; color: {UI_TEXT};
+      }}
+      .cos-card-desc {{
+        color:{UI_MUTED}; font-size: 12px; margin-bottom: 12px;
+      }}
+
+      .h2 {{
+        font-weight: 900; font-size: 16px; margin: 0 0 10px 0; color: {UI_TEXT};
+      }}
+      .small-muted {{
+        color:{UI_MUTED}; font-size: 12px;
+      }}
+      hr {{
+        display:none;
+      }}
+      .cos-divider {{
+        height:1px;
+        background:{UI_LINE};
+        margin:12px 0;
+        border-radius:999px;
+      }}
+
+      .stButton > button,
+      .stDownloadButton > button {{
+        border-radius: 12px !important;
+        border: 1px solid rgba(224,5,24,0.55) !important;
+        background: {UI_ACC} !important;
+        color: white !important;
+        font-weight: 800 !important;
+        padding: 0.70rem 0.95rem !important;
+        box-shadow: 0 12px 30px rgba(224,5,24,0.16);
+      }}
+      .stButton > button:hover,
+      .stDownloadButton > button:hover {{
+        filter: brightness(1.03);
+        transform: translateY(-1px);
+      }}
+
+      .stTextInput input, .stNumberInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {{
+        border-radius: 12px !important;
+        border: 1px solid rgba(0,0,0,0.12) !important;
+        background: #FFFFFF !important;
+        color: #111 !important;
+        font-weight: 650 !important;
+      }}
+      .stTextInput label, .stNumberInput label, .stTextArea label, .stSelectbox label {{
+        color: {UI_TEXT} !important;
+        font-weight: 850 !important;
+      }}
+      .stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus {{
+        outline: none !important;
+        border: 1px solid rgba(224,5,24,0.70) !important;
+        box-shadow: 0 0 0 4px rgba(224,5,24,0.14) !important;
+      }}
+
+      div[data-testid="stDataFrame"] {{
+        border-radius: 16px;
+        overflow: hidden;
+        border: 1px solid rgba(0,0,0,0.08);
+      }}
+
+      .stCaption {{ color: {UI_MUTED} !important; }}
+    </style>
+    """,
+    unsafe_allow_html=True,
 )
+
 NBSP = "\u00A0"
 
-============================================================
-ENV / API (Streamlit Secrets FIRST)
-============================================================
+# ============================================================
+# ENV / API  (Streamlit Secrets FIRST)
+# ============================================================
 def get_secret(name: str) -> str:
-v = ""
-try:
-v = str(st.secrets.get(name, "")).strip()
-except Exception:
-v = ""
-if not v:
-v = (os.getenv(name) or "").strip()
-return v
+    v = ""
+    try:
+        v = str(st.secrets.get(name, "")).strip()
+    except Exception:
+        v = ""
+    if not v:
+        v = (os.getenv(name) or "").strip()
+    return v
+
 OPENAI_KEY = get_secret("OPENAI_API_KEY")
 if not OPENAI_KEY:
-st.error("OPENAI_API_KEY ist nicht gesetzt. (Settings → Secrets oder ENV)")
-st.stop()
+    st.error("OPENAI_API_KEY ist nicht gesetzt. (Settings  Secrets oder ENV)")
+    st.stop()
 
 GMAPS_KEY = get_secret("GOOGLE_MAPS_API_KEY")
 if not GMAPS_KEY:
-st.error("GOOGLE_MAPS_API_KEY ist nicht gesetzt. (Settings → Secrets oder ENV)")
-st.stop()
+    st.error("GOOGLE_MAPS_API_KEY ist nicht gesetzt. (Settings  Secrets oder ENV)")
+    st.stop()
 
-MAPBOX_KEY = get_secret("MAPBOX_API_KEY")
+try:
+    MAPBOX_KEY = st.secrets["MAPBOX_API_KEY"]
+except Exception:
+    MAPBOX_KEY = (os.getenv("MAPBOX_API_KEY") or "").strip()
 
 client = OpenAI(api_key=OPENAI_KEY)
 
-============================================================
-✅ PPTX COLORS
-============================================================
-ACC_RED = RGBColor(224, 5, 24) # #E00518 (Linie)
-TABLE_GREY = RGBColor(158, 157, 158) # #9e9d9e (Tabellenkopf)
+# ============================================================
+#  PPTX COLORS
+# ============================================================
+ACC_RED = RGBColor(224, 5, 24)                 # #E00518 (Linie)
+TABLE_GREY = RGBColor(158, 157, 158)           # #9e9d9e (Tabellenkopf)
+
 BG_LIGHT = RGBColor(245, 245, 245)
 HEADER_BG_DARK = RGBColor(235, 235, 235)
 SOFT_LIGHT = RGBColor(236, 236, 236)
 TILE_LIGHT = RGBColor(255, 255, 255)
 LINE_LIGHT = RGBColor(200, 200, 200)
 TEXT_DARK = RGBColor(20, 20, 20)
 TEXT_MUTED = RGBColor(90, 90, 90)
 
 PALETTE = {
-"BG": BG_LIGHT,
-"HEADER_BG": HEADER_BG_DARK,
-"LINE": LINE_LIGHT,
-"TILE": TILE_LIGHT,
-"ACC": ACC_RED,
-"GREY": TEXT_MUTED,
-"SOFT": SOFT_LIGHT,
-"TEXT_DARK": TEXT_DARK,
+    "BG": BG_LIGHT,
+    "HEADER_BG": HEADER_BG_DARK,
+    "LINE": LINE_LIGHT,
+    "TILE": TILE_LIGHT,
+    "ACC": ACC_RED,
+    "GREY": TEXT_MUTED,
+    "SOFT": SOFT_LIGHT,
+    "TEXT_DARK": TEXT_DARK,
 }
 
-============================================================
-ASSETS
-============================================================
-ASSETS_DIR = os.path.join(os.path.dirname(file), "assets") if "file" in globals() else "assets"
-============================================================
-Helpers: formatting
-============================================================
+# ============================================================
+# ASSETS
+# ============================================================
+ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets") if "__file__" in globals() else "assets"
+
+# ============================================================
+# Helpers: formatting
+# ============================================================
 def num_de(v: float, decimals=0, suffix="") -> str:
-fmt = f"{v:,.{decimals}f}"
-fmt = fmt.replace(",", "X").replace(".", ",").replace("X", ".")
-return f"{fmt}{suffix}"
+    fmt = f"{v:,.{decimals}f}"
+    fmt = fmt.replace(",", "X").replace(".", ",").replace("X", ".")
+    return f"{fmt}{suffix}"
+
 def euro(v: float, decimals=0) -> str:
-suf = f"{NBSP}€"
-return num_de(v, decimals, suf)
+    suf = f"{NBSP}EUR"
+    return num_de(v, decimals, suf)
 
 def area(v: float, decimals=0) -> str:
-suf = f"{NBSP}m²"
-return num_de(v, decimals, suf)
+    suf = f"{NBSP}m"
+    return num_de(v, decimals, suf)
 
 def dist_fmt(meters: Optional[float]) -> str:
-if meters is None:
-return "—"
-if meters < 1000:
-return f"{int(round(meters))}{NBSP}m"
-km = meters / 1000.0
-return f"{km:.1f}".replace(".", ",") + f"{NBSP}km"
+    if meters is None:
+        return "-"
+    if meters < 1000:
+        return f"{int(round(meters))}{NBSP}m"
+    km = meters / 1000.0
+    return f"{km:.1f}".replace(".", ",") + f"{NBSP}km"
 
 def sanitize_filename(s: str) -> str:
-s = (s or "").strip()
-s = s.replace("ß", "ss")
-s = re.sub(r"[^\w- ]+", "", s, flags=re.U)
-s = re.sub(r"\s+", "", s).strip("")
-return s or "Expose"
+    s = (s or "").strip()
+    s = s.replace("ss", "ss")
+    s = re.sub(r"[^\w\- ]+", "", s, flags=re.U)
+    s = re.sub(r"\s+", "_", s).strip("_")
+    return s or "Expose"
 
 def ellipsize(s: str, max_len: int) -> str:
-s = (s or "").strip()
-if len(s) <= max_len:
-return s
-return s[: max(0, max_len - 1)].rstrip() + "…"
-
-============================================================
-IMAGE HELPERS
-============================================================
+    s = (s or "").strip()
+    if len(s) <= max_len:
+        return s
+    return s[: max(0, max_len - 1)].rstrip() + "..."
+
+# ============================================================
+# IMAGE HELPERS
+# ============================================================
 def _remove_white_bg(img: PILImage.Image, threshold=245) -> PILImage.Image:
-img = img.convert("RGBA")
-px = img.getdata()
-new = []
-for r, g, b, a in px:
-if r >= threshold and g >= threshold and b >= threshold:
-new.append((r, g, b, 0))
-else:
-new.append((r, g, b, a))
-img.putdata(new)
-return img
+    img = img.convert("RGBA")
+    px = img.getdata()
+    new = []
+    for r, g, b, a in px:
+        if r >= threshold and g >= threshold and b >= threshold:
+            new.append((r, g, b, 0))
+        else:
+            new.append((r, g, b, a))
+    img.putdata(new)
+    return img
+
 def to_png_bytes_from_path(path: str, remove_white=False) -> Optional[BytesIO]:
-if not path or not os.path.exists(path):
-return None
-try:
-img = PILImage.open(path).convert("RGBA")
-if remove_white:
-img = _remove_white_bg(img, threshold=245)
-buf = BytesIO()
-img.save(buf, format="PNG")
-buf.seek(0)
-return buf
-except Exception:
-return None
+    if not path or not os.path.exists(path):
+        return None
+    try:
+        img = PILImage.open(path).convert("RGBA")
+        if remove_white:
+            img = _remove_white_bg(img, threshold=245)
+        buf = BytesIO()
+        img.save(buf, format="PNG")
+        buf.seek(0)
+        return buf
+    except Exception:
+        return None
 
 def crop_to_aspect(img: PILImage.Image, target_w: int, target_h: int) -> PILImage.Image:
-target_ratio = target_w / target_h
-w, h = img.size
-current_ratio = w / h
-if current_ratio > target_ratio:
-new_w = int(h * target_ratio)
-left = (w - new_w) // 2
-img = img.crop((left, 0, left + new_w, h))
-else:
-new_h = int(w / target_ratio)
-top = (h - new_h) // 2
-img = img.crop((0, top, w, top + new_h))
-return img.resize((target_w, target_h), resample=PILImage.LANCZOS)
+    target_ratio = target_w / target_h
+    w, h = img.size
+    current_ratio = w / h
+    if current_ratio > target_ratio:
+        new_w = int(h * target_ratio)
+        left = (w - new_w) // 2
+        img = img.crop((left, 0, left + new_w, h))
+    else:
+        new_h = int(w / target_ratio)
+        top = (h - new_h) // 2
+        img = img.crop((0, top, w, top + new_h))
+    return img.resize((target_w, target_h), resample=PILImage.LANCZOS)
 
 def image_fill_box_no_round(uploaded_or_buf, target_w=2600, target_h=1600) -> Optional[BytesIO]:
-if not uploaded_or_buf:
-return None
-try:
-if hasattr(uploaded_or_buf, "seek"):
-uploaded_or_buf.seek(0)
-img = PILImage.open(uploaded_or_buf).convert("RGBA")
-else:
-img = PILImage.open(uploaded_or_buf).convert("RGBA")
-img = crop_to_aspect(img, target_w, target_h)
-buf = BytesIO()
-img.save(buf, format="PNG")
-buf.seek(0)
-return buf
-except Exception:
-return None
+    if not uploaded_or_buf:
+        return None
+    try:
+        if hasattr(uploaded_or_buf, "seek"):
+            uploaded_or_buf.seek(0)
+            img = PILImage.open(uploaded_or_buf).convert("RGBA")
+        else:
+            img = PILImage.open(uploaded_or_buf).convert("RGBA")
+        img = crop_to_aspect(img, target_w, target_h)
+        buf = BytesIO()
+        img.save(buf, format="PNG")
+        buf.seek(0)
+        return buf
+    except Exception:
+        return None
 
 def build_logo_png() -> Optional[BytesIO]:
-for ext in ("png", "jpg", "jpeg"):
-p = os.path.join(ASSETS_DIR, f"logo.{ext}")
-b = to_png_bytes_from_path(p, remove_white=False)
-if b:
-return b
-return None
+    for ext in ("png", "jpg", "jpeg"):
+        p = os.path.join(ASSETS_DIR, f"logo.{ext}")
+        b = to_png_bytes_from_path(p, remove_white=False)
+        if b:
+            return b
+    return None
+
+def load_background_png() -> Optional[BytesIO]:
+    p = os.path.join(ASSETS_DIR, "background.png")
+    return to_png_bytes_from_path(p, remove_white=False)
 
 def load_org_diagram() -> Optional[BytesIO]:
-for ext in ("png", "jpg", "jpeg"):
-p = os.path.join(ASSETS_DIR, f"organigramm.{ext}")
-b = to_png_bytes_from_path(p, remove_white=False)
-if b:
-return b
-return None
+    for ext in ("png", "jpg", "jpeg"):
+        p = os.path.join(ASSETS_DIR, f"organigramm.{ext}")
+        b = to_png_bytes_from_path(p, remove_white=False)
+        if b:
+            return b
+    return None
 
 def load_ref_images() -> List[BytesIO]:
-out: List[BytesIO] = []
-for i in range(1, 5):
-found = None
-for ext in ("png", "jpg", "jpeg"):
-p = os.path.join(ASSETS_DIR, f"ref{i}.{ext}")
-b = to_png_bytes_from_path(p, remove_white=False)
-if b:
-found = b
-break
-if found:
-out.append(found)
-return out
-
-============================================================
-AI TEXT (Deutsch)
-============================================================
+    out: List[BytesIO] = []
+    for i in range(1, 5):
+        found = None
+        for ext in ("png", "jpg", "jpeg"):
+            p = os.path.join(ASSETS_DIR, f"ref{i}.{ext}")
+            b = to_png_bytes_from_path(p, remove_white=False)
+            if b:
+                found = b
+                break
+        if found:
+            out.append(found)
+    return out
+
+# ============================================================
+# AI TEXT (Deutsch)
+# ============================================================
 def ai_text(prompt: str) -> str:
-sys = (
-"Du bist ein sachlicher Immobilienanalyst für Banken/Investoren. "
-"Keine Markdown-Formatierung, keine Sternchen, keine Bulletpoints. "
-"Klar, kompakt, ohne Wiederholungen. Keine erfundenen Zahlen/Fakten."
-)
-r = client.chat.completions.create(
-model="gpt-4o-mini",
-temperature=0.25,
-messages=[{"role": "system", "content": sys}, {"role": "user", "content": prompt}],
-)
-return (r.choices[0].message.content or "").strip()
+    sys = (
+        "Du bist ein sachlicher Immobilienanalyst fuer Banken/Investoren. "
+        "Keine Markdown-Formatierung, keine Sternchen, keine Bulletpoints. "
+        "Klar, kompakt, ohne Wiederholungen. Keine erfundenen Zahlen/Fakten."
+    )
+    r = client.chat.completions.create(
+        model="gpt-4o-mini",
+        temperature=0.25,
+        messages=[{"role": "system", "content": sys}, {"role": "user", "content": prompt}],
+    )
+    return (r.choices[0].message.content or "").strip()
+
 def sanitize_ai(text: str, max_chars: int = 1600) -> str:
-t0 = text or ""
-t0 = re.sub(r"[#_>]+", "", t0)
-t0 = re.sub(r"^\s[-•]\s*", "", t0, flags=re.M)
-t0 = re.sub(r"\n{3,}", "\n\n", t0).strip()
-if max_chars and len(t0) > max_chars:
-t0 = t0[:max_chars].rstrip()
-return t0
-
-============================================================
-CALCULATIONS
-============================================================
+    t0 = text or ""
+    t0 = re.sub(r"[#_>]+", "", t0)
+    t0 = re.sub(r"^\s[-]\s*", "", t0, flags=re.M)
+    t0 = re.sub(r"\n{3,}", "\n\n", t0).strip()
+    if max_chars and len(t0) > max_chars:
+        t0 = t0[:max_chars].rstrip()
+    return t0
+
+# ============================================================
+# CALCULATIONS
+# ============================================================
 def safe_div(a: float, b: float) -> float:
-return 0.0 if not b else float(a) / float(b)
-============================================================
-ADDRESS HELPERS (Hausnummer ist in "street_full" enthalten)
-============================================================
+    return 0.0 if not b else float(a) / float(b)
+
+# ============================================================
+# ADDRESS HELPERS  (Hausnummer ist in "street_full" enthalten)
+# ============================================================
 def full_address_for_maps(street_full: str, city: str) -> str:
-street_full = (street_full or "").strip()
-city = (city or "").strip()
-return f"{street_full}, {city}".strip().strip(",")
-============================================================
-GOOGLE MAPS HELPERS (Deutsch)
-============================================================
+    street_full = (street_full or "").strip()
+    city = (city or "").strip()
+    return f"{street_full}, {city}".strip().strip(",")
+
+# ============================================================
+# GOOGLE MAPS HELPERS (Deutsch)
+# ============================================================
 def gmaps_get(url, params, timeout=25):
-r = requests.get(url, params=params, timeout=timeout)
-if r.status_code != 200:
-raise RuntimeError(f"Google API HTTP {r.status_code}")
-return r.json()
+    r = requests.get(url, params=params, timeout=timeout)
+    if r.status_code != 200:
+        raise RuntimeError(f"Google API HTTP {r.status_code}")
+    return r.json()
+
 def geocode(address: str) -> Tuple[float, float, str]:
-url = "https://maps.googleapis.com/maps/api/geocode/json"
-data = gmaps_get(url, {"address": address, "key": GMAPS_KEY, "language": "de"})
-if data.get("status") != "OK":
-raise RuntimeError(f"Geocoding fehlgeschlagen: {data.get('status')}")
-res = data["results"][0]
-loc = res["geometry"]["location"]
-return float(loc["lat"]), float(loc["lng"]), res.get("formatted_address", address)
+    url = "https://maps.googleapis.com/maps/api/geocode/json"
+    data = gmaps_get(url, {"address": address, "key": GMAPS_KEY, "language": "de"})
+    if data.get("status") != "OK":
+        raise RuntimeError(f"Geocoding fehlgeschlagen: {data.get('status')}")
+    res = data["results"][0]
+    loc = res["geometry"]["location"]
+    return float(loc["lat"]), float(loc["lng"]), res.get("formatted_address", address)
 
 def places_nearby(lat: float, lng: float, place_type: str, radius: int, max_results: int):
-url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
-data = gmaps_get(
-url,
-{
-"location": f"{lat},{lng}",
-"radius": radius,
-"type": place_type,
-"language": "de",
-"key": GMAPS_KEY,
-},
-)
-if data.get("status") not in ("OK", "ZERO_RESULTS"):
-return []
-out = []
-for rr in data.get("results", [])[:max_results]:
-loc = rr.get("geometry", {}).get("location", {})
-out.append({"name": rr.get("name"), "lat": loc.get("lat"), "lng": loc.get("lng"), "types": rr.get("types", [])})
-return out
+    url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
+    data = gmaps_get(
+        url,
+        {
+            "location": f"{lat},{lng}",
+            "radius": radius,
+            "type": place_type,
+            "language": "de",
+            "key": GMAPS_KEY,
+        },
+    )
+    if data.get("status") not in ("OK", "ZERO_RESULTS"):
+        return []
+    out = []
+    for rr in data.get("results", [])[:max_results]:
+        loc = rr.get("geometry", {}).get("location", {})
+        out.append({"name": rr.get("name"), "lat": loc.get("lat"), "lng": loc.get("lng"), "types": rr.get("types", [])})
+    return out
 
 def distance_matrix(origin_lat: float, origin_lng: float, dests: List[Tuple[float, float]], mode="driving"):
-if not dests:
-return []
-url = "https://maps.googleapis.com/maps/api/distancematrix/json"
-destinations = "|".join([f"{d[0]},{d[1]}" for d in dests])
-data = gmaps_get(
-url,
-{
-"origins": f"{origin_lat},{origin_lng}",
-"destinations": destinations,
-"mode": mode,
-"units": "metric",
-"language": "de",
-"key": GMAPS_KEY,
-},
-)
-if data.get("status") != "OK":
-return [{"distance_m": None} for _ in dests]
-elements = data["rows"][0]["elements"]
-out = []
-for el in elements:
-if el.get("status") != "OK":
-out.append({"distance_m": None})
-else:
-out.append({"distance_m": float(el["distance"]["value"])})
-return out
+    if not dests:
+        return []
+    url = "https://maps.googleapis.com/maps/api/distancematrix/json"
+    destinations = "|".join([f"{d[0]},{d[1]}" for d in dests])
+    data = gmaps_get(
+        url,
+        {
+            "origins": f"{origin_lat},{origin_lng}",
+            "destinations": destinations,
+            "mode": mode,
+            "units": "metric",
+            "language": "de",
+            "key": GMAPS_KEY,
+        },
+    )
+    if data.get("status") != "OK":
+        return [{"distance_m": None} for _ in dests]
+    elements = data["rows"][0]["elements"]
+    out = []
+    for el in elements:
+        if el.get("status") != "OK":
+            out.append({"distance_m": None})
+        else:
+            out.append({"distance_m": float(el["distance"]["value"])})
+    return out
 
 def normalize_place_name(name: str) -> str:
-n = (name or "").strip()
-n = re.sub(r"\bCentral Station\b", "Hauptbahnhof", n, flags=re.I)
-n = re.sub(r"\bMain Station\b", "Hauptbahnhof", n, flags=re.I)
-return n
+    n = (name or "").strip()
+    n = re.sub(r"\bCentral Station\b", "Hauptbahnhof", n, flags=re.I)
+    n = re.sub(r"\bMain Station\b", "Hauptbahnhof", n, flags=re.I)
+    return n
 
 def label_from_types(types: List[str], fallback: str) -> str:
-tset = set(types or [])
-if "lodging" in tset:
-return "Hotel"
-if "train_station" in tset or "transit_station" in tset:
-return "Bahnhof"
-if "airport" in tset:
-return "Flughafen"
-if "supermarket" in tset or "grocery_or_supermarket" in tset:
-return "Supermarkt"
-if "convention_center" in tset:
-return "Messe"
-return fallback
+    tset = set(types or [])
+    if "lodging" in tset:
+        return "Hotel"
+    if "train_station" in tset or "transit_station" in tset:
+        return "Bahnhof"
+    if "airport" in tset:
+        return "Flughafen"
+    if "supermarket" in tset or "grocery_or_supermarket" in tset:
+        return "Supermarkt"
+    if "convention_center" in tset:
+        return "Messe"
+    return fallback
 
 def pick_pois_for_macro(lat: float, lng: float) -> List[Dict]:
-candidates = []
-candidates += [{"fallback_label": "Bahnhof", "p": p} for p in places_nearby(lat, lng, "train_station", 30000, 3)]
-candidates += [{"fallback_label": "Flughafen", "p": p} for p in places_nearby(lat, lng, "airport", 90000, 3)]
-candidates += [{"fallback_label": "Messe", "p": p} for p in places_nearby(lat, lng, "convention_center", 90000, 3)]
-uniq, seen = [], set()
-for c in candidates:
-name = (c["p"].get("name") or "").strip().lower()
-if not name or name in seen:
-continue
-seen.add(name)
-uniq.append(c)
-dests = [(c["p"]["lat"], c["p"]["lng"]) for c in uniq if c["p"].get("lat") and c["p"].get("lng")]
-dists = distance_matrix(lat, lng, dests, mode="driving")
-enriched = []
-for i, c in enumerate(uniq):
-p = c["p"]
-label = label_from_types(p.get("types", []), c["fallback_label"])
-enriched.append(
-{"label": label, "name": normalize_place_name(p.get("name")), "lat": p.get("lat"), "lng": p.get("lng"),
-"distance_m": dists[i]["distance_m"] if i < len(dists) else None}
-)
-enriched.sort(key=lambda x: (x["distance_m"] is None, x["distance_m"] if x["distance_m"] is not None else 10**12))
-return enriched[:6]
+    candidates = []
+    candidates += [{"fallback_label": "Bahnhof", "p": p} for p in places_nearby(lat, lng, "train_station", 30000, 3)]
+    candidates += [{"fallback_label": "Flughafen", "p": p} for p in places_nearby(lat, lng, "airport", 90000, 3)]
+    candidates += [{"fallback_label": "Messe", "p": p} for p in places_nearby(lat, lng, "convention_center", 90000, 3)]
+    uniq, seen = [], set()
+    for c in candidates:
+        name = (c["p"].get("name") or "").strip().lower()
+        if not name or name in seen:
+            continue
+        seen.add(name)
+        uniq.append(c)
+    dests = [(c["p"]["lat"], c["p"]["lng"]) for c in uniq if c["p"].get("lat") and c["p"].get("lng")]
+    dists = distance_matrix(lat, lng, dests, mode="driving")
+    enriched = []
+    for i, c in enumerate(uniq):
+        p = c["p"]
+        label = label_from_types(p.get("types", []), c["fallback_label"])
+        enriched.append(
+            {"label": label, "name": normalize_place_name(p.get("name")), "lat": p.get("lat"), "lng": p.get("lng"),
+             "distance_m": dists[i]["distance_m"] if i < len(dists) else None}
+        )
+    enriched.sort(key=lambda x: (x["distance_m"] is None, x["distance_m"] if x["distance_m"] is not None else 10**12))
+    return enriched[:6]
 
 def pick_pois_for_micro(lat: float, lng: float) -> List[Dict]:
-tr = places_nearby(lat, lng, "train_station", 7000, 4)
-su = places_nearby(lat, lng, "supermarket", 2500, 6)
-ho = places_nearby(lat, lng, "lodging", 6000, 6)
-
-def dist_list(pl, label: str, mode="walking"):
-    dests = [(p["lat"], p["lng"]) for p in pl if p.get("lat") and p.get("lng")]
-    d = distance_matrix(lat, lng, dests, mode=mode)
-    out = []
-    for i, p in enumerate(pl):
-        real_label = label_from_types(p.get("types", []), label)
-        out.append({"name": normalize_place_name(p["name"]), "lat": p.get("lat"), "lng": p.get("lng"),
-                    "distance_m": d[i]["distance_m"] if i < len(d) else None, "label": real_label})
-    out.sort(key=lambda x: (x["distance_m"] is None, x["distance_m"] if x["distance_m"] is not None else 10**12))
-    return out
+    tr = places_nearby(lat, lng, "train_station", 7000, 4)
+    su = places_nearby(lat, lng, "supermarket", 2500, 6)
+    ho = places_nearby(lat, lng, "lodging", 6000, 6)
+
+    def dist_list(pl, label: str, mode="walking"):
+        dests = [(p["lat"], p["lng"]) for p in pl if p.get("lat") and p.get("lng")]
+        d = distance_matrix(lat, lng, dests, mode=mode)
+        out = []
+        for i, p in enumerate(pl):
+            real_label = label_from_types(p.get("types", []), label)
+            out.append({"name": normalize_place_name(p["name"]), "lat": p.get("lat"), "lng": p.get("lng"),
+                        "distance_m": d[i]["distance_m"] if i < len(d) else None, "label": real_label})
+        out.sort(key=lambda x: (x["distance_m"] is None, x["distance_m"] if x["distance_m"] is not None else 10**12))
+        return out
+
+    flat = []
+    flat += dist_list(tr, "Bahnhof", "walking")
+    flat += dist_list(su, "Supermarkt", "walking")
+    flat += dist_list(ho, "Hotel", "driving")
+    flat.sort(key=lambda x: (x["distance_m"] is None, x["distance_m"] if x["distance_m"] is not None else 10**12))
+    return flat[:6]
+
+def gmaps_static_image(center: str, zoom: int, size="640x360", scale=2, maptype="hybrid") -> BytesIO:
+    if not MAPBOX_KEY:
+        raise RuntimeError("Mapbox API Key fehlt")
+    zoom = int(max(0, min(22, int(zoom))))
+    size = size or "640x360"
+    try:
+        width_str, height_str = size.lower().split("x")
+        width, height = int(width_str), int(height_str)
+    except Exception:
+        width, height = 640, 360
+    scale = int(scale or 1)
+    scale_suffix = "@2x" if scale == 2 else ""
+    lat_str, lng_str = center.split(",")
+    lat = float(lat_str.strip())
+    lng = float(lng_str.strip())
+    url = f"https://api.mapbox.com/styles/v1/mapbox/satellite-v9/static/{lng},{lat},{zoom}/{width}x{height}{scale_suffix}"
+    params = {"access_token": MAPBOX_KEY}
+    r = requests.get(url, params=params, timeout=25)
+    if r.status_code != 200 or not r.content:
+        raise RuntimeError(f"Mapbox Static Fehler (HTTP {r.status_code}).")
+    return BytesIO(r.content)
 
-flat = []
-flat += dist_list(tr, "Bahnhof", "walking")
-flat += dist_list(su, "Supermarkt", "walking")
-flat += dist_list(ho, "Hotel", "driving")
-flat.sort(key=lambda x: (x["distance_m"] is None, x["distance_m"] if x["distance_m"] is not None else 10**12))
-return flat[:6]
-def mapbox_static_image(center: str, zoom: int, size="640x360", scale=2) -> BytesIO:
-if not MAPBOX_KEY:
-raise RuntimeError("Mapbox API Key fehlt.")
-zoom = int(max(0, min(22, int(zoom))))
-try:
-width, height = [int(x) for x in str(size).lower().split("x")]
-except Exception:
-width, height = 640, 360
-scale = 2 if int(scale) == 2 else 1
-suffix = "@2x" if scale == 2 else ""
-lat_str, lng_str = [x.strip() for x in center.split(",")]
-url = (
-"https://api.mapbox.com/styles/v1/mapbox/satellite-v9/static/"
-f"{float(lng_str)},{float(lat_str)},{zoom}/{width}x{height}{suffix}"
-)
-r = requests.get(url, params={"access_token": MAPBOX_KEY}, timeout=25)
-if r.status_code != 200 or not r.content:
-raise RuntimeError(f"Mapbox Static Fehler (HTTP {r.status_code}).")
-return BytesIO(r.content)
 def _make_map_placeholder_png(text: str, w: int = 1280, h: int = 720) -> BytesIO:
-img = PILImage.new("RGBA", (w, h), (236, 236, 236, 255))
-draw = ImageDraw.Draw(img)
-try:
-font = ImageFont.truetype("Arial.ttf", 42)
-except Exception:
-font = ImageFont.load_default()
-txt = (text or "").strip() or "Karte aktuell nicht verfügbar."
-words = txt.split()
-lines = []
-cur = ""
-for wd in words:
-test = (cur + " " + wd).strip()
-if len(test) > 34 and cur:
-lines.append(cur)
-cur = wd
-else:
-cur = test
-if cur:
-lines.append(cur)
-lines = lines[:4]
-total_h = 0
-sizes = []
-for ln in lines:
-bbox = draw.textbbox((0, 0), ln, font=font)
-th = bbox[3] - bbox[1]
-sizes.append((bbox, th))
-total_h += th + 14
-total_h = max(1, total_h - 14)
-y = (h - total_h) // 2
-for i, ln in enumerate(lines):
-bbox, th = sizes[i]
-tw = bbox[2] - bbox[0]
-x = (w - tw) // 2
-draw.text((x, y), ln, fill=(90, 90, 90, 255), font=font)
-y += th + 14
-out = BytesIO()
-img.save(out, format="PNG")
-out.seek(0)
-return out
+    img = PILImage.new("RGBA", (w, h), (236, 236, 236, 255))
+    draw = ImageDraw.Draw(img)
+    try:
+        font = ImageFont.truetype("Arial.ttf", 42)
+    except Exception:
+        font = ImageFont.load_default()
+    txt = (text or "").strip() or "Karte aktuell nicht verfuegbar."
+    words = txt.split()
+    lines = []
+    cur = ""
+    for wd in words:
+        test = (cur + " " + wd).strip()
+        if len(test) > 34 and cur:
+            lines.append(cur)
+            cur = wd
+        else:
+            cur = test
+    if cur:
+        lines.append(cur)
+    lines = lines[:4]
+    total_h = 0
+    sizes = []
+    for ln in lines:
+        bbox = draw.textbbox((0, 0), ln, font=font)
+        th = bbox[3] - bbox[1]
+        sizes.append((bbox, th))
+        total_h += th + 14
+    total_h = max(1, total_h - 14)
+    y = (h - total_h) // 2
+    for i, ln in enumerate(lines):
+        bbox, th = sizes[i]
+        tw = bbox[2] - bbox[0]
+        x = (w - tw) // 2
+        draw.text((x, y), ln, fill=(90, 90, 90, 255), font=font)
+        y += th + 14
+    out = BytesIO()
+    img.save(out, format="PNG")
+    out.seek(0)
+    return out
 
 def _latlng_to_pixel(lat: float, lng: float, zoom: int) -> Tuple[float, float]:
-siny = math.sin(lat * math.pi / 180.0)
-siny = min(max(siny, -0.9999), 0.9999)
-scale = 256 * (2 ** zoom)
-x = (lng + 180.0) / 360.0 * scale
-y = (0.5 - math.log((1 + siny) / (1 - siny)) / (4 * math.pi)) * scale
-return x, y
+    siny = math.sin(lat * math.pi / 180.0)
+    siny = min(max(siny, -0.9999), 0.9999)
+    scale = 256 * (2 ** zoom)
+    x = (lng + 180.0) / 360.0 * scale
+    y = (0.5 - math.log((1 + siny) / (1 - siny)) / (4 * math.pi)) * scale
+    return x, y
 
 def overlay_markers_on_static_map(
-base_img_bytes: BytesIO,
-center_lat: float,
-center_lng: float,
-zoom: int,
-pois: List[Dict],
-show_poi_badges: bool = True,
-project_color=(224, 5, 24, 255),
+    base_img_bytes: BytesIO,
+    center_lat: float,
+    center_lng: float,
+    zoom: int,
+    pois: List[Dict],
+    show_poi_badges: bool = True,
+    project_color=(224, 5, 24, 255),
 ) -> BytesIO:
-base_img_bytes.seek(0)
-img = PILImage.open(base_img_bytes).convert("RGBA")
-W, H = img.size
-cx, cy = _latlng_to_pixel(center_lat, center_lng, zoom)
-tlx = cx - W / 2.0
-tly = cy - H / 2.0
-
-def world_to_img(lat, lng):
-    xw, yw = _latlng_to_pixel(lat, lng, zoom)
-    return (xw - tlx, yw - tly)
-
-draw = ImageDraw.Draw(img)
-try:
-    font = ImageFont.truetype("Arial.ttf", 26)
-except Exception:
-    font = ImageFont.load_default()
-
-RED = project_color
-
-# Standort (Zielscheibe) — immer
-px, py = world_to_img(center_lat, center_lng)
-r_outer = 18
-r_inner = 6
-draw.ellipse((px - (r_outer + 7), py - (r_outer + 7), px + (r_outer + 7), py + (r_outer + 7)), fill=(255, 255, 255, 215))
-draw.ellipse((px - r_outer, py - r_outer, px + r_outer, py + r_outer), outline=RED, width=6)
-draw.ellipse((px - r_inner, py - r_inner, px + r_inner, py + r_inner), fill=RED)
+    base_img_bytes.seek(0)
+    img = PILImage.open(base_img_bytes).convert("RGBA")
+    W, H = img.size
+    cx, cy = _latlng_to_pixel(center_lat, center_lng, zoom)
+    tlx = cx - W / 2.0
+    tly = cy - H / 2.0
+
+    def world_to_img(lat, lng):
+        xw, yw = _latlng_to_pixel(lat, lng, zoom)
+        return (xw - tlx, yw - tly)
+
+    draw = ImageDraw.Draw(img)
+    try:
+        font = ImageFont.truetype("Arial.ttf", 28)
+    except Exception:
+        font = ImageFont.load_default()
+
+    RED = project_color
+
+    # Standort (Zielscheibe) - immer
+    px, py = world_to_img(center_lat, center_lng)
+    r_outer = 16
+    r_inner = 5
+    draw.ellipse((px - (r_outer + 8), py - (r_outer + 8), px + (r_outer + 8), py + (r_outer + 8)), fill=(255, 255, 255, 210))
+    draw.ellipse((px - r_outer, py - r_outer, px + r_outer, py + r_outer), outline=RED, width=5)
+    draw.ellipse((px - r_inner, py - r_inner, px + r_inner, py + r_inner), fill=RED)
+
+    if not show_poi_badges:
+        out = BytesIO()
+        img.save(out, format="PNG")
+        out.seek(0)
+        return out
+
+    def draw_centered_text(x, y, text, fill, shadow=False):
+        try:
+            if shadow:
+                draw.text((x + 1, y + 1), text, fill=(0, 0, 0, 120), font=font, anchor="mm")
+            draw.text((x, y), text, fill=fill, font=font, anchor="mm")
+        except TypeError:
+            bbox = draw.textbbox((0, 0), text, font=font)
+            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
+            if shadow:
+                draw.text((x - tw / 2 + 1, y - th / 2 + 1), text, fill=(0, 0, 0, 120), font=font)
+            draw.text((x - tw / 2, y - th / 2), text, fill=fill, font=font)
+
+    badge_r = 16
+    for i, p in enumerate((pois or [])[:6], start=1):
+        plat, plng = p.get("lat"), p.get("lng")
+        if plat is None or plng is None:
+            continue
+        x, y = world_to_img(plat, plng)
+        draw.ellipse((x - (badge_r + 6), y - (badge_r + 6), x + (badge_r + 6), y + (badge_r + 6)), fill=(255, 255, 255, 230))
+        draw.ellipse((x - badge_r, y - badge_r, x + badge_r, y + badge_r), fill=RED)
+        draw_centered_text(x, y, str(i), fill=(255, 255, 255, 255), shadow=True)
 
-if not show_poi_badges:
     out = BytesIO()
     img.save(out, format="PNG")
     out.seek(0)
     return out
 
-def draw_centered_text(x, y, text, fill, shadow=False):
-    try:
-        if shadow:
-            draw.text((x + 2, y + 2), text, fill=(0, 0, 0, 110), font=font, anchor="mm")
-        draw.text((x, y), text, fill=fill, font=font, anchor="mm")
-    except TypeError:
-        bbox = draw.textbbox((0, 0), text, font=font)
-        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
-        if shadow:
-            draw.text((x - tw / 2 + 2, y - th / 2 + 2), text, fill=(0, 0, 0, 110), font=font)
-        draw.text((x - tw / 2, y - th / 2), text, fill=fill, font=font)
-
-badge_r = 18
-for i, p in enumerate((pois or [])[:6], start=1):
-    plat, plng = p.get("lat"), p.get("lng")
-    if plat is None or plng is None:
-        continue
-    x, y = world_to_img(plat, plng)
-    draw.ellipse((x - (badge_r + 10), y - (badge_r + 10), x + (badge_r + 10), y + (badge_r + 10)), fill=(255, 255, 255, 235))
-    draw.ellipse((x - badge_r, y - badge_r, x + badge_r, y + badge_r), fill=RED)
-    draw_centered_text(x, y, str(i), fill=(255, 255, 255, 255), shadow=True)
-
-out = BytesIO()
-img.save(out, format="PNG")
-out.seek(0)
-return out
 def try_build_map_with_fallback(lat: float, lng: float, zoom: int, pois: List[Dict], show_distances: bool) -> BytesIO:
-try:
-base = mapbox_static_image(center=f"{lat},{lng}", zoom=zoom)
-return overlay_markers_on_static_map(
-base, lat, lng, zoom, pois,
-show_poi_badges=bool(show_distances),
-project_color=(224, 5, 24, 255),
-)
-except Exception as e:
-msg = str(e)
-if "Mapbox" in msg or "MAPBOX" in msg:
-msg = f"Karte aktuell nicht verfügbar. ({msg})"
-else:
-msg = f"Karte aktuell nicht verfügbar. ({msg})"
-return _make_map_placeholder_png(msg, w=1280, h=720)
-============================================================
-PPTX PRIMITIVES
-============================================================
+    try:
+        base = gmaps_static_image(center=f"{lat},{lng}", zoom=zoom, maptype="hybrid")
+        return overlay_markers_on_static_map(
+            base, lat, lng, zoom, pois,
+            show_poi_badges=bool(show_distances),
+            project_color=(224, 5, 24, 255),
+        )
+    except Exception as e:
+        msg = str(e)
+        if "403" in msg:
+            msg = "Mapbox: 403 (Key/Restriktionen)"
+        elif "400" in msg:
+            msg = "Mapbox: 400 (Parameter/Size/Zoom)"
+        else:
+            msg = f"Karte aktuell nicht verfuegbar. ({msg})"
+        return _make_map_placeholder_png(msg, w=1280, h=720)
+
+# ============================================================
+# PPTX PRIMITIVES
+# ============================================================
 def _estimate_lines(text: str, chars_per_line: int) -> int:
-if not text:
-return 1
-lines = 0
-for para in text.split("\n"):
-para = para.strip()
-if not para:
-lines += 1
-continue
-lines += max(1, math.ceil(len(para) / max(1, chars_per_line)))
-return max(1, lines)
+    if not text:
+        return 1
+    lines = 0
+    for para in text.split("\n"):
+        para = para.strip()
+        if not para:
+            lines += 1
+            continue
+        lines += max(1, math.ceil(len(para) / max(1, chars_per_line)))
+    return max(1, lines)
+
 def add_textbox(
-slide, x, y, w, h, text, size=12, bold=False, color=RGBColor(20, 20, 20),
-align=PP_ALIGN.LEFT, leading=1.10, pad=8, v_anchor=MSO_ANCHOR.TOP
+    slide, x, y, w, h, text, size=12, bold=False, color=RGBColor(20, 20, 20),
+    align=PP_ALIGN.LEFT, leading=1.10, pad=8, v_anchor=MSO_ANCHOR.TOP
 ):
-tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
-tf = tb.text_frame
-tf.clear()
-tf.word_wrap = True
-tf.margin_left = Pt(pad)
-tf.margin_right = Pt(pad)
-tf.margin_top = Pt(6)
-tf.margin_bottom = Pt(6)
-tf.vertical_anchor = v_anchor
-
-p = tf.paragraphs[0]
-p.alignment = align
-p.line_spacing = leading
-
-run = p.add_run()
-run.text = text or ""
-run.font.size = Pt(size)
-run.font.bold = bold
-run.font.color.rgb = color
-return tb
+    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
+    tf = tb.text_frame
+    tf.clear()
+    tf.word_wrap = True
+    tf.margin_left = Pt(pad)
+    tf.margin_right = Pt(pad)
+    tf.margin_top = Pt(6)
+    tf.margin_bottom = Pt(6)
+    tf.vertical_anchor = v_anchor
+
+    p = tf.paragraphs[0]
+    p.alignment = align
+    p.line_spacing = leading
+
+    run = p.add_run()
+    run.text = text or ""
+    run.font.size = Pt(size)
+    run.font.bold = bold
+    run.font.color.rgb = color
+    return tb
+
 def add_text_autofit(
-slide, x, y, w, h, text, start_size=12, min_size=7.0, color=RGBColor(20, 20, 20),
-bold=False, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.TOP
+    slide, x, y, w, h, text, start_size=12, min_size=7.0, color=RGBColor(20, 20, 20),
+    bold=False, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.TOP
 ):
-size = float(start_size)
-while size >= float(min_size):
-chars_per_line = int((w * 12.0) * (11.0 / size))
-est_lines = _estimate_lines(text or "", max(10, chars_per_line))
-needed_h = est_lines * ((size / 72.0) * 1.14) + 0.20
-if needed_h <= h:
-break
-size -= 0.5
-return add_textbox(slide, x, y, w, h, text, size=size, bold=bold, color=color, align=align, v_anchor=v_anchor)
+    size = float(start_size)
+    while size >= float(min_size):
+        chars_per_line = int((w * 12.0) * (11.0 / size))
+        est_lines = _estimate_lines(text or "", max(10, chars_per_line))
+        needed_h = est_lines * ((size / 72.0) * 1.14) + 0.20
+        if needed_h <= h:
+            break
+        size -= 0.5
+    return add_textbox(slide, x, y, w, h, text, size=size, bold=bold, color=color, align=align, v_anchor=v_anchor)
+
 def add_textbox_compact(
-slide, x, y, w, h, text, size=10.0, bold=False, color=RGBColor(20, 20, 20),
-align=PP_ALIGN.LEFT, leading=1.05, pad_lr=3, pad_tb=1, v_anchor=MSO_ANCHOR.MIDDLE
+    slide, x, y, w, h, text, size=10.0, bold=False, color=RGBColor(20, 20, 20),
+    align=PP_ALIGN.LEFT, leading=1.05, pad_lr=3, pad_tb=1, v_anchor=MSO_ANCHOR.MIDDLE
 ):
-tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
-tf = tb.text_frame
-tf.clear()
-tf.word_wrap = True
-tf.margin_left = Pt(pad_lr)
-tf.margin_right = Pt(pad_lr)
-tf.margin_top = Pt(pad_tb)
-tf.margin_bottom = Pt(pad_tb)
-tf.vertical_anchor = v_anchor
-p = tf.paragraphs[0]
-p.alignment = align
-p.line_spacing = leading
-run = p.add_run()
-run.text = text or ""
-run.font.size = Pt(size)
-run.font.bold = bold
-run.font.color.rgb = color
-return tb
+    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
+    tf = tb.text_frame
+    tf.clear()
+    tf.word_wrap = True
+    tf.margin_left = Pt(pad_lr)
+    tf.margin_right = Pt(pad_lr)
+    tf.margin_top = Pt(pad_tb)
+    tf.margin_bottom = Pt(pad_tb)
+    tf.vertical_anchor = v_anchor
+    p = tf.paragraphs[0]
+    p.alignment = align
+    p.line_spacing = leading
+    run = p.add_run()
+    run.text = text or ""
+    run.font.size = Pt(size)
+    run.font.bold = bold
+    run.font.color.rgb = color
+    return tb
 
 def add_text_autofit_compact(
-slide, x, y, w, h, text, start_size=9.4, min_size=6.6, color=RGBColor(20, 20, 20),
-bold=False, align=PP_ALIGN.LEFT
+    slide, x, y, w, h, text, start_size=9.4, min_size=6.6, color=RGBColor(20, 20, 20),
+    bold=False, align=PP_ALIGN.LEFT
 ):
-size = float(start_size)
-while size >= float(min_size):
-chars_per_line = int((w * 12.0) * (11.0 / size))
-est_lines = _estimate_lines(text or "", max(12, chars_per_line))
-needed_h = est_lines * ((size / 72.0) * 1.12) + 0.10
-if needed_h <= h:
-break
-size -= 0.35
-return add_textbox_compact(slide, x, y, w, h, text, size=size, bold=bold, color=color, align=align)
+    size = float(start_size)
+    while size >= float(min_size):
+        chars_per_line = int((w * 12.0) * (11.0 / size))
+        est_lines = _estimate_lines(text or "", max(12, chars_per_line))
+        needed_h = est_lines * ((size / 72.0) * 1.12) + 0.10
+        if needed_h <= h:
+            break
+        size -= 0.35
+    return add_textbox_compact(slide, x, y, w, h, text, size=size, bold=bold, color=color, align=align)
 
 def rect(slide, x, y, w, h, fill: RGBColor, line: Optional[RGBColor] = None, lw=1.0):
-shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
-shp.fill.solid()
-shp.fill.fore_color.rgb = fill
-if line is None:
-shp.line.fill.background()
-else:
-shp.line.color.rgb = line
-shp.line.width = Pt(lw)
-return shp
+    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
+    shp.fill.solid()
+    shp.fill.fore_color.rgb = fill
+    if line is None:
+        shp.line.fill.background()
+    else:
+        shp.line.color.rgb = line
+    shp.line.width = Pt(lw)
+    return shp
 
 def set_bg(slide, color: RGBColor):
-fill = slide.background.fill
-fill.solid()
-fill.fore_color.rgb = color
+    fill = slide.background.fill
+    fill.solid()
+    fill.fore_color.rgb = color
 
 def add_picture(slide, img_buf: Optional[BytesIO], x, y, w, h, placeholder_text=None, placeholder_color=RGBColor(110, 110, 110)):
-if not img_buf:
-if placeholder_text:
-add_textbox(slide, x, y, w, h, placeholder_text, size=12, color=placeholder_color, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
-return None
-return slide.shapes.add_picture(img_buf, Inches(x), Inches(y), width=Inches(w), height=Inches(h))
+    if not img_buf:
+        if placeholder_text:
+            add_textbox(slide, x, y, w, h, placeholder_text, size=12, color=placeholder_color, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
+        return None
+    img_buf.seek(0)
+    return slide.shapes.add_picture(img_buf, Inches(x), Inches(y), width=Inches(w), height=Inches(h))
 
 def add_logo(slide, logo_png: Optional[BytesIO], slide_w=13.333, x_override=None, y_override=None, w_override=None, h_override=None):
-if not logo_png:
-return
-logo_w = w_override if w_override else 1.60
-logo_h = h_override if h_override else 0.65
-x = x_override if x_override is not None else (slide_w - 0.55 - logo_w)
-y = y_override if y_override is not None else 0.18
-slide.shapes.add_picture(logo_png, Inches(x), Inches(y), width=Inches(logo_w), height=Inches(logo_h))
+    if not logo_png:
+        return
+    logo_w = w_override if w_override else 1.60
+    logo_h = h_override if h_override else 0.65
+    x = x_override if x_override is not None else (slide_w - 0.55 - logo_w)
+    y = y_override if y_override is not None else 0.18
+    logo_png.seek(0)
+    slide.shapes.add_picture(logo_png, Inches(x), Inches(y), width=Inches(logo_w), height=Inches(logo_h))
 
 def _set_shape_fill_transparency(shape, alpha: float):
-try:
-a = int(max(0.0, min(1.0, float(alpha))) * 100000)
-spPr = shape._element.spPr
-try:
-rgb = shape.fill.fore_color.rgb
-except Exception:
-rgb = None
-rgb_hex = "FFFFFF"
-if rgb is not None:
-rgb_hex = f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"
-
-    solidFill = spPr.find(qn("a:solidFill"))
-    if solidFill is None:
-        solidFill = OxmlElement("a:solidFill")
-        spPr.insert(0, solidFill)
-    srgbClr = solidFill.find(qn("a:srgbClr"))
-    if srgbClr is None:
-        srgbClr = OxmlElement("a:srgbClr")
-        solidFill.append(srgbClr)
-    srgbClr.set("val", rgb_hex)
-
-    alpha_el = srgbClr.find(qn("a:alpha"))
-    if alpha_el is None:
-        alpha_el = OxmlElement("a:alpha")
-        srgbClr.append(alpha_el)
-    alpha_el.set("val", str(100000 - a))
-except Exception:
-    pass
+    try:
+        a = int(max(0.0, min(1.0, float(alpha))) * 100000)
+        spPr = shape._element.spPr
+        try:
+            rgb = shape.fill.fore_color.rgb
+        except Exception:
+            rgb = None
+        rgb_hex = "FFFFFF"
+        if rgb is not None:
+            rgb_hex = f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"
+
+        solidFill = spPr.find(qn("a:solidFill"))
+        if solidFill is None:
+            solidFill = OxmlElement("a:solidFill")
+            spPr.insert(0, solidFill)
+        srgbClr = solidFill.find(qn("a:srgbClr"))
+        if srgbClr is None:
+            srgbClr = OxmlElement("a:srgbClr")
+            solidFill.append(srgbClr)
+        srgbClr.set("val", rgb_hex)
+
+        alpha_el = srgbClr.find(qn("a:alpha"))
+        if alpha_el is None:
+            alpha_el = OxmlElement("a:alpha")
+            srgbClr.append(alpha_el)
+        alpha_el.set("val", str(100000 - a))
+    except Exception:
+        pass
+
 def add_3d_value(
-slide, x, y, w, h, text, size=28,
-main=RGBColor(20, 20, 20), shadow=RGBColor(210, 210, 210),
-dx=0.02, dy=0.02, bold=False, align=PP_ALIGN.LEFT
+    slide, x, y, w, h, text, size=28,
+    main=RGBColor(20, 20, 20), shadow=RGBColor(210, 210, 210),
+    dx=0.02, dy=0.02, bold=False, align=PP_ALIGN.LEFT
 ):
-add_textbox(slide, x + dx, y + dy, w, h, text, size=size, bold=bold, color=shadow, align=align, v_anchor=MSO_ANCHOR.TOP)
-add_textbox(slide, x, y, w, h, text, size=size, bold=bold, color=main, align=align, v_anchor=MSO_ANCHOR.TOP)
-============================================================
-PPTX TABLE BORDER
-============================================================
+    add_textbox(slide, x + dx, y + dy, w, h, text, size=size, bold=bold, color=shadow, align=align, v_anchor=MSO_ANCHOR.TOP)
+    add_textbox(slide, x, y, w, h, text, size=size, bold=bold, color=main, align=align, v_anchor=MSO_ANCHOR.TOP)
+
+# ============================================================
+# PPTX TABLE BORDER
+# ============================================================
 def _set_cell_border(cell, color="C8C8C8", width="12700"):
-tc = cell._tc
-tcPr = tc.get_or_add_tcPr()
-for edge in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
-ln = tcPr.find(qn(edge))
-if ln is None:
-ln = OxmlElement(edge)
-tcPr.append(ln)
-ln.set("w", width)
-ln.set("cap", "flat")
-ln.set("cmpd", "sng")
-ln.set("algn", "ctr")
-solidFill = ln.find(qn("a:solidFill"))
-if solidFill is None:
-solidFill = OxmlElement("a:solidFill")
-ln.append(solidFill)
-srgbClr = solidFill.find(qn("a:srgbClr"))
-if srgbClr is None:
-srgbClr = OxmlElement("a:srgbClr")
-solidFill.append(srgbClr)
-srgbClr.set("val", color)
-prstDash = ln.find(qn("a:prstDash"))
-if prstDash is None:
-prstDash = OxmlElement("a:prstDash")
-ln.append(prstDash)
-prstDash.set("val", "solid")
+    tc = cell._tc
+    tcPr = tc.get_or_add_tcPr()
+    for edge in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
+        ln = tcPr.find(qn(edge))
+        if ln is None:
+            ln = OxmlElement(edge)
+            tcPr.append(ln)
+        ln.set("w", width)
+        ln.set("cap", "flat")
+        ln.set("cmpd", "sng")
+        ln.set("algn", "ctr")
+        solidFill = ln.find(qn("a:solidFill"))
+        if solidFill is None:
+            solidFill = OxmlElement("a:solidFill")
+            ln.append(solidFill)
+        srgbClr = solidFill.find(qn("a:srgbClr"))
+        if srgbClr is None:
+            srgbClr = OxmlElement("a:srgbClr")
+            solidFill.append(srgbClr)
+        srgbClr.set("val", color)
+        prstDash = ln.find(qn("a:prstDash"))
+        if prstDash is None:
+            prstDash = OxmlElement("a:prstDash")
+            ln.append(prstDash)
+        prstDash.set("val", "solid")
+
 def add_table(
-slide, x, y, w, h, rows: List[List[str]],
-header_fill=TABLE_GREY, header_text=RGBColor(255, 255, 255),
-zebra_a=RGBColor(255, 255, 255), zebra_b=RGBColor(248, 248, 248),
-text_color=RGBColor(20, 20, 20), border_hex="D0D0D0"
+    slide, x, y, w, h, rows: List[List[str]],
+    header_fill=TABLE_GREY, header_text=RGBColor(255, 255, 255),
+    zebra_a=RGBColor(255, 255, 255), zebra_b=RGBColor(248, 248, 248),
+    text_color=RGBColor(20, 20, 20), border_hex="D0D0D0"
 ):
-n_rows = len(rows)
-n_cols = max(len(r) for r in rows)
-tbl = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(h)).table
-
-# Spaltenbreiten (bankfähig, ohne Umbrüche)
-props = [0.20, 0.09, 0.09, 0.10, 0.09, 0.07, 0.11, 0.10, 0.08, 0.07]
-for i in range(n_cols):
-    p = props[i] if i < len(props) else 1.0 / n_cols
-    tbl.columns[i].width = Inches(w * p)
-
-tbl.rows[0].height = Pt(18)
-for r in range(1, n_rows):
-    tbl.rows[r].height = Pt(16)
-
-for r in range(n_rows):
-    for c in range(n_cols):
-        cell = tbl.cell(r, c)
-        tf = cell.text_frame
-        tf.clear()
-        tf.word_wrap = False
-        tf.margin_left = Pt(4)
-        tf.margin_right = Pt(4)
-        tf.margin_top = Pt(2)
-        tf.margin_bottom = Pt(2)
-        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
-
-        p = tf.paragraphs[0]
-        p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.RIGHT
-        run = p.add_run()
-        run.text = str(rows[r][c]) if c < len(rows[r]) else ""
-        run.font.size = Pt(8.0 if r == 0 else 8.2)
-        is_total = (rows[r][0] == "Summe") if r < len(rows) else False
-        run.font.bold = True if (r == 0 or is_total) else False
-        run.font.color.rgb = header_text if r == 0 else text_color
-
-        cell.fill.solid()
-        cell.fill.fore_color.rgb = header_fill if r == 0 else (zebra_a if (r % 2 == 0) else zebra_b)
-        _set_cell_border(cell, color=border_hex, width="12700")
-return tbl
-============================================================
-PPTX — DISTANCE LIST
-============================================================
+    n_rows = len(rows)
+    n_cols = max(len(r) for r in rows)
+    tbl = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(h)).table
+
+    # Spaltenbreiten (bankfaehig, ohne Umbrueche)
+    props = [0.20, 0.09, 0.09, 0.10, 0.09, 0.07, 0.11, 0.10, 0.08, 0.07]
+    for i in range(n_cols):
+        p = props[i] if i < len(props) else 1.0 / n_cols
+        tbl.columns[i].width = Inches(w * p)
+
+    tbl.rows[0].height = Pt(18)
+    for r in range(1, n_rows):
+        tbl.rows[r].height = Pt(16)
+
+    for r in range(n_rows):
+        for c in range(n_cols):
+            cell = tbl.cell(r, c)
+            tf = cell.text_frame
+            tf.clear()
+            tf.word_wrap = False
+            tf.margin_left = Pt(4)
+            tf.margin_right = Pt(4)
+            tf.margin_top = Pt(2)
+            tf.margin_bottom = Pt(2)
+            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
+
+            p = tf.paragraphs[0]
+            p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.RIGHT
+            run = p.add_run()
+            run.text = str(rows[r][c]) if c < len(rows[r]) else ""
+            run.font.size = Pt(8.0 if r == 0 else 8.2)
+            is_total = (rows[r][0] == "Summe") if r < len(rows) else False
+            run.font.bold = True if (r == 0 or is_total) else False
+            run.font.color.rgb = header_text if r == 0 else text_color
+
+            cell.fill.solid()
+            cell.fill.fore_color.rgb = header_fill if r == 0 else (zebra_a if (r % 2 == 0) else zebra_b)
+            _set_cell_border(cell, color=border_hex, width="12700")
+    return tbl
+
+# ============================================================
+# PPTX - DISTANCE LIST
+# ============================================================
 def draw_poi_list_vertical(slide, x, y, w, h, pois: List[Dict], palette):
-LINEC = palette["LINE"]
-TILE = palette["TILE"]
-SOFT = palette["SOFT"]
-GREY = palette["GREY"]
-TEXT = palette["TEXT_DARK"]
-ACC = palette["ACC"]
-rect(slide, x, y, w, h, fill=SOFT, line=LINEC, lw=1)
-pad = 0.10
-inner_x, inner_y = x + pad, y + pad
-inner_w, inner_h = w - 2 * pad, h - 2 * pad
-
-items = (pois or [])[:6]
-if not items:
-    rect(slide, inner_x, inner_y, inner_w, inner_h, fill=TILE, line=LINEC, lw=1)
-    add_textbox_compact(slide, inner_x, inner_y, inner_w, inner_h,
-                        "Keine Standorte gefunden",
-                        size=10.0, color=GREY, align=PP_ALIGN.CENTER)
-    return
-
-gapy = 0.06
-n = len(items)
-row_h = (inner_h - gapy * (n - 1)) / n
-if row_h < 0.58 and n > 1:
-    gapy = 0.04
-    row_h = (inner_h - gapy * (n - 1)) / n
+    LINEC = palette["LINE"]
+    TILE = palette["TILE"]
+    SOFT = palette["SOFT"]
+    GREY = palette["GREY"]
+    TEXT = palette["TEXT_DARK"]
+    ACC = palette["ACC"]
+
+    rect(slide, x, y, w, h, fill=SOFT, line=LINEC, lw=1)
+    pad = 0.10
+    inner_x, inner_y = x + pad, y + pad
+    inner_w, inner_h = w - 2 * pad, h - 2 * pad
+
+    items = (pois or [])[:6]
+    if not items:
+        rect(slide, inner_x, inner_y, inner_w, inner_h, fill=TILE, line=LINEC, lw=1)
+        add_textbox_compact(slide, inner_x, inner_y, inner_w, inner_h,
+                            "Keine Standorte gefunden",
+                            size=10.0, color=GREY, align=PP_ALIGN.CENTER)
+        return
 
-dist_col_w = min(1.10, inner_w * 0.36)
-bar_w = 0.12
-name_col_w = inner_w - dist_col_w - bar_w - 0.03
-
-for idx, p in enumerate(items):
-    i = idx + 1
-    cy = inner_y + idx * (row_h + gapy)
-    rect(slide, inner_x, cy, inner_w, row_h, fill=TILE, line=LINEC, lw=1)
-    rect(slide, inner_x, cy, bar_w, row_h, fill=ACC, line=ACC, lw=0)
-    add_textbox_compact(slide, inner_x, cy, bar_w, row_h, str(i), size=8.6, bold=True, color=RGBColor(255, 255, 255),
-                        align=PP_ALIGN.CENTER, leading=1.0, pad_lr=0, pad_tb=0, v_anchor=MSO_ANCHOR.MIDDLE)
-
-    name = ellipsize((p.get("name") or "").strip() or "—", 44)
-    label = ellipsize((p.get("label") or "").strip(), 32)
-    d = dist_fmt(p.get("distance_m"))
-
-    top_h = row_h * 0.60
-    bot_h = row_h - top_h
-
-    add_text_autofit_compact(slide, inner_x + bar_w + 0.03, cy + 0.01, name_col_w - 0.11, top_h - 0.02,
-                             f"{i}. {name}", start_size=9.0, min_size=6.8, color=TEXT, bold=True, align=PP_ALIGN.LEFT)
-    add_text_autofit_compact(slide, inner_x + bar_w + 0.03 + name_col_w, cy + 0.01, dist_col_w - 0.12, top_h - 0.02,
-                             d, start_size=8.8, min_size=6.8, color=TEXT, bold=False, align=PP_ALIGN.RIGHT)
-    add_text_autofit_compact(slide, inner_x + bar_w + 0.03, cy + top_h, inner_w - (bar_w + 0.08), bot_h,
-                             label, start_size=7.9, min_size=6.5, color=GREY, bold=False, align=PP_ALIGN.LEFT)
-============================================================
-UI: small logo
-============================================================
+    gapy = 0.06
+    n = len(items)
+    row_h = (inner_h - gapy * (n - 1)) / n
+    if row_h < 0.58 and n > 1:
+        gapy = 0.04
+        row_h = (inner_h - gapy * (n - 1)) / n
+
+    dist_col_w = min(1.10, inner_w * 0.36)
+    name_col_w = inner_w - dist_col_w
+    bar_w = 0.075
+
+    for i, p in enumerate(items, start=1):
+        cy = inner_y + (i - 1) * (row_h + gapy)
+        rect(slide, inner_x, cy, inner_w, row_h, fill=TILE, line=LINEC, lw=1)
+        rect(slide, inner_x, cy, bar_w, row_h, fill=ACC, line=ACC, lw=0)
+        add_textbox_compact(slide, inner_x, cy, bar_w, row_h, str(i), size=8.2, bold=True, color=RGBColor(255, 255, 255), align=PP_ALIGN.CENTER)
+
+        name = ellipsize((p.get("name") or "").strip() or "-", 42)
+        name = f"{i}. {name}"
+        label = ellipsize((p.get("label") or "").strip(), 32)
+        d = dist_fmt(p.get("distance_m"))
+
+        top_h = row_h * 0.60
+        bot_h = row_h - top_h
+
+        add_text_autofit_compact(slide, inner_x + bar_w + 0.03, cy + 0.01, name_col_w - 0.11, top_h - 0.02,
+                                 name, start_size=9.0, min_size=6.8, color=TEXT, bold=True, align=PP_ALIGN.LEFT)
+        add_text_autofit_compact(slide, inner_x + bar_w + 0.03 + name_col_w, cy + 0.01, dist_col_w - 0.12, top_h - 0.02,
+                                 d, start_size=8.8, min_size=6.8, color=TEXT, bold=False, align=PP_ALIGN.RIGHT)
+        add_text_autofit_compact(slide, inner_x + bar_w + 0.03, cy + top_h, inner_w - bar_w - 0.06, bot_h,
+                                 label, start_size=7.9, min_size=6.5, color=GREY, bold=False, align=PP_ALIGN.LEFT)
+
+# ============================================================
+# UI: small logo
+# ============================================================
 def get_logo_path_ui() -> Optional[str]:
-for ext in ("png", "jpg", "jpeg"):
-p = os.path.join(ASSETS_DIR, f"logo.{ext}")
-if os.path.exists(p):
-return p
-return None
-============================================================
-Step navigation
-============================================================
+    for ext in ("png", "jpg", "jpeg"):
+        p = os.path.join(ASSETS_DIR, f"logo.{ext}")
+        if os.path.exists(p):
+            return p
+    return None
+
+# ============================================================
+# Step navigation
+# ============================================================
 if "step" not in st.session_state:
-st.session_state.step = 1
+    st.session_state.step = 1
+
 def set_step(n: int):
-st.session_state.step = int(n)
+    st.session_state.step = int(n)
 
 def step_label(step_id: int) -> str:
-labels = {
-1: "Adresse",
-2: "Tabelle",
-3: "Bilder",
-4: "Export",
-}
-return labels.get(step_id, f"Schritt {step_id}")
+    labels = {
+        1: "Adresse",
+        2: "Tabelle",
+        3: "Bilder",
+        4: "Export",
+    }
+    return labels.get(step_id, f"Schritt {step_id}")
 
 def render_stepper(active: int):
-chips = []
-for i in range(1, 5):
-cls = "step-chip active" if i == active else "step-chip"
-chips.append(f"<span class='{cls}'>Schritt {i} · {step_label(i)}</span>")
-st.markdown("<div class='cos-stepper'>" + "".join(chips) + "</div>", unsafe_allow_html=True)
-
-============================================================
-Fixed company data
-============================================================
+    chips = []
+    for i in range(1, 5):
+        cls = "step-chip active" if i == active else "step-chip"
+        chips.append(f"<span class='{cls}'>Schritt {i} - {step_label(i)}</span>")
+    st.markdown("<div class='cos-stepper'>" + "".join(chips) + "</div>", unsafe_allow_html=True)
+
+# ============================================================
+# Fixed company data
+# ============================================================
 company_name = "Cosimo Investment Group GmbH"
 company_street = "Stapeltor 8"
 company_zip_city = "47051 Duisburg"
 company_phone = "T +49 203 92960-0"
 company_web = "www.cosimo-group.de"
 company_email = "info@cosimo-group.de"
-company_register = "Amtsgericht Duisburg · HRB 7035"
-============================================================
-Header shell
-============================================================
+company_register = "Amtsgericht Duisburg - HRB 7035"
+
+# ============================================================
+# Header shell
+# ============================================================
 logo_path_ui = get_logo_path_ui()
+
 st.markdown('<div class="cos-shell">', unsafe_allow_html=True)
 hL, hR = st.columns([1.55, 0.45], gap="large")
 with hL:
-st.markdown('<div class="cos-header">', unsafe_allow_html=True)
-st.markdown(
-"""
-<div>
-<div class="cos-title">Cosimo Exposé Studio</div>
-<div class="cos-sub">Enterprise-Exposé · Strukturierter Wizard · Export als PPTX</div>
-</div>
-""",
-unsafe_allow_html=True,
-)
-st.markdown("</div>", unsafe_allow_html=True)
-render_stepper(st.session_state.step)
+    st.markdown('<div class="cos-header">', unsafe_allow_html=True)
+    st.markdown(
+        """
+        <div>
+          <div class="cos-title">Cosimo Expos Studio</div>
+          <div class="cos-sub">Enterprise-Expos - Strukturierter Wizard - Export als PPTX</div>
+        </div>
+        """,
+        unsafe_allow_html=True,
+    )
+    st.markdown("</div>", unsafe_allow_html=True)
+    render_stepper(st.session_state.step)
 
 with hR:
-if logo_path_ui:
-st.image(logo_path_ui, width=120)
+    if logo_path_ui:
+        st.image(logo_path_ui, width=120)
 
 nav = st.columns(4, gap="small")
 with nav[0]:
-if st.button("1 · Adresse", use_container_width=True):
-set_step(1)
+    if st.button("1 - Adresse", use_container_width=True):
+        set_step(1)
 with nav[1]:
-if st.button("2 · Tabelle", use_container_width=True):
-set_step(2)
+    if st.button("2 - Tabelle", use_container_width=True):
+        set_step(2)
 with nav[2]:
-if st.button("3 · Bilder", use_container_width=True):
-set_step(3)
+    if st.button("3 - Bilder", use_container_width=True):
+        set_step(3)
 with nav[3]:
-if st.button("4 · Export", use_container_width=True):
-set_step(4)
+    if st.button("4 - Export", use_container_width=True):
+        set_step(4)
 
 st.markdown("<div class='cos-divider'></div>", unsafe_allow_html=True)
 
-============================================================
-Session init helper
-============================================================
+# ============================================================
+# Session init helper
+# ============================================================
 def ss_init(key, value):
-if key not in st.session_state:
-st.session_state[key] = value
+    if key not in st.session_state:
+        st.session_state[key] = value
+
 def card_start(title: str, desc: str = ""):
-st.markdown("<div class='cos-card'>", unsafe_allow_html=True)
-st.markdown(f"<div class='cos-card-title'>{title}</div>", unsafe_allow_html=True)
-if desc:
-st.markdown(f"<div class='cos-card-desc'>{desc}</div>", unsafe_allow_html=True)
+    st.markdown("<div class='cos-card'>", unsafe_allow_html=True)
+    st.markdown(f"<div class='cos-card-title'>{title}</div>", unsafe_allow_html=True)
+    if desc:
+        st.markdown(f"<div class='cos-card-desc'>{desc}</div>", unsafe_allow_html=True)
 
 def card_end():
-st.markdown("</div>", unsafe_allow_html=True)
+    st.markdown("</div>", unsafe_allow_html=True)
 
-============================================================
-Step 1 — Adresse & Basis + Karten-Zoom + Marker-Schalter
-(Hausnummerfeld entfernt -> Straße inkl. Hausnummer)
-============================================================
+# ============================================================
+# Step 1 - Adresse & Basis + Karten-Zoom + Marker-Schalter
+# (Hausnummerfeld entfernt -> Strasse inkl. Hausnummer)
+# ============================================================
 ss_init("expose_type", "Bank")
-ss_init("street_full", "Babelsberger Straße 30/32")
+ss_init("street_full", "Babelsberger Strasse 30/32")
 ss_init("city", "Potsdam")
 ss_init("district", "Stadtmitte")
-ss_init("projektart", "Neubau – Mixed Use")
+ss_init("projektart", "Neubau - Mixed Use")
+
 ss_init("macro_zoom", 9)
 ss_init("micro_zoom", 17)
 ss_init("macro_show_markers", True)
 ss_init("micro_show_markers", True)
 
 if st.session_state.step == 1:
-card_start("1) Adresse & Basis", "Zentrale Projektdaten für die Titelseiten und Karten.")
-topA, topB = st.columns([1, 1], gap="large")
-with topA:
-st.session_state.expose_type = st.selectbox("Exposé-Typ", ["Intern", "Bank"], index=0 if st.session_state.expose_type == "Intern" else 1)
-with topB:
-st.markdown("<div class='small-muted'> </div>", unsafe_allow_html=True)
-
-a1, a3, a4 = st.columns([1.55, 1.0, 1.0], gap="large")
-with a1:
-    st.session_state.street_full = st.text_input("Straße inkl. Hausnummer", value=st.session_state.street_full)
-with a3:
-    st.session_state.city = st.text_input("Stadt", value=st.session_state.city)
-with a4:
-    st.session_state.district = st.text_input("Stadtteil/Bezirk", value=st.session_state.district)
-
-st.session_state.projektart = st.text_input("Projektart (Titel)", value=st.session_state.projektart)
-card_end()
-
-card_start("Karten-Einstellung", "Zoom + optionale Distanzpunkte. Die Zielscheibe (Standort) wird immer angezeigt.")
-z1, z2 = st.columns([1, 1], gap="large")
-with z1:
-    st.session_state.macro_zoom = st.slider("Makrolage: Zoom (weiter weg = kleinere Zahl)", min_value=4, max_value=16, value=int(st.session_state.macro_zoom))
-with z2:
-    st.session_state.micro_zoom = st.slider("Mikrolage: Zoom (näher dran = größere Zahl)", min_value=14, max_value=20, value=int(st.session_state.micro_zoom))
-
-c1, c2 = st.columns([1, 1], gap="large")
-with c1:
-    st.session_state.macro_show_markers = st.checkbox("Makrolage: Distanzen anzeigen (1–6)", value=bool(st.session_state.macro_show_markers))
-with c2:
-    st.session_state.micro_show_markers = st.checkbox("Mikrolage: Distanzen anzeigen (1–6)", value=bool(st.session_state.micro_show_markers))
-card_end()
-
-card_start("Karten-Vorschau", "Vorschau entspricht der PowerPoint (Hybrid-Karte).")
-
-try:
-    lat, lng, _ = geocode(full_address_for_maps(st.session_state.street_full, st.session_state.city))
-    macro_pois = pick_pois_for_macro(lat, lng)
-    micro_pois = pick_pois_for_micro(lat, lng)
+    card_start("1) Adresse & Basis", "Zentrale Projektdaten fuer die Titelseiten und Karten.")
+    topA, topB = st.columns([1, 1], gap="large")
+    with topA:
+        st.session_state.expose_type = st.selectbox("Expos-Typ", ["Intern", "Bank"], index=0 if st.session_state.expose_type == "Intern" else 1)
+    with topB:
+        st.markdown("<div class='small-muted'>&nbsp;</div>", unsafe_allow_html=True)
+
+    a1, a3, a4 = st.columns([1.55, 1.0, 1.0], gap="large")
+    with a1:
+        st.session_state.street_full = st.text_input("Strasse inkl. Hausnummer", value=st.session_state.street_full)
+    with a3:
+        st.session_state.city = st.text_input("Stadt", value=st.session_state.city)
+    with a4:
+        st.session_state.district = st.text_input("Stadtteil/Bezirk", value=st.session_state.district)
+
+    st.session_state.projektart = st.text_input("Projektart (Titel)", value=st.session_state.projektart)
+    card_end()
+
+    card_start("Karten-Einstellung", "Zoom + optionale Distanzpunkte. Die Zielscheibe (Standort) wird immer angezeigt.")
+    z1, z2 = st.columns([1, 1], gap="large")
+    with z1:
+        st.session_state.macro_zoom = st.slider("Makrolage: Zoom (weiter weg = kleinere Zahl)", min_value=4, max_value=16, value=int(st.session_state.macro_zoom))
+    with z2:
+        st.session_state.micro_zoom = st.slider("Mikrolage: Zoom (naeher dran = groessere Zahl)", min_value=14, max_value=20, value=int(st.session_state.micro_zoom))
+
+    c1, c2 = st.columns([1, 1], gap="large")
+    with c1:
+        st.session_state.macro_show_markers = st.checkbox("Makrolage: Distanzen anzeigen (1-6)", value=bool(st.session_state.macro_show_markers))
+    with c2:
+        st.session_state.micro_show_markers = st.checkbox("Mikrolage: Distanzen anzeigen (1-6)", value=bool(st.session_state.micro_show_markers))
+    card_end()
+
+    card_start("Karten-Vorschau", "Vorschau entspricht der PowerPoint (Hybrid-Karte).")
 
-    pL, pR = st.columns([1, 1], gap="large")
-    with pL:
-        st.markdown("<div class='small-muted'><b>Makrolage</b></div>", unsafe_allow_html=True)
-        m = try_build_map_with_fallback(lat, lng, zoom=int(st.session_state.macro_zoom), pois=macro_pois, show_distances=bool(st.session_state.macro_show_markers))
-        st.image(m, use_container_width=True)
-    with pR:
-        st.markdown("<div class='small-muted'><b>Mikrolage</b></div>", unsafe_allow_html=True)
-        mi = try_build_map_with_fallback(lat, lng, zoom=int(st.session_state.micro_zoom), pois=micro_pois, show_distances=bool(st.session_state.micro_show_markers))
-        st.image(mi, use_container_width=True)
-except Exception as e:
-    st.error(f"Karten-Vorschau nicht möglich: {e}")
-card_end()
-
-nav1, nav2 = st.columns([1, 1], gap="large")
-with nav2:
-    if st.button("Weiter zu Schritt 2 →", use_container_width=True):
-        set_step(2)
-============================================================
-Step 2 — Tabelle / Eckdaten (Kürzel) + BGF o.i./u.i. + GRZ/GFZ + Preview + freie Fußnote
-(Nur pro Einheit & pro m² – kein Kaufpreis)
-============================================================
-ss_init("site_area_m2", 0.0) # Grundstücksfläche
-ss_init("site_coverage_m2", 0.0) # Grundfläche (überbaute Fläche)
-ss_init("gross_floor_area_m2", 0.0) # Geschossfläche (für GFZ)
-ss_init("free_footnote", "") # frei editierbar
-Nutzungen: erst auswählen, dann Eingaben anzeigen
+    try:
+        lat, lng, _ = geocode(full_address_for_maps(st.session_state.street_full, st.session_state.city))
+        macro_pois = pick_pois_for_macro(lat, lng)
+        micro_pois = pick_pois_for_micro(lat, lng)
+
+        pL, pR = st.columns([1, 1], gap="large")
+        with pL:
+            st.markdown("<div class='small-muted'><b>Makrolage</b></div>", unsafe_allow_html=True)
+            m = try_build_map_with_fallback(lat, lng, zoom=int(st.session_state.macro_zoom), pois=macro_pois, show_distances=bool(st.session_state.macro_show_markers))
+            st.image(m, use_container_width=True)
+        with pR:
+            st.markdown("<div class='small-muted'><b>Mikrolage</b></div>", unsafe_allow_html=True)
+            mi = try_build_map_with_fallback(lat, lng, zoom=int(st.session_state.micro_zoom), pois=micro_pois, show_distances=bool(st.session_state.micro_show_markers))
+            st.image(mi, use_container_width=True)
+    except Exception as e:
+        st.error(f"Karten-Vorschau nicht moeglich: {e}")
+    card_end()
+
+    nav1, nav2 = st.columns([1, 1], gap="large")
+    with nav2:
+        if st.button("Weiter zu Schritt 2 ", use_container_width=True):
+            set_step(2)
+
+# ============================================================
+# Step 2 - Tabelle / Eckdaten (Kuerzel) + BGF o.i./u.i. + GRZ/GFZ + Preview + freie Fussnote
+# (Nur pro Einheit & pro m - kein Kaufpreis)
+# ============================================================
+ss_init("site_area_m2", 0.0)          # Grundstuecksflaeche
+ss_init("site_coverage_m2", 0.0)      # Grundflaeche (ueberbaute Flaeche)
+ss_init("gross_floor_area_m2", 0.0)   # Geschossflaeche (fuer GFZ)
+ss_init("free_footnote", "")          # frei editierbar
+
+# Nutzungen: erst auswaehlen, dann Eingaben anzeigen
 UNIT_PRESETS = [
-{"id": "WE", "code": "WE", "label": "Wohnen"},
-{"id": "GE", "code": "GE", "label": "Gewerbe"},
-{"id": "Zi", "code": "Zi", "label": "Zimmer"},
-{"id": "EH", "code": "EH", "label": "Einheiten"},
-{"id": "APP", "code": "APP", "label": "Apartments"},
-{"id": "ST_oi", "code": "ST", "label": "Stellplätze o.i."},
-{"id": "ST_ui", "code": "ST", "label": "Stellplätze u.i."},
-{"id": "GA", "code": "GA", "label": "Garagen"},
+    {"id": "WE", "code": "WE", "label": "Wohnen"},
+    {"id": "GE", "code": "GE", "label": "Gewerbe"},
+    {"id": "Zi", "code": "Zi", "label": "Zimmer"},
+    {"id": "EH", "code": "EH", "label": "Einheiten"},
+    {"id": "APP", "code": "APP", "label": "Apartments"},
+    {"id": "ST_oi", "code": "ST", "label": "Stellplaetze o.i."},
+    {"id": "ST_ui", "code": "ST", "label": "Stellplaetze u.i."},
+    {"id": "GA", "code": "GA", "label": "Garagen"},
 ]
+
 ss_init("active_units", ["WE", "GE", "ST_oi"])
 
 DEFAULT_UNIT_VALUES = {
-"WE": {
-"bgf_oi": 3100.0,
-"bgf_ui": 120.0,
-"nf": 2600.0,
-"qty": 48,
-"bill": "pro_m2",
-"rate": 15.5,
-"marker": "",
-},
-"GE": {
-"bgf_oi": 1350.0,
-"bgf_ui": 90.0,
-"nf": 1100.0,
-"qty": 5,
-"bill": "pro_m2",
-"rate": 18.0,
-"marker": "",
-},
-"ST_oi": {
-"bgf_oi": 140.0,
-"bgf_ui": 0.0,
-"nf": 0.0,
-"qty": 40,
-"bill": "pro_einheit",
-"rate": 65.0,
-"marker": "",
-},
+    "WE": {
+        "bgf_oi": 3100.0,
+        "bgf_ui": 120.0,
+        "nf": 2600.0,
+        "qty": 48,
+        "bill": "pro_m2",
+        "rate": 15.5,
+        "marker": "",
+    },
+    "GE": {
+        "bgf_oi": 1350.0,
+        "bgf_ui": 90.0,
+        "nf": 1100.0,
+        "qty": 5,
+        "bill": "pro_m2",
+        "rate": 18.0,
+        "marker": "",
+    },
+    "ST_oi": {
+        "bgf_oi": 140.0,
+        "bgf_ui": 0.0,
+        "nf": 0.0,
+        "qty": 40,
+        "bill": "pro_einheit",
+        "rate": 65.0,
+        "marker": "",
+    },
 }
 ss_init(
-"unit_data",
-{
-u["id"]: {
-"code": u["code"],
-"label": u["label"],
-"bgf_oi": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("bgf_oi", 0.0),
-"bgf_ui": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("bgf_ui", 0.0),
-"nf": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("nf", 0.0),
-"qty": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("qty", 0),
-"bill": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("bill", "pro_einheit" if u["id"] != "GE" else "pro_m2"),
-"rate": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("rate", 0.0),
-"marker": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("marker", ""),
-}
-for u in UNIT_PRESETS
-},
+    "unit_data",
+    {
+        u["id"]: {
+            "code": u["code"],
+            "label": u["label"],
+            "bgf_oi": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("bgf_oi", 0.0),
+            "bgf_ui": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("bgf_ui", 0.0),
+            "nf": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("nf", 0.0),
+            "qty": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("qty", 0),
+            "bill": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("bill", "pro_einheit" if u["id"] != "GE" else "pro_m2"),
+            "rate": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("rate", 0.0),
+            "marker": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("marker", ""),
+        }
+        for u in UNIT_PRESETS
+    },
 )
 
 BILLING = {
-"pro_einheit": "NM pro Einheit/Monat (€)",
-"pro_m2": "NM pro m²/Monat (€)",
+    "pro_einheit": "NM pro Einheit/Monat (EUR)",
+    "pro_m2": "NM pro m/Monat (EUR)",
 }
 
+
 def compute_row(row: dict) -> dict:
-code = (row.get("code") or "").strip()
-label = (row.get("label") or "").strip()
-bgf_oi = float(row.get("bgf_oi") or 0.0)
-bgf_ui = float(row.get("bgf_ui") or 0.0)
-nf = float(row.get("nf") or 0.0)
-qty = int(row.get("qty") or 0)
-bill = row.get("bill") or "pro_einheit"
-rate = float(row.get("rate") or 0.0)
-marker = (row.get("marker") or "").strip()
-
-bgf_total = bgf_oi + bgf_ui
-
-# Monatsnetto
-if bill == "pro_m2":
-    nm_month = nf * rate if nf and rate else 0.0
-    nm_unit = (nm_month / qty) if qty else 0.0
-    nm_m2 = rate
-else:  # pro_einheit
-    nm_month = qty * rate if qty and rate else 0.0
-    nm_unit = rate
-    nm_m2 = (nm_month / nf) if nf else 0.0
-
-nme_pa = nm_month * 12.0
-
-return {
-    "code": code, "label": label, "marker": marker,
-    "bgf_oi": bgf_oi, "bgf_ui": bgf_ui, "bgf_total": bgf_total,
-    "nf": nf, "qty": qty, "bill": bill, "rate": rate,
-    "nm_month": nm_month, "nm_unit": nm_unit, "nm_m2": nm_m2, "nme_pa": nme_pa
-}
+    code = (row.get("code") or "").strip()
+    label = (row.get("label") or "").strip()
+    bgf_oi = float(row.get("bgf_oi") or 0.0)
+    bgf_ui = float(row.get("bgf_ui") or 0.0)
+    nf = float(row.get("nf") or 0.0)
+    qty = int(row.get("qty") or 0)
+    bill = row.get("bill") or "pro_einheit"
+    rate = float(row.get("rate") or 0.0)
+    marker = (row.get("marker") or "").strip()
+
+    bgf_total = bgf_oi + bgf_ui
+
+    # Monatsnetto
+    if bill == "pro_m2":
+        nm_month = nf * rate if nf and rate else 0.0
+        nm_unit = (nm_month / qty) if qty else 0.0
+        nm_m2 = rate
+    else:  # pro_einheit
+        nm_month = qty * rate if qty and rate else 0.0
+        nm_unit = rate
+        nm_m2 = (nm_month / nf) if nf else 0.0
+
+    nme_pa = nm_month * 12.0
+
+    return {
+        "code": code, "label": label, "marker": marker,
+        "bgf_oi": bgf_oi, "bgf_ui": bgf_ui, "bgf_total": bgf_total,
+        "nf": nf, "qty": qty, "bill": bill, "rate": rate,
+        "nm_month": nm_month, "nm_unit": nm_unit, "nm_m2": nm_m2, "nme_pa": nme_pa
+    }
+
 def build_table_rows_kurzeln() -> Tuple[List[List[str]], Dict[str, float]]:
-header = [
-"Kürzel / Nutzung",
-"BGF o.i. (m²)",
-"BGF u.i. (m²)",
-"BGF ges. (m²)",
-"NF (m²)",
-"Anzahl",
-"NM / Monat",
-"NM / Einheit",
-"NM / m²",
-"NME p.a."
-]
-active_rows = []
-for unit_id in st.session_state.active_units:
-    row = st.session_state.unit_data.get(unit_id)
-    if row:
-        active_rows.append(row)
-computed = [compute_row(r) for r in active_rows]
-
-sum_bgf_oi = sum(x["bgf_oi"] for x in computed)
-sum_bgf_ui = sum(x["bgf_ui"] for x in computed)
-sum_bgf = sum(x["bgf_total"] for x in computed)
-sum_nf = sum(x["nf"] for x in computed)
-sum_nm_month = sum(x["nm_month"] for x in computed)
-sum_nme = sum(x["nme_pa"] for x in computed)
-
-rows = [header]
-for x in computed:
-    name = f"{x['code']} – {x['label']}{x['marker']}"
+    header = [
+        "Kuerzel / Nutzung",
+        "BGF o.i. (m)",
+        "BGF u.i. (m)",
+        "BGF ges. (m)",
+        "NF (m)",
+        "Anzahl",
+        "NM / Monat",
+        "NM / Einheit",
+        "NM / m",
+        "NME p.a."
+    ]
+
+    active_rows = []
+    for unit_id in st.session_state.active_units:
+        row = st.session_state.unit_data.get(unit_id)
+        if row:
+            active_rows.append(row)
+    computed = [compute_row(r) for r in active_rows]
+
+    sum_bgf_oi = sum(x["bgf_oi"] for x in computed)
+    sum_bgf_ui = sum(x["bgf_ui"] for x in computed)
+    sum_bgf = sum(x["bgf_total"] for x in computed)
+    sum_nf = sum(x["nf"] for x in computed)
+    sum_nm_month = sum(x["nm_month"] for x in computed)
+    sum_nme = sum(x["nme_pa"] for x in computed)
+
+    rows = [header]
+    for x in computed:
+        name = f"{x['code']} - {x['label']}{x['marker']}"
+        rows.append([
+            name,
+            area(x["bgf_oi"], 0) if x["bgf_oi"] else "-",
+            area(x["bgf_ui"], 0) if x["bgf_ui"] else "-",
+            area(x["bgf_total"], 0) if x["bgf_total"] else "-",
+            area(x["nf"], 0) if x["nf"] else "-",
+            str(x["qty"]) if x["qty"] else "-",
+            euro(x["nm_month"], 0) if x["nm_month"] else "-",
+            euro(x["nm_unit"], 0) if x["nm_unit"] else "-",
+            euro(x["nm_m2"], 2) if x["nm_m2"] else "-",
+            euro(x["nme_pa"], 0) if x["nme_pa"] else "-",
+        ])
+
+    nm_m2_total = (sum_nm_month / sum_nf) if sum_nf else 0.0
     rows.append([
-        name,
-        area(x["bgf_oi"], 0) if x["bgf_oi"] else "—",
-        area(x["bgf_ui"], 0) if x["bgf_ui"] else "—",
-        area(x["bgf_total"], 0) if x["bgf_total"] else "—",
-        area(x["nf"], 0) if x["nf"] else "—",
-        str(x["qty"]) if x["qty"] else "—",
-        euro(x["nm_month"], 0) if x["nm_month"] else "—",
-        euro(x["nm_unit"], 0) if x["nm_unit"] else "—",
-        euro(x["nm_m2"], 2) if x["nm_m2"] else "—",
-        euro(x["nme_pa"], 0) if x["nme_pa"] else "—",
+        "Summe",
+        area(sum_bgf_oi, 0) if sum_bgf_oi else "-",
+        area(sum_bgf_ui, 0) if sum_bgf_ui else "-",
+        area(sum_bgf, 0) if sum_bgf else "-",
+        area(sum_nf, 0) if sum_nf else "-",
+        "",
+        euro(sum_nm_month, 0) if sum_nm_month else "-",
+        "",
+        euro(nm_m2_total, 2) if nm_m2_total else "-",
+        euro(sum_nme, 0) if sum_nme else "-",
     ])
 
-nm_m2_total = (sum_nm_month / sum_nf) if sum_nf else 0.0
-rows.append([
-    "Summe",
-    area(sum_bgf_oi, 0) if sum_bgf_oi else "—",
-    area(sum_bgf_ui, 0) if sum_bgf_ui else "—",
-    area(sum_bgf, 0) if sum_bgf else "—",
-    area(sum_nf, 0) if sum_nf else "—",
-    "",
-    euro(sum_nm_month, 0) if sum_nm_month else "—",
-    "",
-    euro(nm_m2_total, 2) if nm_m2_total else "—",
-    euro(sum_nme, 0) if sum_nme else "—",
-])
-
-totals = {
-    "sum_bgf_oi": float(sum_bgf_oi),
-    "sum_bgf_ui": float(sum_bgf_ui),
-    "sum_bgf": float(sum_bgf),
-    "sum_nf": float(sum_nf),
-    "sum_nm_month": float(sum_nm_month),
-    "sum_nme": float(sum_nme),
-}
-return rows, totals
+    totals = {
+        "sum_bgf_oi": float(sum_bgf_oi),
+        "sum_bgf_ui": float(sum_bgf_ui),
+        "sum_bgf": float(sum_bgf),
+        "sum_nf": float(sum_nf),
+        "sum_nm_month": float(sum_nm_month),
+        "sum_nme": float(sum_nme),
+    }
+    return rows, totals
+
 def ratio_str(v: float) -> str:
-if v <= 0:
-return "—"
-return f"{v:.2f}".replace(".", ",")
+    if v <= 0:
+        return "-"
+    return f"{v:.2f}".replace(".", ",")
+
 if st.session_state.step == 2:
-card_start("2) Tabelle / Eckdaten (Kürzel)", "Einheiten auswählen und nur die relevanten Eingaben anzeigen.")
-st.markdown("<div class='small-muted'>WE / GE / Zi / EH / ST (o.i./u.i.) / GA / APP frei kombinierbar. BGF getrennt nach o.i. / u.i. möglich.</div>", unsafe_allow_html=True)
-card_end()
-
-card_start("Grundstück / Kennzahlen", "Basiswerte für GRZ/GFZ und Grundstücksangaben.")
-g1, g2, g3 = st.columns(3, gap="large")
-with g1:
-    st.session_state.site_area_m2 = st.number_input("Grundstücksfläche (m²)", 0.0, value=float(st.session_state.site_area_m2))
-with g2:
-    st.session_state.site_coverage_m2 = st.number_input("Grundfläche / überbaute Fläche (m²)", 0.0, value=float(st.session_state.site_coverage_m2))
-with g3:
-    st.session_state.gross_floor_area_m2 = st.number_input("Geschossfläche (m²)", 0.0, value=float(st.session_state.gross_floor_area_m2))
-
-grz = safe_div(st.session_state.site_coverage_m2, st.session_state.site_area_m2) if st.session_state.site_area_m2 else 0.0
-gfz = safe_div(st.session_state.gross_floor_area_m2, st.session_state.site_area_m2) if st.session_state.site_area_m2 else 0.0
-
-k1, k2, k3 = st.columns(3, gap="large")
-with k1:
-    st.metric("GRZ", ratio_str(grz))
-with k2:
-    st.metric("GFZ", ratio_str(gfz))
-with k3:
-    st.metric("Grundstück", area(st.session_state.site_area_m2, 0) if st.session_state.site_area_m2 else "—")
-card_end()
-
-card_start("Einheiten auswählen", "Bitte zuerst die benötigten Einheiten aktivieren. Nur aktivierte Einheiten werden angezeigt und berechnet.")
-selected = []
-cols = st.columns(4, gap="small")
-for idx, unit in enumerate(UNIT_PRESETS):
-    with cols[idx % 4]:
-        is_checked = unit["id"] in st.session_state.active_units
-        checked = st.checkbox(f"{unit['code']} – {unit['label']}", value=is_checked, key=f"sel_{unit['id']}")
-        if checked:
-            selected.append(unit["id"])
-st.session_state.active_units = selected
-card_end()
-
-card_start("Eingaben je Einheit", "Parameter je Nutzung. Nur aktive Einheiten werden angezeigt.")
-if not st.session_state.active_units:
-    st.markdown("<div class='small-muted'>Bitte mindestens eine Einheit auswählen.</div>", unsafe_allow_html=True)
-else:
-    for unit_id in st.session_state.active_units:
-        row = st.session_state.unit_data.get(unit_id, {})
-        ss_init(f"bgfoi_{unit_id}", float(row.get("bgf_oi", 0.0)))
-        ss_init(f"bgfui_{unit_id}", float(row.get("bgf_ui", 0.0)))
-        ss_init(f"nf_{unit_id}", float(row.get("nf", 0.0)))
-        ss_init(f"qty_{unit_id}", int(row.get("qty", 0)))
-        ss_init(f"bill_{unit_id}", row.get("bill", "pro_einheit"))
-        ss_init(f"rate_{unit_id}", float(row.get("rate", 0.0)))
-        ss_init(f"marker_{unit_id}", row.get("marker", ""))
-        st.markdown(f"<div class='small-muted'><b>{row.get('code','')} – {row.get('label','')}</b></div>", unsafe_allow_html=True)
-
-        d1, d2, d3, d4 = st.columns([1, 1, 1, 1], gap="large")
-        with d1:
-            row["bgf_oi"] = st.number_input("BGF o.i. (m²)", 0.0, key=f"bgfoi_{unit_id}")
-        with d2:
-            row["bgf_ui"] = st.number_input("BGF u.i. (m²)", 0.0, key=f"bgfui_{unit_id}")
-        with d3:
-            row["nf"] = st.number_input("NF (m²)", 0.0, key=f"nf_{unit_id}")
-        with d4:
-            row["qty"] = st.number_input("Anzahl", 0, key=f"qty_{unit_id}")
-
-        e1, e2, e3 = st.columns([1, 1, 1], gap="large")
-        with e1:
-            row["bill"] = st.selectbox(
-                "Abrechnung",
-                list(BILLING.keys()),
-                format_func=lambda k: BILLING[k],
-                key=f"bill_{unit_id}",
-            )
-        with e2:
-            row["rate"] = st.number_input(BILLING.get(row["bill"], "Ansatz"), 0.0, key=f"rate_{unit_id}")
-        with e3:
-            row["marker"] = st.text_input("Marker (optional, z.B. * / **)", key=f"marker_{unit_id}")
-
-        st.session_state.unit_data[unit_id] = row
-        st.markdown("<div class='cos-divider'></div>", unsafe_allow_html=True)
-card_end()
-
-card_start("Preview: Tabelle / Rechnung", "Nur aktivierte Einheiten werden berücksichtigt.")
-rows, totals = build_table_rows_kurzeln()
-
-kk1, kk2, kk3, kk4 = st.columns(4, gap="large")
-with kk1:
-    st.metric("BGF gesamt", area(totals["sum_bgf"], 0) if totals["sum_bgf"] else "—")
-with kk2:
-    st.metric("NF gesamt", area(totals["sum_nf"], 0) if totals["sum_nf"] else "—")
-with kk3:
-    st.metric("NM / Monat", euro(totals["sum_nm_month"], 0) if totals["sum_nm_month"] else "—")
-with kk4:
-    st.metric("NME p.a.", euro(totals["sum_nme"], 0) if totals["sum_nme"] else "—")
-
-header = rows[0]
-body = rows[1:]
-table_as_dicts = [dict(zip(header, r + [""] * (len(header) - len(r)))) for r in body]
-st.dataframe(table_as_dicts, use_container_width=True, hide_index=True)
-card_end()
-
-card_start("Freie Fußnote", "Optionaler Zusatz für die Tabelle.")
-st.session_state.free_footnote = st.text_area("Fußnote(n) (frei)", value=st.session_state.free_footnote, height=90)
-card_end()
-
-nav1, nav2 = st.columns([1, 1], gap="large")
-with nav1:
-    if st.button("← Zurück zu Schritt 1", use_container_width=True):
-        set_step(1)
-with nav2:
-    if st.button("Weiter zu Schritt 3 →", use_container_width=True):
-        set_step(3)
-============================================================
-Step 3 — Uploads + Titel-Auswahl
-============================================================
+    card_start("2) Tabelle / Eckdaten (Kuerzel)", "Einheiten auswaehlen und nur die relevanten Eingaben anzeigen.")
+    st.markdown("<div class='small-muted'>WE / GE / Zi / EH / ST (o.i./u.i.) / GA / APP frei kombinierbar. BGF getrennt nach o.i. / u.i. moeglich.</div>", unsafe_allow_html=True)
+    card_end()
+
+    card_start("Grundstueck / Kennzahlen", "Basiswerte fuer GRZ/GFZ und Grundstuecksangaben.")
+    g1, g2, g3 = st.columns(3, gap="large")
+    with g1:
+        st.session_state.site_area_m2 = st.number_input("Grundstuecksflaeche (m)", 0.0, value=float(st.session_state.site_area_m2))
+    with g2:
+        st.session_state.site_coverage_m2 = st.number_input("Grundflaeche / ueberbaute Flaeche (m)", 0.0, value=float(st.session_state.site_coverage_m2))
+    with g3:
+        st.session_state.gross_floor_area_m2 = st.number_input("Geschossflaeche (m)", 0.0, value=float(st.session_state.gross_floor_area_m2))
+
+    grz = safe_div(st.session_state.site_coverage_m2, st.session_state.site_area_m2) if st.session_state.site_area_m2 else 0.0
+    gfz = safe_div(st.session_state.gross_floor_area_m2, st.session_state.site_area_m2) if st.session_state.site_area_m2 else 0.0
+
+    k1, k2, k3 = st.columns(3, gap="large")
+    with k1:
+        st.metric("GRZ", ratio_str(grz))
+    with k2:
+        st.metric("GFZ", ratio_str(gfz))
+    with k3:
+        st.metric("Grundstueck", area(st.session_state.site_area_m2, 0) if st.session_state.site_area_m2 else "-")
+    card_end()
+
+    card_start("Einheiten auswaehlen", "Bitte zuerst die benoetigten Einheiten aktivieren. Nur aktivierte Einheiten werden angezeigt und berechnet.")
+    selected = []
+    cols = st.columns(4, gap="small")
+    for idx, unit in enumerate(UNIT_PRESETS):
+        with cols[idx % 4]:
+            is_checked = unit["id"] in st.session_state.active_units
+            checked = st.checkbox(f"{unit['code']} - {unit['label']}", value=is_checked, key=f"sel_{unit['id']}")
+            if checked:
+                selected.append(unit["id"])
+    st.session_state.active_units = selected
+    card_end()
+
+    card_start("Eingaben je Einheit", "Parameter je Nutzung. Nur aktive Einheiten werden angezeigt.")
+    if not st.session_state.active_units:
+        st.markdown("<div class='small-muted'>Bitte mindestens eine Einheit auswaehlen.</div>", unsafe_allow_html=True)
+    else:
+        for unit_id in st.session_state.active_units:
+            row = st.session_state.unit_data.get(unit_id, {})
+            ss_init(f"bgfoi_{unit_id}", float(row.get("bgf_oi", 0.0)))
+            ss_init(f"bgfui_{unit_id}", float(row.get("bgf_ui", 0.0)))
+            ss_init(f"nf_{unit_id}", float(row.get("nf", 0.0)))
+            ss_init(f"qty_{unit_id}", int(row.get("qty", 0)))
+            ss_init(f"bill_{unit_id}", row.get("bill", "pro_einheit"))
+            ss_init(f"rate_{unit_id}", float(row.get("rate", 0.0)))
+            ss_init(f"marker_{unit_id}", row.get("marker", ""))
+            st.markdown(f"<div class='small-muted'><b>{row.get('code','')} - {row.get('label','')}</b></div>", unsafe_allow_html=True)
+
+            d1, d2, d3, d4 = st.columns([1, 1, 1, 1], gap="large")
+            with d1:
+                row["bgf_oi"] = st.number_input("BGF o.i. (m)", 0.0, key=f"bgfoi_{unit_id}")
+            with d2:
+                row["bgf_ui"] = st.number_input("BGF u.i. (m)", 0.0, key=f"bgfui_{unit_id}")
+            with d3:
+                row["nf"] = st.number_input("NF (m)", 0.0, key=f"nf_{unit_id}")
+            with d4:
+                row["qty"] = st.number_input("Anzahl", 0, key=f"qty_{unit_id}")
+
+            e1, e2, e3 = st.columns([1, 1, 1], gap="large")
+            with e1:
+                row["bill"] = st.selectbox(
+                    "Abrechnung",
+                    list(BILLING.keys()),
+                    format_func=lambda k: BILLING[k],
+                    key=f"bill_{unit_id}",
+                )
+            with e2:
+                row["rate"] = st.number_input(BILLING.get(row["bill"], "Ansatz"), 0.0, key=f"rate_{unit_id}")
+            with e3:
+                row["marker"] = st.text_input("Marker (optional, z.B. * / **)", key=f"marker_{unit_id}")
+
+            st.session_state.unit_data[unit_id] = row
+            st.markdown("<div class='cos-divider'></div>", unsafe_allow_html=True)
+    card_end()
+
+    card_start("Preview: Tabelle / Rechnung", "Nur aktivierte Einheiten werden beruecksichtigt.")
+    rows, totals = build_table_rows_kurzeln()
+
+    kk1, kk2, kk3, kk4 = st.columns(4, gap="large")
+    with kk1:
+        st.metric("BGF gesamt", area(totals["sum_bgf"], 0) if totals["sum_bgf"] else "-")
+    with kk2:
+        st.metric("NF gesamt", area(totals["sum_nf"], 0) if totals["sum_nf"] else "-")
+    with kk3:
+        st.metric("NM / Monat", euro(totals["sum_nm_month"], 0) if totals["sum_nm_month"] else "-")
+    with kk4:
+        st.metric("NME p.a.", euro(totals["sum_nme"], 0) if totals["sum_nme"] else "-")
+
+    header = rows[0]
+    body = rows[1:]
+    table_as_dicts = [dict(zip(header, r + [""] * (len(header) - len(r)))) for r in body]
+    st.dataframe(table_as_dicts, use_container_width=True, hide_index=True)
+    card_end()
+
+    card_start("Freie Fussnote", "Optionaler Zusatz fuer die Tabelle.")
+    st.session_state.free_footnote = st.text_area("Fussnote(n) (frei)", value=st.session_state.free_footnote, height=90)
+    card_end()
+
+    nav1, nav2 = st.columns([1, 1], gap="large")
+    with nav1:
+        if st.button(" Zurueck zu Schritt 1", use_container_width=True):
+            set_step(1)
+    with nav2:
+        if st.button("Weiter zu Schritt 3 ", use_container_width=True):
+            set_step(3)
+
+# ============================================================
+# Step 3 - Uploads + Titel-Auswahl
+# ============================================================
 def uniq_by_content(upload_list):
-seen = set()
-out = []
-for u in upload_list or []:
-try:
-key = (getattr(u, "name", ""), getattr(u, "size", None))
-except Exception:
-key = (id(u), None)
-if key in seen:
-continue
-seen.add(key)
-out.append(u)
-return out
+    seen = set()
+    out = []
+    for u in upload_list or []:
+        try:
+            key = (getattr(u, "name", ""), getattr(u, "size", None))
+        except Exception:
+            key = (id(u), None)
+        if key in seen:
+            continue
+        seen.add(key)
+        out.append(u)
+    return out
+
 def show_filenames(files, title: str):
-files = [f for f in (files or []) if f]
-if not files:
-st.markdown(f"<div class='small-muted'>{title}: —</div>", unsafe_allow_html=True)
-return
-names = [getattr(f, "name", "Datei") for f in files]
-st.markdown(f"<div class='small-muted'><b>{title}:</b> " + " · ".join([f"{n}" for n in names]) + "</div>", unsafe_allow_html=True)
+    files = [f for f in (files or []) if f]
+    if not files:
+        st.markdown(f"<div class='small-muted'>{title}: -</div>", unsafe_allow_html=True)
+        return
+    names = [getattr(f, "name", "Datei") for f in files]
+    st.markdown(f"<div class='small-muted'><b>{title}:</b> " + " - ".join([f"{n}" for n in names]) + "</div>", unsafe_allow_html=True)
 
 ss_init("deckbild", None)
 ss_init("visu_imgs", [])
 ss_init("flurkarte", None)
 ss_init("bauten_imgs", [])
 ss_init("floorplans", [])
 ss_init("gallery_title_choice", "Bilder aktueller Bautenstand")
 ss_init("bautenstand_text", "Aktueller Bautenstand")
 
 TITLE_CHOICES = [
-"Bilder aktueller Bautenstand",
-"Aktuelle Objektbilder (Bestand)",
-"Bestandsbilder – Zustand bei Ankauf",
-"Modernisierung – aktueller Stand",
-"Kernsanierung – aktueller Stand",
-"Projektstatus / Dokumentation",
+    "Bilder aktueller Bautenstand",
+    "Aktuelle Objektbilder (Bestand)",
+    "Bestandsbilder - Zustand bei Ankauf",
+    "Modernisierung - aktueller Stand",
+    "Kernsanierung - aktueller Stand",
+    "Projektstatus / Dokumentation",
 ]
 
 if st.session_state.step == 3:
-card_start("3) Bilder & Medien", "Uploads werden nicht als Vorschau angezeigt – nur Dateinamen.")
+    card_start("3) Bilder & Medien", "Uploads werden nicht als Vorschau angezeigt - nur Dateinamen.")
 
-st.session_state.gallery_title_choice = st.selectbox(
-    "Titel für diese Bildstrecke (Bautenstand/Objektbilder)",
-    TITLE_CHOICES,
-    index=TITLE_CHOICES.index(st.session_state.gallery_title_choice) if st.session_state.gallery_title_choice in TITLE_CHOICES else 0,
-)
-st.session_state.bautenstand_text = st.text_input("Bautenstand (frei editierbar)", value=st.session_state.bautenstand_text)
-card_end()
-
-card_start("Uploads", "Dateien für Exposé und Visualisierungen.")
-upA, upB = st.columns([1.05, 1.0], gap="large")
-with upA:
-    deckbild = st.file_uploader("Deckblatt-Bild", ["png", "jpg", "jpeg"], key="deck")
-    visu_imgs = st.file_uploader(
-        "Visualisierungen (mehrere) – automatische Verteilung",
-        ["png", "jpg", "jpeg"],
-        accept_multiple_files=True,
-        key="visus",
-    )
-    flurkarte = st.file_uploader("Flurkarte (optional)", ["png", "jpg", "jpeg"], key="flur")
-
-    show_filenames([deckbild] if deckbild else [], "Deckblatt")
-    show_filenames(visu_imgs or [], "Visualisierungen")
-    show_filenames([flurkarte] if flurkarte else [], "Flurkarte")
-
-with upB:
-    bauten_imgs = st.file_uploader(
-        "Bilder (Bautenstand/Objekt) – bis 8 pro Folie",
-        ["png", "jpg", "jpeg"],
-        accept_multiple_files=True,
-        key="bau",
+    st.session_state.gallery_title_choice = st.selectbox(
+        "Titel fuer diese Bildstrecke (Bautenstand/Objektbilder)",
+        TITLE_CHOICES,
+        index=TITLE_CHOICES.index(st.session_state.gallery_title_choice) if st.session_state.gallery_title_choice in TITLE_CHOICES else 0,
     )
-    floorplans = st.file_uploader(
-        "Grundrisse (mehrere) – pro Folie 1",
-        ["png", "jpg", "jpeg"],
-        accept_multiple_files=True,
-        key="fp",
-    )
-    show_filenames(bauten_imgs or [], "Bilderstrecke")
-    show_filenames(floorplans or [], "Grundrisse")
-card_end()
-
-st.session_state.deckbild = deckbild
-st.session_state.visu_imgs = visu_imgs or []
-st.session_state.flurkarte = flurkarte
-st.session_state.bauten_imgs = bauten_imgs or []
-st.session_state.floorplans = floorplans or []
-
-nav1, nav2 = st.columns([1, 1], gap="large")
-with nav1:
-    if st.button("← Zurück zu Schritt 2", use_container_width=True):
-        set_step(2)
-with nav2:
-    if st.button("Weiter zu Schritt 4 →", use_container_width=True):
-        set_step(4)
-============================================================
-PPTX BUILD — HELPERS
-============================================================
+    st.session_state.bautenstand_text = st.text_input("Bautenstand (frei editierbar)", value=st.session_state.bautenstand_text)
+    card_end()
+
+    card_start("Uploads", "Dateien fuer Expos und Visualisierungen.")
+    upA, upB = st.columns([1.05, 1.0], gap="large")
+    with upA:
+        deckbild = st.file_uploader("Deckblatt-Bild", ["png", "jpg", "jpeg"], key="deck")
+        visu_imgs = st.file_uploader(
+            "Visualisierungen (mehrere) - automatische Verteilung",
+            ["png", "jpg", "jpeg"],
+            accept_multiple_files=True,
+            key="visus",
+        )
+        flurkarte = st.file_uploader("Flurkarte (optional)", ["png", "jpg", "jpeg"], key="flur")
+
+        show_filenames([deckbild] if deckbild else [], "Deckblatt")
+        show_filenames(visu_imgs or [], "Visualisierungen")
+        show_filenames([flurkarte] if flurkarte else [], "Flurkarte")
+
+    with upB:
+        bauten_imgs = st.file_uploader(
+            "Bilder (Bautenstand/Objekt) - bis 8 pro Folie",
+            ["png", "jpg", "jpeg"],
+            accept_multiple_files=True,
+            key="bau",
+        )
+        floorplans = st.file_uploader(
+            "Grundrisse (mehrere) - pro Folie 1",
+            ["png", "jpg", "jpeg"],
+            accept_multiple_files=True,
+            key="fp",
+        )
+        show_filenames(bauten_imgs or [], "Bilderstrecke")
+        show_filenames(floorplans or [], "Grundrisse")
+    card_end()
+
+    st.session_state.deckbild = deckbild
+    st.session_state.visu_imgs = visu_imgs or []
+    st.session_state.flurkarte = flurkarte
+    st.session_state.bauten_imgs = bauten_imgs or []
+    st.session_state.floorplans = floorplans or []
+
+    nav1, nav2 = st.columns([1, 1], gap="large")
+    with nav1:
+        if st.button(" Zurueck zu Schritt 2", use_container_width=True):
+            set_step(2)
+    with nav2:
+        if st.button("Weiter zu Schritt 4 ", use_container_width=True):
+            set_step(4)
+
+# ============================================================
+# PPTX BUILD - HELPERS
+# ============================================================
 def build_company_lines_for_businesscard(managing_director: str) -> List[str]:
-lines = []
-if company_name:
-lines.append(company_name)
-if company_street:
-lines.append(company_street)
-if company_zip_city:
-lines.append(company_zip_city)
-if company_phone:
-lines.append(company_phone)
-if company_email:
-lines.append(company_email)
-if company_web:
-lines.append(company_web)
-if managing_director:
-lines.append(managing_director)
-return lines[:9]
+    lines = []
+    if company_name:
+        lines.append(company_name)
+    if company_street:
+        lines.append(company_street)
+    if company_zip_city:
+        lines.append(company_zip_city)
+    if company_phone:
+        lines.append(company_phone)
+    if company_email:
+        lines.append(company_email)
+    if company_web:
+        lines.append(company_web)
+    if managing_director:
+        lines.append(managing_director)
+    return lines[:9]
+
 def build_project_description_text_kurzeln() -> str:
-rows, totals = build_table_rows_kurzeln()
-grz = safe_div(float(st.session_state.site_coverage_m2 or 0.0), float(st.session_state.site_area_m2 or 0.0)) if float(st.session_state.site_area_m2 or 0.0) else 0.0
-gfz = safe_div(float(st.session_state.gross_floor_area_m2 or 0.0), float(st.session_state.site_area_m2 or 0.0)) if float(st.session_state.site_area_m2 or 0.0) else 0.0
-
-facts = {
-    "Adresse": f"{st.session_state.street_full}, {st.session_state.city} ({st.session_state.district})",
-    "Projektart": st.session_state.projektart,
-    "BGF gesamt (m²)": float(totals["sum_bgf"] or 0.0),
-    "NF gesamt (m²)": float(totals["sum_nf"] or 0.0),
-    "NM / Monat (€)": float(totals["sum_nm_month"] or 0.0),
-    "NME p.a. (€)": float(totals["sum_nme"] or 0.0),
-    "Grundstück (m²)": float(st.session_state.site_area_m2 or 0.0),
-    "GRZ": float(grz),
-    "GFZ": float(gfz),
-    "Positionen": rows[1:-1],
-}
+    rows, totals = build_table_rows_kurzeln()
+    grz = safe_div(float(st.session_state.site_coverage_m2 or 0.0), float(st.session_state.site_area_m2 or 0.0)) if float(st.session_state.site_area_m2 or 0.0) else 0.0
+    gfz = safe_div(float(st.session_state.gross_floor_area_m2 or 0.0), float(st.session_state.site_area_m2 or 0.0)) if float(st.session_state.site_area_m2 or 0.0) else 0.0
+
+    facts = {
+        "Adresse": f"{st.session_state.street_full}, {st.session_state.city} ({st.session_state.district})",
+        "Projektart": st.session_state.projektart,
+        "BGF gesamt (m)": float(totals["sum_bgf"] or 0.0),
+        "NF gesamt (m)": float(totals["sum_nf"] or 0.0),
+        "NM / Monat (EUR)": float(totals["sum_nm_month"] or 0.0),
+        "NME p.a. (EUR)": float(totals["sum_nme"] or 0.0),
+        "Grundstueck (m)": float(st.session_state.site_area_m2 or 0.0),
+        "GRZ": float(grz),
+        "GFZ": float(gfz),
+        "Positionen": rows[1:-1],
+    }
+
+    prompt = (
+        "Schreibe einen professionellen, bankfaehigen Fliesstext (1 Absatz, 95-130 Woerter) "
+        "fuer die Expos-Seite "Vorhabensbeschreibung / Eckdaten". "
+        "Nutze ausschliesslich die Daten. Keine Bulletpoints, keine Sternchen. Erfinde nichts.\n\n"
+        f"Daten:\n{facts}\n\n"
+        "Hinweis: Wenn Werte 0/leer sind, formuliere neutral ohne Zahlen."
+    )
+    return sanitize_ai(ai_text(prompt), max_chars=950)
 
-prompt = (
-    "Schreibe einen professionellen, bankfähigen Fließtext (1 Absatz, 95–130 Wörter) "
-    "für die Exposé-Seite „Vorhabensbeschreibung / Eckdaten“. "
-    "Nutze ausschließlich die Daten. Keine Bulletpoints, keine Sternchen. Erfinde nichts.\n\n"
-    f"Daten:\n{facts}\n\n"
-    "Hinweis: Wenn Werte 0/leer sind, formuliere neutral ohne Zahlen."
-)
-return sanitize_ai(ai_text(prompt), max_chars=950)
 def build_company_about_text_extra(expose_type: str, managing_director: str) -> str:
-facts = {
-"Unternehmen": company_name,
-"Sitz": company_zip_city,
-"Register": company_register,
-"Geschäftsführer": managing_director,
-"Website": company_web,
-"Exposé-Typ": expose_type,
-}
-prompt = (
-"Schreibe einen kurzen, bankfähigen Zusatzabsatz (max. 70–90 Wörter) "
-"zur Unternehmensbeschreibung. Keine Bulletpoints. Keine erfundenen Zahlen. "
-"Neutral, seriös, passend für ein Immobilien-Exposé.\n\n"
-f"Daten:\n{facts}"
-)
-return sanitize_ai(ai_text(prompt), max_chars=900)
-============================================================
-PPTX BUILD
-============================================================
+    facts = {
+        "Unternehmen": company_name,
+        "Sitz": company_zip_city,
+        "Register": company_register,
+        "Geschaeftsfuehrer": managing_director,
+        "Website": company_web,
+        "Expos-Typ": expose_type,
+    }
+    prompt = (
+        "Schreibe einen kurzen, bankfaehigen Zusatzabsatz (max. 70-90 Woerter) "
+        "zur Unternehmensbeschreibung. Keine Bulletpoints. Keine erfundenen Zahlen. "
+        "Neutral, serioes, passend fuer ein Immobilien-Expos.\n\n"
+        f"Daten:\n{facts}"
+    )
+    return sanitize_ai(ai_text(prompt), max_chars=900)
+
+# ============================================================
+# PPTX BUILD
+# ============================================================
 def build_pptx() -> Tuple[BytesIO, str]:
-prs = Presentation()
-prs.slide_width = Inches(13.333)
-prs.slide_height = Inches(7.5)
-W, H = 13.333, 7.5
-BG = PALETTE["BG"]
-HEADBG = PALETTE["HEADER_BG"]
-LINEC = PALETTE["LINE"]
-ACC = PALETTE["ACC"]
-GREY = PALETTE["GREY"]
-SOFT = PALETTE["SOFT"]
-TEXT = PALETTE["TEXT_DARK"]
-TILE = PALETTE["TILE"]
-
-logo_png = build_logo_png()
-bg_png = to_png_bytes_from_path(os.path.join(ASSETS_DIR, "background.png"), remove_white=False)
-
-nowb = datetime.now(ZoneInfo("Europe/Berlin"))
-stand_val = nowb.strftime("%d.%m.%Y")
-
-TOP_H = 1.05
-
-# ✅ Einheitliche Ränder (links/rechts/oben/unten konsistent)
-M = 0.35
-CONTENT_X = M
-RIGHT_MARGIN = M
-CONTENT_W = W - CONTENT_X - RIGHT_MARGIN
-
-def header2(slide, title_txt: str, subtitle_txt: str = ""):
-    if bg_png:
-        bg_png.seek(0)
-        slide.shapes.add_picture(bg_png, Inches(0), Inches(0), width=Inches(W), height=Inches(H))
-    else:
-        set_bg(slide, BG)
-    rect(slide, 0, TOP_H - 0.06, W, 0.06, fill=ACC, line=ACC, lw=0)
+    prs = Presentation()
+    prs.slide_width = Inches(13.333)
+    prs.slide_height = Inches(7.5)
+    W, H = 13.333, 7.5
+
+    BG = PALETTE["BG"]
+    HEADBG = PALETTE["HEADER_BG"]
+    LINEC = PALETTE["LINE"]
+    ACC = PALETTE["ACC"]
+    GREY = PALETTE["GREY"]
+    SOFT = PALETTE["SOFT"]
+    TEXT = PALETTE["TEXT_DARK"]
+    TILE = PALETTE["TILE"]
+
+    logo_png = build_logo_png()
+    background_png = load_background_png()
+
+    nowb = datetime.now(ZoneInfo("Europe/Berlin"))
+    stand_val = nowb.strftime("%d.%m.%Y")
+
+    TOP_H = 1.05
+
+    #  Einheitliche Raender (links/rechts/oben/unten konsistent)
+    M = 0.35
+    CONTENT_X = M
+    RIGHT_MARGIN = M
+    CONTENT_W = W - CONTENT_X - RIGHT_MARGIN
+
+    def add_background(slide):
+        if background_png:
+            background_png.seek(0)
+            slide.shapes.add_picture(background_png, Inches(0), Inches(0), width=Inches(W), height=Inches(H))
+        else:
+            set_bg(slide, BG)
+
+    def header2(slide, title_txt: str, subtitle_txt: str = ""):
+        add_background(slide)
+        rect(slide, 0, TOP_H - 0.06, W, 0.06, fill=ACC, line=ACC, lw=0)
+
+        add_textbox(slide, CONTENT_X, 0.18, 9.10, 0.52, title_txt, size=21.0, bold=True, color=TEXT)
+        if subtitle_txt:
+            add_textbox(slide, CONTENT_X, 0.70, 9.10, 0.30, subtitle_txt, size=11.0, color=GREY)
+
+        add_logo(slide, logo_png, slide_w=W, x_override=W - RIGHT_MARGIN - 2.00, y_override=0.22, w_override=2.00, h_override=0.70)
+
+    def kpi_row_1x4(slide, tiles: List[Tuple[str, str]], x0, y0, w, h):
+        gapx = 0.20
+        cell_w = (w - gapx * 3) / 4
+        for i in range(4):
+            x = x0 + i * (cell_w + gapx)
+            rect(slide, x, y0, cell_w, h, fill=TILE, line=LINEC, lw=1)
+            rect(slide, x, y0, 0.08, h, fill=ACC, line=ACC, lw=0)
+            label, value = tiles[i] if i < len(tiles) else ("", "-")
+            add_textbox(slide, x + 0.18, y0 + 0.14, cell_w - 0.30, 0.30, label, size=10.6, color=GREY, bold=True, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE)
+            add_3d_value(slide, x + 0.18, y0 + 0.42, cell_w - 0.30, h - 0.55, value, size=24, main=TEXT, shadow=RGBColor(220, 220, 220), dx=0.02, dy=0.02, bold=False, align=PP_ALIGN.LEFT)
+
+    def company_businesscard_overlay(slide, x, y, w, h, lines: List[str], show_title: bool = True):
+        card = rect(slide, x, y, w, h, fill=TILE, line=LINEC, lw=1)
+        _set_shape_fill_transparency(card, alpha=0.12)
+        rect(slide, x, y, 0.08, h, fill=ACC, line=ACC, lw=0)
+
+        if show_title:
+            add_textbox(slide, x + 0.16, y + 0.14, w - 0.26, 0.28, "Unternehmen", size=11.0, bold=True, color=TEXT)
+            add_text_autofit(slide, x + 0.16, y + 0.44, w - 0.26, h - 0.56, "\n".join(lines), start_size=11.0, min_size=8.2, color=TEXT, align=PP_ALIGN.LEFT)
+        else:
+            add_text_autofit(slide, x + 0.16, y + 0.14, w - 0.26, h - 0.26, "\n".join(lines), start_size=11.0, min_size=8.2, color=TEXT, align=PP_ALIGN.LEFT)
+
+    deckbild = st.session_state.get("deckbild", None)
+    visu_imgs = st.session_state.get("visu_imgs", [])
+    flurkarte = st.session_state.get("flurkarte", None)
+    bauten_imgs = st.session_state.get("bauten_imgs", [])
+    floorplans = st.session_state.get("floorplans", [])
+
+    deck_buf = image_fill_box_no_round(deckbild, 3200, 2100) if deckbild else None
+    visu_list_uploads = uniq_by_content([u for u in (visu_imgs or []) if u])
+    all_visus = visu_list_uploads[:]
+
+    managing_director = "Geschaeftsfuehrer: Dipl.-Ing. Oral Coskun"
+
+    #  Totals aus Step2
+    rows_table, totals = build_table_rows_kurzeln()
+    sum_bgf = float(totals["sum_bgf"] or 0.0)
+    sum_nf = float(totals["sum_nf"] or 0.0)
+    total_month = float(totals["sum_nm_month"] or 0.0)
+    total_year = float(totals["sum_nme"] or 0.0)
+    footnote_free = (st.session_state.get("free_footnote") or "").strip()
+
+    # Slide 1 - Deckblatt
+    s1 = prs.slides.add_slide(prs.slide_layouts[6])
+    header2(s1, st.session_state.projektart, f"{st.session_state.city}")
+
+    image_y = TOP_H
+    image_h = H - TOP_H
+    add_picture(s1, deck_buf, 0, image_y, W, image_h,
+                placeholder_text="Kein Bild vorhanden.", placeholder_color=GREY)
+
+    info_w, info_h = 5.20, 1.18
+    info_x, info_y = CONTENT_X + 0.25, 5.90
+    addr_box = rect(s1, info_x, info_y, info_w, info_h, fill=TILE, line=LINEC, lw=1)
+    _set_shape_fill_transparency(addr_box, alpha=0.10)
+    rect(s1, info_x, info_y, 0.08, info_h, fill=ACC, line=ACC, lw=0)
+
+    add_textbox(s1, info_x + 0.24, info_y + 0.12, info_w - 0.34, 0.42, st.session_state.street_full, size=13.0, bold=True, color=TEXT)
+    add_textbox(s1, info_x + 0.24, info_y + 0.52, info_w - 0.34, 0.30, f"{st.session_state.district} - {st.session_state.city}", size=10.8, color=GREY)
+    add_textbox(s1, info_x + 0.24, info_y + 0.82, info_w - 0.34, 0.26, f"Stand: {stand_val}", size=10.2, color=GREY)
+
+    company_businesscard_overlay(
+        s1,
+        CONTENT_X + CONTENT_W - 3.20, 1.45,
+        3.20, 1.85,
+        build_company_lines_for_businesscard(managing_director),
+        show_title=False,
+    )
 
-    add_textbox(slide, CONTENT_X, 0.18, 9.10, 0.52, title_txt, size=21.0, bold=True, color=TEXT)
-    if subtitle_txt:
-        add_textbox(slide, CONTENT_X, 0.70, 9.10, 0.30, subtitle_txt, size=11.0, color=GREY)
+    # Slide 2 - Vorhabensbeschreibung / Eckdaten
+    s2 = prs.slides.add_slide(prs.slide_layouts[6])
+    header2(
+        s2,
+        "Vorhabensbeschreibung / Eckdaten",
+        f"{st.session_state.city} - {st.session_state.street_full}",
+    )
 
-    add_logo(slide, logo_png, slide_w=W, x_override=W - RIGHT_MARGIN - 2.00, y_override=0.22, w_override=2.00, h_override=0.70)
+    TOP_Y = 1.28
+    GRID_H = 6.05
+    PAD = 0.12
+    GAP_X = 0.22
+    GAP_Y = 0.18
+
+    full_x = CONTENT_X
+    full_w = CONTENT_W
+
+    kpi_h = 1.28
+    kpi_row_1x4(
+        s2,
+        [
+            ("BGF gesamt", area(sum_bgf, 0) if sum_bgf else "-"),
+            ("Nutzflaeche", area(sum_nf, 0) if sum_nf else "-"),
+            ("NM / Monat", euro(total_month, 0) if total_month else "-"),
+            ("NME p.a.", euro(total_year, 0) if total_year else "-"),
+        ],
+        x0=full_x + PAD, y0=TOP_Y + PAD, w=full_w - 2 * PAD, h=kpi_h - 2 * PAD
+    )
 
-def kpi_row_1x4(slide, tiles: List[Tuple[str, str]], x0, y0, w, h):
-    gapx = 0.20
-    cell_w = (w - gapx * 3) / 4
-    for i in range(4):
-        x = x0 + i * (cell_w + gapx)
-        rect(slide, x, y0, cell_w, h, fill=TILE, line=LINEC, lw=1)
-        rect(slide, x, y0, 0.08, h, fill=ACC, line=ACC, lw=0)
-        label, value = tiles[i] if i < len(tiles) else ("", "—")
-        add_textbox(slide, x + 0.18, y0 + 0.14, cell_w - 0.30, 0.30, label, size=10.6, color=GREY, bold=True, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE)
-        add_3d_value(slide, x + 0.18, y0 + 0.42, cell_w - 0.30, h - 0.55, value, size=24, main=TEXT, shadow=RGBColor(220, 220, 220), dx=0.02, dy=0.02, bold=False, align=PP_ALIGN.LEFT)
-
-def company_businesscard_overlay(slide, x, y, w, h, lines: List[str], show_title: bool = True):
-    card = rect(slide, x, y, w, h, fill=TILE, line=LINEC, lw=1)
-    _set_shape_fill_transparency(card, alpha=0.12)
-    rect(slide, x, y, 0.08, h, fill=ACC, line=ACC, lw=0)
-
-    if show_title:
-        add_textbox(slide, x + 0.16, y + 0.14, w - 0.26, 0.28, "Unternehmen", size=11.0, bold=True, color=TEXT)
-        add_text_autofit(slide, x + 0.16, y + 0.44, w - 0.26, h - 0.56, "\n".join(lines), start_size=11.0, min_size=8.2, color=TEXT, align=PP_ALIGN.LEFT)
-    else:
-        add_text_autofit(slide, x + 0.16, y + 0.14, w - 0.26, h - 0.26, "\n".join(lines), start_size=11.0, min_size=8.2, color=TEXT, align=PP_ALIGN.LEFT)
-
-deckbild = st.session_state.get("deckbild", None)
-visu_imgs = st.session_state.get("visu_imgs", [])
-flurkarte = st.session_state.get("flurkarte", None)
-bauten_imgs = st.session_state.get("bauten_imgs", [])
-floorplans = st.session_state.get("floorplans", [])
-
-deck_buf = image_fill_box_no_round(deckbild, 3200, 2100) if deckbild else None
-cover_h = int(3200 * ((H - TOP_H) / W))
-deck_cover_buf = image_fill_box_no_round(deckbild, 3200, cover_h) if deckbild else None
-visu_list_uploads = uniq_by_content([u for u in (visu_imgs or []) if u])
-all_visus = visu_list_uploads[:]
-
-managing_director = "Geschäftsführer: Dipl.-Ing. Oral Coskun"
-
-# ✅ Totals aus Step2
-rows_table, totals = build_table_rows_kurzeln()
-sum_bgf = float(totals["sum_bgf"] or 0.0)
-sum_nf = float(totals["sum_nf"] or 0.0)
-total_month = float(totals["sum_nm_month"] or 0.0)
-total_year = float(totals["sum_nme"] or 0.0)
-footnote_free = (st.session_state.get("free_footnote") or "").strip()
-
-# Slide 1 — Deckblatt
-s1 = prs.slides.add_slide(prs.slide_layouts[6])
-header2(s1, st.session_state.projektart, f"{st.session_state.city}")
-
-add_picture(s1, deck_cover_buf, 0, TOP_H, W, H - TOP_H,
-            placeholder_text="Kein Bild vorhanden.", placeholder_color=GREY)
-
-info_w, info_h = 5.20, 1.18
-info_x, info_y = CONTENT_X + 0.25, 5.90
-addr_box = rect(s1, info_x, info_y, info_w, info_h, fill=TILE, line=LINEC, lw=1)
-_set_shape_fill_transparency(addr_box, alpha=0.10)
-rect(s1, info_x, info_y, 0.08, info_h, fill=ACC, line=ACC, lw=0)
-
-add_textbox(s1, info_x + 0.24, info_y + 0.12, info_w - 0.34, 0.42, st.session_state.street_full, size=13.0, bold=True, color=TEXT)
-add_textbox(s1, info_x + 0.24, info_y + 0.52, info_w - 0.34, 0.30, f"{st.session_state.district} · {st.session_state.city}", size=10.8, color=GREY)
-add_textbox(s1, info_x + 0.24, info_y + 0.82, info_w - 0.34, 0.26, f"Stand: {stand_val}", size=10.2, color=GREY)
-
-company_businesscard_overlay(
-    s1,
-    CONTENT_X + CONTENT_W - 3.20, 1.45,
-    3.20, 1.85,
-    build_company_lines_for_businesscard(managing_director),
-    show_title=False,
-)
+    below_y = TOP_Y + kpi_h + GAP_Y
+    below_h = GRID_H - kpi_h - GAP_Y
 
-# Slide 2 — Vorhabensbeschreibung / Eckdaten
-s2 = prs.slides.add_slide(prs.slide_layouts[6])
-header2(
-    s2,
-    "Vorhabensbeschreibung / Eckdaten",
-    f"{st.session_state.city} · {st.session_state.street_full}",
-)
+    left_w = 7.15
+    right_w = full_w - left_w - GAP_X
+    left_x = full_x
+    right_x = full_x + left_w + GAP_X
 
-TOP_Y = 1.28
-GRID_H = 6.05
-PAD = 0.12
-GAP_X = 0.22
-GAP_Y = 0.18
-
-full_x = CONTENT_X
-full_w = CONTENT_W
-
-kpi_h = 1.28
-kpi_row_1x4(
-    s2,
-    [
-        ("BGF gesamt", area(sum_bgf, 0) if sum_bgf else "—"),
-        ("Nutzfläche", area(sum_nf, 0) if sum_nf else "—"),
-        ("NM / Monat", euro(total_month, 0) if total_month else "—"),
-        ("NME p.a.", euro(total_year, 0) if total_year else "—"),
-    ],
-    x0=full_x + PAD, y0=TOP_Y + PAD, w=full_w - 2 * PAD, h=kpi_h - 2 * PAD
-)
+    rect(s2, left_x, below_y, left_w, below_h, fill=SOFT, line=LINEC, lw=1)
+    rect(s2, right_x, below_y, right_w, below_h, fill=SOFT, line=LINEC, lw=1)
 
-below_y = TOP_Y + kpi_h + GAP_Y
-below_h = GRID_H - kpi_h - GAP_Y
+    desc_h = 1.55
+    desc_x = left_x + PAD
+    desc_y = below_y + PAD
+    desc_w = left_w - 2 * PAD
 
-left_w = 7.15
-right_w = full_w - left_w - GAP_X
-left_x = full_x
-right_x = full_x + left_w + GAP_X
+    rect(s2, desc_x, desc_y, desc_w, desc_h, fill=TILE, line=LINEC, lw=1)
 
-rect(s2, left_x, below_y, left_w, below_h, fill=SOFT, line=LINEC, lw=1)
-rect(s2, right_x, below_y, right_w, below_h, fill=SOFT, line=LINEC, lw=1)
+    add_textbox(s2, desc_x + 0.16, desc_y + 0.12, desc_w - 0.26, 0.28,
+                "Vorhabensbeschreibung", size=11.2, bold=True, color=TEXT, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE)
 
-desc_h = 1.55
-desc_x = left_x + PAD
-desc_y = below_y + PAD
-desc_w = left_w - 2 * PAD
+    desc_text = build_project_description_text_kurzeln()
 
-rect(s2, desc_x, desc_y, desc_w, desc_h, fill=TILE, line=LINEC, lw=1)
+    add_text_autofit(
+        s2, desc_x + 0.16, desc_y + 0.44, desc_w - 0.26, desc_h - 0.56,
+        desc_text, start_size=9.6, min_size=7.8, color=TEXT, align=PP_ALIGN.JUSTIFY, v_anchor=MSO_ANCHOR.TOP
+    )
 
-add_textbox(s2, desc_x + 0.16, desc_y + 0.12, desc_w - 0.26, 0.28,
-            "Vorhabensbeschreibung", size=11.2, bold=True, color=TEXT, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE)
+    table_x = left_x + PAD
+    table_y = desc_y + desc_h + GAP_Y
+    table_w = left_w - 2 * PAD
+    table_h = below_h - (table_y - below_y) - PAD - 0.22
+
+    rect(s2, table_x, table_y, table_w, table_h, fill=TILE, line=LINEC, lw=1)
+    add_table(
+        s2,
+        x=table_x + 0.06, y=table_y + 0.06,
+        w=table_w - 0.12, h=table_h - 0.12,
+        rows=rows_table,
+        header_fill=TABLE_GREY, header_text=RGBColor(255, 255, 255),
+        zebra_a=RGBColor(255, 255, 255), zebra_b=RGBColor(248, 248, 248),
+        text_color=RGBColor(20, 20, 20), border_hex="D0D0D0"
+    )
 
-desc_text = build_project_description_text_kurzeln()
+    if footnote_free:
+        add_textbox(s2, table_x, table_y + table_h + 0.06, table_w, 0.30,
+                    footnote_free,
+                    size=9.0, color=GREY, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE, pad=6)
+
+    img_pad = PAD
+    inner_rx = right_x + img_pad
+    inner_ry = below_y + img_pad
+    inner_rw = right_w - 2 * img_pad
+    inner_rh = below_h - 2 * img_pad
+    img_gap = 0.18
+    each_h = (inner_rh - img_gap) / 2
+
+    rect(s2, inner_rx, inner_ry, inner_rw, each_h, fill=TILE, line=LINEC, lw=1)
+    add_picture(s2, deck_buf, inner_rx + 0.06, inner_ry + 0.06, inner_rw - 0.12, each_h - 0.12,
+                placeholder_text="Kein Bild vorhanden.", placeholder_color=GREY)
+
+    v2 = image_fill_box_no_round(all_visus[0], 3200, 1800) if len(all_visus) >= 1 else None
+    rect(s2, inner_rx, inner_ry + each_h + img_gap, inner_rw, each_h, fill=TILE, line=LINEC, lw=1)
+    add_picture(s2, v2, inner_rx + 0.06, inner_ry + each_h + img_gap + 0.06, inner_rw - 0.12, each_h - 0.12,
+                placeholder_text="Kein Bild vorhanden.", placeholder_color=GREY)
+
+    # Slide 3/4 - Makro / Mikro
+    lat, lng, _ = geocode(full_address_for_maps(st.session_state.street_full, st.session_state.city))
+    macro_pois = pick_pois_for_macro(lat, lng)
+    micro_pois = pick_pois_for_micro(lat, lng)
 
-add_text_autofit(
-    s2, desc_x + 0.16, desc_y + 0.44, desc_w - 0.26, desc_h - 0.56,
-    desc_text, start_size=9.6, min_size=7.8, color=TEXT, align=PP_ALIGN.JUSTIFY, v_anchor=MSO_ANCHOR.TOP
-)
+    def info_left_map_right(slide, title_txt, sub_txt, zoom, pois, prompt_txt, show_distances=True):
+        header2(slide, title_txt, sub_txt)
 
-table_x = left_x + PAD
-table_y = desc_y + desc_h + GAP_Y
-table_w = left_w - 2 * PAD
-table_h = below_h - (table_y - below_y) - PAD - 0.22
-
-rect(s2, table_x, table_y, table_w, table_h, fill=TILE, line=LINEC, lw=1)
-add_table(
-    s2,
-    x=table_x + 0.06, y=table_y + 0.06,
-    w=table_w - 0.12, h=table_h - 0.12,
-    rows=rows_table,
-    header_fill=TABLE_GREY, header_text=RGBColor(255, 255, 255),
-    zebra_a=RGBColor(255, 255, 255), zebra_b=RGBColor(248, 248, 248),
-    text_color=RGBColor(20, 20, 20), border_hex="D0D0D0"
-)
+        left_w = 5.85
+        gap_x = 0.22
+        right_x = CONTENT_X + left_w + gap_x
+        right_w = CONTENT_W - left_w - gap_x
 
-if footnote_free:
-    add_textbox(s2, table_x, table_y + table_h + 0.06, table_w, 0.30,
-                footnote_free,
-                size=9.0, color=GREY, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE, pad=6)
-
-img_pad = PAD
-inner_rx = right_x + img_pad
-inner_ry = below_y + img_pad
-inner_rw = right_w - 2 * img_pad
-inner_rh = below_h - 2 * img_pad
-img_gap = 0.18
-each_h = (inner_rh - img_gap) / 2
-
-rect(s2, inner_rx, inner_ry, inner_rw, each_h, fill=TILE, line=LINEC, lw=1)
-add_picture(s2, deck_buf, inner_rx + 0.06, inner_ry + 0.06, inner_rw - 0.12, each_h - 0.12,
-            placeholder_text="Kein Bild vorhanden.", placeholder_color=GREY)
-
-v2 = image_fill_box_no_round(all_visus[0], 3200, 1800) if len(all_visus) >= 1 else None
-rect(s2, inner_rx, inner_ry + each_h + img_gap, inner_rw, each_h, fill=TILE, line=LINEC, lw=1)
-add_picture(s2, v2, inner_rx + 0.06, inner_ry + each_h + img_gap + 0.06, inner_rw - 0.12, each_h - 0.12,
-            placeholder_text="Kein Bild vorhanden.", placeholder_color=GREY)
-
-# Slide 3/4 — Makro / Mikro
-lat, lng, _ = geocode(full_address_for_maps(st.session_state.street_full, st.session_state.city))
-macro_pois = pick_pois_for_macro(lat, lng)
-micro_pois = pick_pois_for_micro(lat, lng)
-
-def info_left_map_right(slide, title_txt, sub_txt, zoom, pois, prompt_txt, show_distances=True):
-    header2(slide, title_txt, sub_txt)
-
-    left_w = 5.85
-    gap_x = 0.22
-    right_x = CONTENT_X + left_w + gap_x
-    right_w = CONTENT_W - left_w - gap_x
-
-    rect(slide, CONTENT_X, 1.35, left_w, 5.90, fill=SOFT, line=LINEC, lw=1)
-
-    rect(slide, CONTENT_X + 0.14, 1.53, left_w - 0.28, 2.92, fill=TILE, line=LINEC, lw=1)
-    txt = sanitize_ai(ai_text(prompt_txt), max_chars=1600)
-    add_text_autofit(slide, CONTENT_X + 0.26, 1.64, left_w - 0.52, 2.70, txt,
-                     start_size=9.6, min_size=7.0, color=TEXT, align=PP_ALIGN.JUSTIFY)
-
-    list_x = CONTENT_X + 0.14
-    list_y = 4.62
-    list_w = left_w - 0.28
-    list_h = 2.63
-
-    rect(slide, list_x, list_y, list_w, list_h, fill=TILE, line=LINEC, lw=1)
-    draw_poi_list_vertical(slide, list_x, list_y, list_w, list_h, pois, PALETTE)
-
-    rect(slide, right_x, 1.35, right_w, 5.90, fill=SOFT, line=LINEC, lw=1)
-    mp = try_build_map_with_fallback(lat, lng, zoom=zoom, pois=pois, show_distances=bool(show_distances))
-    add_picture(slide, mp, right_x + 0.10, 1.45, right_w - 0.20, 5.70)
-
-s3 = prs.slides.add_slide(prs.slide_layouts[6])
-macro_prompt = (
-    f"Erstelle einen bankentauglichen Zusatztext zur Makrolage (120–170 Wörter) "
-    f"für {st.session_state.street_full}, {st.session_state.city}. "
-    f"Fokus: Einbindung in Stadt/Region, überregionale Anbindung (Straße/Schiene), Umfeld. Keine erfundenen Zahlen."
-)
-info_left_map_right(
-    s3,
-    "Makrolage / Analyse",
-    f"{st.session_state.city} · {st.session_state.street_full}",
-    zoom=int(st.session_state.macro_zoom),
-    pois=macro_pois,
-    prompt_txt=macro_prompt,
-    show_distances=bool(st.session_state.macro_show_markers),
-)
+        rect(slide, CONTENT_X, 1.35, left_w, 5.90, fill=SOFT, line=LINEC, lw=1)
 
-s4 = prs.slides.add_slide(prs.slide_layouts[6])
-micro_prompt = (
-    f"Erstelle einen bankentauglichen Zusatztext zur Mikrolage (120–170 Wörter) "
-    f"für {st.session_state.street_full}, {st.session_state.city} ({st.session_state.district}). "
-    f"Fokus: Nahversorgung, ÖPNV, Umfeld, Nutzungsqualität. Keine erfundenen Zahlen."
-)
-info_left_map_right(
-    s4,
-    "Mikrolage / Analyse",
-    f"{st.session_state.city} · {st.session_state.street_full}",
-    zoom=int(st.session_state.micro_zoom),
-    pois=micro_pois,
-    prompt_txt=micro_prompt,
-    show_distances=bool(st.session_state.micro_show_markers),
-)
+        rect(slide, CONTENT_X + 0.14, 1.53, left_w - 0.28, 2.92, fill=TILE, line=LINEC, lw=1)
+        txt = sanitize_ai(ai_text(prompt_txt), max_chars=1600)
+        add_text_autofit(slide, CONTENT_X + 0.26, 1.64, left_w - 0.52, 2.70, txt,
+                         start_size=9.6, min_size=7.0, color=TEXT, align=PP_ALIGN.JUSTIFY)
 
-# Flurkarte
-if flurkarte:
-    s5 = prs.slides.add_slide(prs.slide_layouts[6])
-    header2(s5, "Aktuelle Flurkarte", f"{st.session_state.city} · {st.session_state.street_full}")
-    rect(s5, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
-    pic = image_fill_box_no_round(flurkarte, 3600, 2200)
-    rect(s5, CONTENT_X + 0.10, 1.45, CONTENT_W - 0.20, 5.70, fill=TILE, line=LINEC, lw=1)
-    add_picture(s5, pic, CONTENT_X + 0.16, 1.51, CONTENT_W - 0.32, 5.58)
-
-# Galleries
-def gallery_construction(title_txt: str, uploads: List):
-    if not uploads:
-        return
-    imgs = [u for u in uploads if u]
-    while imgs:
-        s = prs.slides.add_slide(prs.slide_layouts[6])
-        header2(s, title_txt, f"{st.session_state.city} · {st.session_state.projektart}")
-        rect(s, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
-
-        batch = imgs[:8]
-        imgs = imgs[8:]
-        n = len(batch)
-        x0, y0 = CONTENT_X + 0.22, 1.42
-        area_w, area_h = CONTENT_W - 0.44, 5.76
-        gapg = 0.18
-
-        if n <= 3:
-            cols, rowsN = n, 1
-        elif n == 4:
-            cols, rowsN = 2, 2
-        elif n in (5, 6):
-            cols, rowsN = 3, 2
-        else:
-            cols, rowsN = 4, 2
+        list_x = CONTENT_X + 0.14
+        list_y = 4.62
+        list_w = left_w - 0.28
+        list_h = 2.63
+
+        rect(slide, list_x, list_y, list_w, list_h, fill=TILE, line=LINEC, lw=1)
+        draw_poi_list_vertical(slide, list_x, list_y, list_w, list_h, pois, PALETTE)
+
+        rect(slide, right_x, 1.35, right_w, 5.90, fill=SOFT, line=LINEC, lw=1)
+        mp = try_build_map_with_fallback(lat, lng, zoom=zoom, pois=pois, show_distances=bool(show_distances))
+        add_picture(slide, mp, right_x + 0.10, 1.45, right_w - 0.20, 5.70)
 
-        cell_w = (area_w - gapg * (cols - 1)) / cols
-        cell_h = (area_h - gapg * (rowsN - 1)) / rowsN
+    s3 = prs.slides.add_slide(prs.slide_layouts[6])
+    macro_prompt = (
+        f"Erstelle einen bankentauglichen Zusatztext zur Makrolage (120-170 Woerter) "
+        f"fuer {st.session_state.street_full}, {st.session_state.city}. "
+        f"Fokus: Einbindung in Stadt/Region, ueberregionale Anbindung (Strasse/Schiene), Umfeld. Keine erfundenen Zahlen."
+    )
+    info_left_map_right(
+        s3,
+        "Makrolage / Analyse",
+        f"{st.session_state.city} - {st.session_state.street_full}",
+        zoom=int(st.session_state.macro_zoom),
+        pois=macro_pois,
+        prompt_txt=macro_prompt,
+        show_distances=bool(st.session_state.macro_show_markers),
+    )
+
+    s4 = prs.slides.add_slide(prs.slide_layouts[6])
+    micro_prompt = (
+        f"Erstelle einen bankentauglichen Zusatztext zur Mikrolage (120-170 Woerter) "
+        f"fuer {st.session_state.street_full}, {st.session_state.city} ({st.session_state.district}). "
+        f"Fokus: Nahversorgung, OePNV, Umfeld, Nutzungsqualitaet. Keine erfundenen Zahlen."
+    )
+    info_left_map_right(
+        s4,
+        "Mikrolage / Analyse",
+        f"{st.session_state.city} - {st.session_state.street_full}",
+        zoom=int(st.session_state.micro_zoom),
+        pois=micro_pois,
+        prompt_txt=micro_prompt,
+        show_distances=bool(st.session_state.micro_show_markers),
+    )
 
-        for i in range(n):
-            r = i // cols
-            c = i % cols
-            if r == rowsN - 1:
-                last_row_count = n - (cols * (rowsN - 1))
-                shift = (((cols - last_row_count) * (cell_w + gapg)) / 2.0) if last_row_count < cols else 0.0
+    # Flurkarte
+    if flurkarte:
+        s5 = prs.slides.add_slide(prs.slide_layouts[6])
+        header2(s5, "Aktuelle Flurkarte", f"{st.session_state.city} - {st.session_state.street_full}")
+        rect(s5, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
+        pic = image_fill_box_no_round(flurkarte, 3600, 2200)
+        rect(s5, CONTENT_X + 0.10, 1.45, CONTENT_W - 0.20, 5.70, fill=TILE, line=LINEC, lw=1)
+        add_picture(s5, pic, CONTENT_X + 0.16, 1.51, CONTENT_W - 0.32, 5.58)
+
+    # Galleries
+    def gallery_construction(title_txt: str, uploads: List):
+        if not uploads:
+            return
+        imgs = [u for u in uploads if u]
+        while imgs:
+            s = prs.slides.add_slide(prs.slide_layouts[6])
+            header2(s, title_txt, f"{st.session_state.city} - {st.session_state.projektart}")
+            rect(s, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
+
+            batch = imgs[:8]
+            imgs = imgs[8:]
+            n = len(batch)
+            x0, y0 = CONTENT_X + 0.22, 1.42
+            area_w, area_h = CONTENT_W - 0.44, 5.76
+            gapg = 0.18
+
+            if n <= 3:
+                cols, rowsN = n, 1
+            elif n == 4:
+                cols, rowsN = 2, 2
+            elif n in (5, 6):
+                cols, rowsN = 3, 2
             else:
-                shift = 0.0
-            x = x0 + c * (cell_w + gapg) + shift
-            y = y0 + r * (cell_h + gapg)
-            rect(s, x, y, cell_w, cell_h, fill=TILE, line=LINEC, lw=1)
-            pic = image_fill_box_no_round(batch[i], int(cell_w * 1000), int(cell_h * 1000))
-            add_picture(s, pic, x + 0.06, y + 0.06, cell_w - 0.12, cell_h - 0.12)
-
-def gallery_visuals_hero(title_txt: str, deck: Optional[BytesIO], uploads: List):
-    vis = []
-    if deck:
-        vis.append(deck)
-    for u in uploads or []:
-        if u:
-            vis.append(u)
-    if not vis:
-        return
-    first_batch = True
-    remaining = vis[:]
-    while remaining:
-        sN = prs.slides.add_slide(prs.slide_layouts[6])
-        header2(sN, title_txt, f"{st.session_state.city} · {st.session_state.projektart}")
-        rect(sN, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
-
-        batch = remaining[:8]
-        remaining = remaining[8:]
-        n = len(batch)
-        x0b, y0b = CONTENT_X + 0.22, 1.42
-        area_wb, area_hb = CONTENT_W - 0.44, 5.76
-        gapb = 0.18
-
-        if n <= 3:
-            cols, rowsN = n, 1
-        elif n == 4:
-            cols, rowsN = 2, 2
-        elif n in (5, 6):
-            cols, rowsN = 3, 2
-        else:
-            cols, rowsN = 4, 2
-
-        cell_w = (area_wb - gapb * (cols - 1)) / cols
-        cell_h = (area_hb - gapb * (rowsN - 1)) / rowsN
-
-        for i in range(n):
-            r = i // cols
-            c = i % cols
-            x = x0b + c * (cell_w + gapb)
-            y = y0b + r * (cell_h + gapb)
-            rect(sN, x, y, cell_w, cell_h, fill=TILE, line=LINEC, lw=1)
-            inner_pad = 0.04 if (first_batch and i == 0) else 0.06
-            img = image_fill_box_no_round(batch[i], int(cell_w * 1000), int(cell_h * 1000))
-            add_picture(sN, img, x + inner_pad, y + inner_pad, cell_w - (inner_pad * 2), cell_h - (inner_pad * 2))
-        first_batch = False
-
-if bauten_imgs:
-    construction_title = (st.session_state.get("bautenstand_text") or "").strip()
-    if not construction_title:
-        construction_title = st.session_state.get("gallery_title_choice", "Bilder aktueller Bautenstand")
-    gallery_construction(construction_title, bauten_imgs)
-
-if deck_buf or all_visus:
-    gallery_visuals_hero("Visualisierungen", deck_buf, all_visus)
-
-# Grundrisse
-if floorplans:
-    for fp in floorplans:
-        s = prs.slides.add_slide(prs.slide_layouts[6])
-        header2(s, "Grundriss", f"{st.session_state.city} · {st.session_state.street_full}")
-        rect(s, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
-        rect(s, CONTENT_X + 0.10, 1.45, CONTENT_W - 0.20, 5.70, fill=TILE, line=LINEC, lw=1)
-        pic = image_fill_box_no_round(fp, 3600, 2200)
-        add_picture(s, pic, CONTENT_X + 0.16, 1.51, CONTENT_W - 0.32, 5.58)
-
-# Letzte Folie
-org_left_text_de = (
-    "Cosimo Investment Group GmbH ist ein inhabergeführtes Familienunternehmen mit Sitz in Duisburg "
-    "und seit 1995 erfolgreich im deutschen Immobilienmarkt tätig. Hauptgesellschafter und Geschäftsführer "
-    "ist Herr Dipl.-Ing. Oral Coskun.\n\n"
-    "Der Tätigkeitsschwerpunkt der Unternehmensgruppe liegt im Ankauf, der Planung, Projektentwicklung, "
-    "baulichen Umsetzung sowie der mittel- bis langfristigen Bestandshaltung von Wohn- und Gewerbeimmobilien. "
-    "Ergänzend erfolgt der Verkauf ausgewählter Projekte nach Fertigstellung.\n\n"
-    "Die Cosimo Group deckt wesentliche Wertschöpfungsstufen gruppenintern ab – von der Projektentwicklung "
-    "und Ingenieurleistung über die Bauausführung bis hin zum Asset- und Property-Management."
-)
+                cols, rowsN = 4, 2
+
+            cell_w = (area_w - gapg * (cols - 1)) / cols
+            cell_h = (area_h - gapg * (rowsN - 1)) / rowsN
+
+            for i in range(n):
+                r = i // cols
+                c = i % cols
+                if r == rowsN - 1:
+                    last_row_count = n - (cols * (rowsN - 1))
+                    shift = (((cols - last_row_count) * (cell_w + gapg)) / 2.0) if last_row_count < cols else 0.0
+                else:
+                    shift = 0.0
+                x = x0 + c * (cell_w + gapg) + shift
+                y = y0 + r * (cell_h + gapg)
+                rect(s, x, y, cell_w, cell_h, fill=TILE, line=LINEC, lw=1)
+                pic = image_fill_box_no_round(batch[i], int(cell_w * 1000), int(cell_h * 1000))
+                add_picture(s, pic, x + 0.06, y + 0.06, cell_w - 0.12, cell_h - 0.12)
+
+    def gallery_visuals_hero(title_txt: str, deck: Optional[BytesIO], uploads: List):
+        vis = []
+        if deck:
+            vis.append(deck)
+        for u in uploads or []:
+            if u:
+                vis.append(u)
+        if not vis:
+            return
+        first_batch = True
+        remaining = vis[:]
+        while remaining:
+            sN = prs.slides.add_slide(prs.slide_layouts[6])
+            header2(sN, title_txt, f"{st.session_state.city} - {st.session_state.projektart}")
+            rect(sN, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
+
+            batch = remaining[:8]
+            remaining = remaining[8:]
+            n = len(batch)
+            x0b, y0b = CONTENT_X + 0.22, 1.42
+            area_wb, area_hb = CONTENT_W - 0.44, 5.76
+            gapb = 0.18
+
+            if n <= 3:
+                cols, rowsN = n, 1
+            elif n == 4:
+                cols, rowsN = 2, 2
+            elif n in (5, 6):
+                cols, rowsN = 3, 2
+            else:
+                cols, rowsN = 4, 2
+
+            cell_w = (area_wb - gapb * (cols - 1)) / cols
+            cell_h = (area_hb - gapb * (rowsN - 1)) / rowsN
+
+            for i in range(n):
+                r = i // cols
+                c = i % cols
+                x = x0b + c * (cell_w + gapb)
+                y = y0b + r * (cell_h + gapb)
+                rect(sN, x, y, cell_w, cell_h, fill=TILE, line=LINEC, lw=1)
+                inner_pad = 0.04 if (first_batch and i == 0) else 0.06
+                img = image_fill_box_no_round(batch[i], int(cell_w * 1000), int(cell_h * 1000))
+                add_picture(sN, img, x + inner_pad, y + inner_pad, cell_w - (inner_pad * 2), cell_h - (inner_pad * 2))
+            first_batch = False
+
+    if bauten_imgs:
+        construction_title = (st.session_state.get("bautenstand_text") or "").strip()
+        if not construction_title:
+            construction_title = st.session_state.get("gallery_title_choice", "Bilder aktueller Bautenstand")
+        gallery_construction(construction_title, bauten_imgs)
+
+    if deck_buf or all_visus:
+        gallery_visuals_hero("Visualisierungen", deck_buf, all_visus)
+
+    # Grundrisse
+    if floorplans:
+        for fp in floorplans:
+            s = prs.slides.add_slide(prs.slide_layouts[6])
+            header2(s, "Grundriss", f"{st.session_state.city} - {st.session_state.street_full}")
+            rect(s, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
+            rect(s, CONTENT_X + 0.10, 1.45, CONTENT_W - 0.20, 5.70, fill=TILE, line=LINEC, lw=1)
+            pic = image_fill_box_no_round(fp, 3600, 2200)
+            add_picture(s, pic, CONTENT_X + 0.16, 1.51, CONTENT_W - 0.32, 5.58)
+
+    # Letzte Folie
+    org_left_text_de = (
+        "Cosimo Investment Group GmbH ist ein inhabergefuehrtes Familienunternehmen mit Sitz in Duisburg "
+        "und seit 1995 erfolgreich im deutschen Immobilienmarkt taetig. Hauptgesellschafter und Geschaeftsfuehrer "
+        "ist Herr Dipl.-Ing. Oral Coskun.\n\n"
+        "Der Taetigkeitsschwerpunkt der Unternehmensgruppe liegt im Ankauf, der Planung, Projektentwicklung, "
+        "baulichen Umsetzung sowie der mittel- bis langfristigen Bestandshaltung von Wohn- und Gewerbeimmobilien. "
+        "Ergaenzend erfolgt der Verkauf ausgewaehlter Projekte nach Fertigstellung.\n\n"
+        "Die Cosimo Group deckt wesentliche Wertschoepfungsstufen gruppenintern ab - von der Projektentwicklung "
+        "und Ingenieurleistung ueber die Bauausfuehrung bis hin zum Asset- und Property-Management."
+    )
 
-org_text_extra = build_company_about_text_extra(st.session_state.expose_type, managing_director)
-org_text = (org_left_text_de + "\n\n" + org_text_extra).strip()
-
-org_diagram_buf = load_org_diagram()
-ref_imgs_bufs = load_ref_images()
-
-s_last = prs.slides.add_slide(prs.slide_layouts[6])
-header2(s_last, "Investor / Organigramm", f"{company_name}")
-
-M2 = M
-full_w = W - 2 * M2
-content_y = 1.30
-content_h = 6.05
-top_y = content_y
-top_h = 3.55
-gapc = 0.24
-col_w = (full_w - gapc) / 2
-left_x = M2
-right_x = M2 + col_w + gapc
-
-rect(s_last, left_x, top_y, col_w, top_h, fill=SOFT, line=LINEC, lw=1)
-rect(s_last, right_x, top_y, col_w, top_h, fill=SOFT, line=LINEC, lw=1)
-
-pad_in = 0.14
-rect(s_last, left_x + pad_in, top_y + pad_in, col_w - 2 * pad_in, top_h - 2 * pad_in, fill=TILE, line=LINEC, lw=1)
-add_text_autofit(
-    s_last,
-    left_x + pad_in + 0.06, top_y + pad_in + 0.06,
-    col_w - 2 * pad_in - 0.12, top_h - 2 * pad_in - 0.12,
-    org_text,
-    start_size=10.0, min_size=7.0, color=TEXT, align=PP_ALIGN.JUSTIFY
-)
+    org_text_extra = build_company_about_text_extra(st.session_state.expose_type, managing_director)
+    org_text = (org_left_text_de + "\n\n" + org_text_extra).strip()
+
+    org_diagram_buf = load_org_diagram()
+    ref_imgs_bufs = load_ref_images()
+
+    s_last = prs.slides.add_slide(prs.slide_layouts[6])
+    header2(s_last, "Investor / Organigramm", f"{company_name}")
+
+    M2 = M
+    full_w = W - 2 * M2
+    content_y = 1.30
+    content_h = 6.05
+    top_y = content_y
+    top_h = 3.55
+    gapc = 0.24
+    col_w = (full_w - gapc) / 2
+    left_x = M2
+    right_x = M2 + col_w + gapc
+
+    rect(s_last, left_x, top_y, col_w, top_h, fill=SOFT, line=LINEC, lw=1)
+    rect(s_last, right_x, top_y, col_w, top_h, fill=SOFT, line=LINEC, lw=1)
+
+    pad_in = 0.14
+    rect(s_last, left_x + pad_in, top_y + pad_in, col_w - 2 * pad_in, top_h - 2 * pad_in, fill=TILE, line=LINEC, lw=1)
+    add_text_autofit(
+        s_last,
+        left_x + pad_in + 0.06, top_y + pad_in + 0.06,
+        col_w - 2 * pad_in - 0.12, top_h - 2 * pad_in - 0.12,
+        org_text,
+        start_size=10.0, min_size=7.0, color=TEXT, align=PP_ALIGN.JUSTIFY
+    )
 
-if org_diagram_buf:
-    dimg = image_fill_box_no_round(org_diagram_buf, 3000, 1800)
-    inner_pad = 0.10
-    rect(s_last, right_x + inner_pad, top_y + inner_pad, col_w - 2 * inner_pad, top_h - 2 * inner_pad, fill=TILE, line=LINEC, lw=1)
-    add_picture(s_last, dimg, right_x + inner_pad + 0.05, top_y + inner_pad + 0.05, col_w - 2 * inner_pad - 0.10, top_h - 2 * inner_pad - 0.10)
-else:
-    add_textbox(s_last, right_x + pad_in, top_y + (top_h / 2) - 0.25, col_w - 2 * pad_in, 0.5,
-                "Organigramm fehlt in /assets/organigramm.*", size=12.0, color=GREY, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
-
-ref_y = top_y + top_h + 0.22
-ref_h = (content_y + content_h) - ref_y
-ref_x = M2
-ref_w = full_w
-gap2 = 0.22
-card_w = (ref_w - 3 * gap2) / 4
-card_h = ref_h
-
-for i in range(4):
-    x = ref_x + i * (card_w + gap2)
-    y = ref_y
-    rect(s_last, x, y, card_w, card_h, fill=SOFT, line=LINEC, lw=1)
-
-    img_buf = ref_imgs_bufs[i] if i < len(ref_imgs_bufs) else None
-    if img_buf:
-        pic = image_fill_box_no_round(img_buf, 2400, 1500)
-        pad_img = 0.12
-        add_picture(s_last, pic, x + pad_img, y + pad_img, card_w - 2 * pad_img, card_h - 2 * pad_img)
+    if org_diagram_buf:
+        dimg = image_fill_box_no_round(org_diagram_buf, 3000, 1800)
+        inner_pad = 0.10
+        rect(s_last, right_x + inner_pad, top_y + inner_pad, col_w - 2 * inner_pad, top_h - 2 * inner_pad, fill=TILE, line=LINEC, lw=1)
+        add_picture(s_last, dimg, right_x + inner_pad + 0.05, top_y + inner_pad + 0.05, col_w - 2 * inner_pad - 0.10, top_h - 2 * inner_pad - 0.10)
     else:
-        add_textbox(s_last, x + 0.12, y + (card_h / 2) - 0.2, card_w - 0.24, 0.4,
-                    "Kein Bild vorhanden.", size=10.5, color=GREY, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
-
-out = BytesIO()
-prs.save(out)
-out.seek(0)
-fname = f"Expose_{sanitize_filename(st.session_state.street_full)}.pptx"
-return out, fname
-============================================================
-Step 4 — Export
-============================================================
-if st.session_state.step == 4:
-card_start("4) Export", "Erstellt die PowerPoint und bietet sie direkt als Download an.")
-cL, cR = st.columns([1.2, 1.0], gap="large")
-with cL:
-if st.button("📥 PowerPoint erstellen", use_container_width=True):
-prog = st.progress(0, text="Export wird vorbereitet …")
-try:
-prog.progress(20, text="Daten werden geprüft …")
-time.sleep(0.05)
-            prog.progress(45, text="Inhalte werden aufgebaut …")
-            time.sleep(0.05)
-
-            prog.progress(65, text="Karten werden vorbereitet …")
-            time.sleep(0.05)
-
-            prog.progress(85, text="PowerPoint wird erstellt …")
-
-            pptx_bytes, fname = build_pptx()
-
-            prog.progress(100, text="Fertig ✅")
-            st.success("PowerPoint erstellt.")
-            st.download_button(
-                "⬇️ Exposé (PPTX) herunterladen",
-                pptx_bytes,
-                file_name=fname,
-                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
-                use_container_width=True,
-            )
-        except Exception as e:
-            prog.empty()
-            st.error(f"Erstellung fehlgeschlagen: {e}")
-
-with cR:
-    st.markdown(
-        "<div class='small-muted'>Hinweis: Inhalte werden aus deinen Eingaben erzeugt. "
-        "Wenn Karten nicht verfügbar sind, wird automatisch ein Platzhalterbild genutzt.</div>",
-        unsafe_allow_html=True,
-    )
-card_end()
-
-nav1, nav2 = st.columns([1, 1], gap="large")
-with nav1:
-    if st.button("← Zurück zu Schritt 3", use_container_width=True):
-        set_step(3)
-st.markdown("</div>", unsafe_allow_html=True)
-ich brauche den Script in einem
-Kopieren
-============================================================
-COSIMO LOGIN GATE — SINGLE USER / PRODUCTIVE
-============================================================
-import os
-import base64
-import streamlit as st
-import time
-LOGIN_USER = "cosimo"
-LOGIN_PASS = "cs"
-
-if "cosimo_logged_in" not in st.session_state:
-st.session_state.cosimo_logged_in = False
-if "cosimo_failed" not in st.session_state:
-st.session_state.cosimo_failed = 0
-if "cosimo_lock_until" not in st.session_state:
-st.session_state.cosimo_lock_until = 0.0
-
-def cosimo_login():
-st.set_page_config(
-page_title="Cosimo Exposé Studio – Login",
-page_icon="🟥",
-layout="centered",
-initial_sidebar_state="collapsed",
-)
-
-assets_dir = os.path.join(os.path.dirname(__file__), "assets") if "__file__" in globals() else "assets"
-login_logo_path = None
-for ext in ("png", "jpg", "jpeg"):
-    p = os.path.join(assets_dir, f"logo.{ext}")
-    if os.path.exists(p):
-        login_logo_path = p
-        break
-
-st.markdown(
-    """
-    <style>
-    section[data-testid="stSidebar"] {display:none !important;}
-    div[data-testid="collapsedControl"] {display:none !important;}
-
-    .stApp{ background: #EFF1F4; }
-
-    .login-card{
-        max-width:460px;
-        margin:100px auto;
-        padding:34px 32px 30px 32px;
-        border-radius:20px;
-        background: #FFFFFF;
-        box-shadow: 0 26px 80px rgba(0,0,0,.10);
-        border: 1px solid rgba(0,0,0,.08);
-        text-align:center;
-    }
-
-    .login-logo-img{
-        display:flex;
-        align-items:center;
-        justify-content:center;
-        margin:0 0 10px 0;
-    }
-    .login-logo-img img{
-        width:100%;
-        max-width:250px;
-        height:auto;
-    }
-    .login-sub{
-        color:rgba(0,0,0,.55);
-        font-size:13px;
-        margin:8px 0 18px 0;
-    }
-
-    .login-micro{
-        color:rgba(0,0,0,.48);
-        font-size:12px;
-        margin:0 0 16px 0;
-    }
-
-    .stTextInput label {color:#111 !important; font-weight:800 !important;}
-    .stTextInput input{
-        border-radius:12px !important;
-        background:#FFFFFF !important;
-        border: 1px solid rgba(0,0,0,.14) !important;
-        font-weight:700;
-        color:#111 !important;
-        padding:0.58rem 0.75rem !important;
-    }
-    .stTextInput input:focus{
-        outline:none !important;
-        border:1px solid rgba(224,5,24,.60) !important;
-        box-shadow:0 0 0 4px rgba(224,5,24,.14) !important;
-    }
-
-    .stButton button{
-        border-radius:12px !important;
-        background:#E00518 !important;
-        color:white !important;
-        font-weight:900 !important;
-        border: 1px solid rgba(224,5,24,.65) !important;
-        padding:0.78rem 1rem !important;
-        box-shadow:0 16px 45px rgba(224,5,24,.22);
-    }
-    .stButton button:hover{filter:brightness(1.03); transform:translateY(-1px);}
-    </style>
-    """,
-    unsafe_allow_html=True,
-)
-
-now = time.time()
-if now < st.session_state.cosimo_lock_until:
-    wait = int(st.session_state.cosimo_lock_until - now)
-    st.error(f"⛔ Zu viele Fehlversuche – bitte {wait} Sekunden warten.")
-    st.stop()
-
-st.markdown("<div class='login-card'>", unsafe_allow_html=True)
-
-if login_logo_path:
-    try:
-        with open(login_logo_path, "rb") as f:
-            encoded = base64.b64encode(f.read()).decode("utf-8")
-        ext = os.path.splitext(login_logo_path)[1].lstrip(".").lower()
-        mime = "png" if ext not in ("jpg", "jpeg") else "jpeg"
-        st.markdown(
-            f"<div class='login-logo-img'><img src='data:image/{mime};base64,{encoded}' /></div>",
-            unsafe_allow_html=True,
-        )
-    except Exception:
-        st.image(login_logo_path, width=240)
-
-st.markdown(
-    """
-    <div class="login-sub">Exposé Studio · Geschützter Zugang</div>
-    <div class="login-micro">Bitte melden Sie sich mit Ihren Zugangsdaten an.</div>
-    """,
-    unsafe_allow_html=True,
-)
-
-user = st.text_input("ID")
-pwd = st.text_input("Passwort", type="password")
-
-if st.button("LOGIN", use_container_width=True):
-    if user == LOGIN_USER and pwd == LOGIN_PASS:
-        st.session_state.cosimo_logged_in = True
-        st.session_state.cosimo_failed = 0
-        st.session_state.cosimo_lock_until = 0.0
-        st.rerun()
-    else:
-        st.session_state.cosimo_failed += 1
-        st.error("Falsche ID oder Passwort")
-        if st.session_state.cosimo_failed >= 5:
-            st.session_state.cosimo_lock_until = time.time() + 60
-            st.session_state.cosimo_failed = 0
-            st.error("⛔ 60 Sekunden gesperrt")
-
-st.markdown("</div>", unsafe_allow_html=True)
-st.stop()
-if not st.session_state.cosimo_logged_in:
-cosimo_login()
-============================================================
-app.py — Cosimo Exposé Studio (DEUTSCH) + PPTX Generator (GOOGLE-ONLY)
-============================================================
-import re
-import math
-import requests
-from io import BytesIO
-from typing import List, Dict, Tuple, Optional
-from datetime import datetime
-from zoneinfo import ZoneInfo
-from PIL import Image as PILImage
-from PIL import ImageDraw, ImageFont
-
-from pptx import Presentation
-from pptx.util import Inches, Pt
-from pptx.dml.color import RGBColor
-from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
-from pptx.enum.shapes import MSO_SHAPE
-from pptx.oxml.xmlchemy import OxmlElement
-from pptx.oxml.ns import qn
-
-from openai import OpenAI
-
-============================================================
-✅ LOCALHOST UI — CLEAN (nur Deutsch)
-============================================================
-UI_BG = "#F6F7F9"
-UI_CARD = "#FFFFFF"
-UI_CARD_2 = "#FBFBFD"
-UI_LINE = "rgba(0,0,0,0.06)"
-UI_TEXT = "#121212"
-UI_MUTED = "rgba(0,0,0,0.55)"
-UI_ACC = "#E00518"
-UI_HEAD = "#EEF0F4" # Titelbereich 1 Nummer dunkler
-st.markdown(
-f"""
-<style>
-section[data-testid="stSidebar"] {{display:none !important;}}
-div[data-testid="collapsedControl"] {{display:none !important;}}
-
-  html, body, [class*="css"] {{
-    font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial !important;
-  }}
-  .stApp {{
-    background: {UI_BG};
-    color: {UI_TEXT};
-  }}
-
-  /* Weniger Außenabstand => mehr Platz */
-  .block-container {{
-    padding-top: 0.55rem !important;
-    padding-bottom: 1rem !important;
-    padding-left: 0.75rem !important;
-    padding-right: 0.75rem !important;
-    max-width: 1240px !important;
-  }}
-
-  .cos-shell {{
-    border: 1px solid {UI_LINE};
-    border-radius: 20px;
-    background: {UI_CARD};
-    box-shadow: 0 18px 60px rgba(0,0,0,0.08);
-    padding: 14px 14px 6px 14px;
-  }}
-  .cos-header {{
-    display:flex; align-items:center; justify-content:space-between; gap:16px;
-    padding: 14px 16px;
-    border-radius: 16px;
-    background: {UI_HEAD};
-    border: 1px solid {UI_LINE};
-  }}
-  .cos-title {{
-    font-size: 22px; font-weight: 900; letter-spacing: -0.02em; margin:0; color:{UI_TEXT};
-  }}
-  .cos-sub {{
-    margin-top: 4px; color: rgba(0,0,0,0.62); font-size: 12.5px;
-  }}
-  .cos-stepper {{
-    display:flex; gap:10px; align-items:center; flex-wrap:wrap; margin-top: 10px;
-  }}
-  .step-chip {{
-    padding: 6px 10px; border-radius: 999px; font-size: 11.5px; font-weight: 800;
-    border: 1px solid {UI_LINE}; background: {UI_CARD_2}; color: {UI_MUTED};
-  }}
-  .step-chip.active {{
-    background: rgba(224,5,24,0.12); color: {UI_ACC}; border-color: rgba(224,5,24,0.25);
-  }}
-
-  .cos-card {{
-    border: 1px solid {UI_LINE};
-    border-radius: 16px;
-    background: {UI_CARD};
-    padding: 16px;
-    box-shadow: 0 8px 24px rgba(0,0,0,0.04);
-    margin-bottom: 14px;
-  }}
-  .cos-card-title {{
-    font-weight: 900; font-size: 14px; margin: 0 0 6px 0; color: {UI_TEXT};
-  }}
-  .cos-card-desc {{
-    color:{UI_MUTED}; font-size: 12px; margin-bottom: 12px;
-  }}
-
-  .h2 {{
-    font-weight: 900; font-size: 16px; margin: 0 0 10px 0; color: {UI_TEXT};
-  }}
-  .small-muted {{
-    color:{UI_MUTED}; font-size: 12px;
-  }}
-  hr {{
-    display:none;
-  }}
-  .cos-divider {{
-    height:1px;
-    background:{UI_LINE};
-    margin:12px 0;
-    border-radius:999px;
-  }}
-
-  .stButton > button,
-  .stDownloadButton > button {{
-    border-radius: 12px !important;
-    border: 1px solid rgba(224,5,24,0.55) !important;
-    background: {UI_ACC} !important;
-    color: white !important;
-    font-weight: 800 !important;
-    padding: 0.70rem 0.95rem !important;
-    box-shadow: 0 12px 30px rgba(224,5,24,0.16);
-  }}
-  .stButton > button:hover,
-  .stDownloadButton > button:hover {{
-    filter: brightness(1.03);
-    transform: translateY(-1px);
-  }}
-
-  .stTextInput input, .stNumberInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {{
-    border-radius: 12px !important;
-    border: 1px solid rgba(0,0,0,0.12) !important;
-    background: #FFFFFF !important;
-    color: #111 !important;
-    font-weight: 650 !important;
-  }}
-  .stTextInput label, .stNumberInput label, .stTextArea label, .stSelectbox label {{
-    color: {UI_TEXT} !important;
-    font-weight: 850 !important;
-  }}
-  .stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus {{
-    outline: none !important;
-    border: 1px solid rgba(224,5,24,0.70) !important;
-    box-shadow: 0 0 0 4px rgba(224,5,24,0.14) !important;
-  }}
-
-  div[data-testid="stDataFrame"] {{
-    border-radius: 16px;
-    overflow: hidden;
-    border: 1px solid rgba(0,0,0,0.08);
-  }}
-
-  .stCaption {{ color: {UI_MUTED} !important; }}
-</style>
-""",
-unsafe_allow_html=True,
-)
-NBSP = "\u00A0"
-
-============================================================
-ENV / API (Streamlit Secrets FIRST)
-============================================================
-def get_secret(name: str) -> str:
-v = ""
-try:
-v = str(st.secrets.get(name, "")).strip()
-except Exception:
-v = ""
-if not v:
-v = (os.getenv(name) or "").strip()
-return v
-OPENAI_KEY = get_secret("OPENAI_API_KEY")
-if not OPENAI_KEY:
-st.error("OPENAI_API_KEY ist nicht gesetzt. (Settings → Secrets oder ENV)")
-st.stop()
-
-GMAPS_KEY = get_secret("GOOGLE_MAPS_API_KEY")
-if not GMAPS_KEY:
-st.error("GOOGLE_MAPS_API_KEY ist nicht gesetzt. (Settings → Secrets oder ENV)")
-st.stop()
-
-MAPBOX_KEY = get_secret("MAPBOX_API_KEY")
-
-client = OpenAI(api_key=OPENAI_KEY)
-
-============================================================
-✅ PPTX COLORS
-============================================================
-ACC_RED = RGBColor(224, 5, 24) # #E00518 (Linie)
-TABLE_GREY = RGBColor(158, 157, 158) # #9e9d9e (Tabellenkopf)
-BG_LIGHT = RGBColor(245, 245, 245)
-HEADER_BG_DARK = RGBColor(235, 235, 235)
-SOFT_LIGHT = RGBColor(236, 236, 236)
-TILE_LIGHT = RGBColor(255, 255, 255)
-LINE_LIGHT = RGBColor(200, 200, 200)
-TEXT_DARK = RGBColor(20, 20, 20)
-TEXT_MUTED = RGBColor(90, 90, 90)
-
-PALETTE = {
-"BG": BG_LIGHT,
-"HEADER_BG": HEADER_BG_DARK,
-"LINE": LINE_LIGHT,
-"TILE": TILE_LIGHT,
-"ACC": ACC_RED,
-"GREY": TEXT_MUTED,
-"SOFT": SOFT_LIGHT,
-"TEXT_DARK": TEXT_DARK,
-}
-
-============================================================
-ASSETS
-============================================================
-ASSETS_DIR = os.path.join(os.path.dirname(file), "assets") if "file" in globals() else "assets"
-============================================================
-Helpers: formatting
-============================================================
-def num_de(v: float, decimals=0, suffix="") -> str:
-fmt = f"{v:,.{decimals}f}"
-fmt = fmt.replace(",", "X").replace(".", ",").replace("X", ".")
-return f"{fmt}{suffix}"
-def euro(v: float, decimals=0) -> str:
-suf = f"{NBSP}€"
-return num_de(v, decimals, suf)
-
-def area(v: float, decimals=0) -> str:
-suf = f"{NBSP}m²"
-return num_de(v, decimals, suf)
-
-def dist_fmt(meters: Optional[float]) -> str:
-if meters is None:
-return "—"
-if meters < 1000:
-return f"{int(round(meters))}{NBSP}m"
-km = meters / 1000.0
-return f"{km:.1f}".replace(".", ",") + f"{NBSP}km"
-
-def sanitize_filename(s: str) -> str:
-s = (s or "").strip()
-s = s.replace("ß", "ss")
-s = re.sub(r"[^\w- ]+", "", s, flags=re.U)
-s = re.sub(r"\s+", "", s).strip("")
-return s or "Expose"
-
-def ellipsize(s: str, max_len: int) -> str:
-s = (s or "").strip()
-if len(s) <= max_len:
-return s
-return s[: max(0, max_len - 1)].rstrip() + "…"
-
-============================================================
-IMAGE HELPERS
-============================================================
-def _remove_white_bg(img: PILImage.Image, threshold=245) -> PILImage.Image:
-img = img.convert("RGBA")
-px = img.getdata()
-new = []
-for r, g, b, a in px:
-if r >= threshold and g >= threshold and b >= threshold:
-new.append((r, g, b, 0))
-else:
-new.append((r, g, b, a))
-img.putdata(new)
-return img
-def to_png_bytes_from_path(path: str, remove_white=False) -> Optional[BytesIO]:
-if not path or not os.path.exists(path):
-return None
-try:
-img = PILImage.open(path).convert("RGBA")
-if remove_white:
-img = _remove_white_bg(img, threshold=245)
-buf = BytesIO()
-img.save(buf, format="PNG")
-buf.seek(0)
-return buf
-except Exception:
-return None
-
-def crop_to_aspect(img: PILImage.Image, target_w: int, target_h: int) -> PILImage.Image:
-target_ratio = target_w / target_h
-w, h = img.size
-current_ratio = w / h
-if current_ratio > target_ratio:
-new_w = int(h * target_ratio)
-left = (w - new_w) // 2
-img = img.crop((left, 0, left + new_w, h))
-else:
-new_h = int(w / target_ratio)
-top = (h - new_h) // 2
-img = img.crop((0, top, w, top + new_h))
-return img.resize((target_w, target_h), resample=PILImage.LANCZOS)
-
-def image_fill_box_no_round(uploaded_or_buf, target_w=2600, target_h=1600) -> Optional[BytesIO]:
-if not uploaded_or_buf:
-return None
-try:
-if hasattr(uploaded_or_buf, "seek"):
-uploaded_or_buf.seek(0)
-img = PILImage.open(uploaded_or_buf).convert("RGBA")
-else:
-img = PILImage.open(uploaded_or_buf).convert("RGBA")
-img = crop_to_aspect(img, target_w, target_h)
-buf = BytesIO()
-img.save(buf, format="PNG")
-buf.seek(0)
-return buf
-except Exception:
-return None
-
-def build_logo_png() -> Optional[BytesIO]:
-for ext in ("png", "jpg", "jpeg"):
-p = os.path.join(ASSETS_DIR, f"logo.{ext}")
-b = to_png_bytes_from_path(p, remove_white=False)
-if b:
-return b
-return None
-
-def load_org_diagram() -> Optional[BytesIO]:
-for ext in ("png", "jpg", "jpeg"):
-p = os.path.join(ASSETS_DIR, f"organigramm.{ext}")
-b = to_png_bytes_from_path(p, remove_white=False)
-if b:
-return b
-return None
-
-def load_ref_images() -> List[BytesIO]:
-out: List[BytesIO] = []
-for i in range(1, 5):
-found = None
-for ext in ("png", "jpg", "jpeg"):
-p = os.path.join(ASSETS_DIR, f"ref{i}.{ext}")
-b = to_png_bytes_from_path(p, remove_white=False)
-if b:
-found = b
-break
-if found:
-out.append(found)
-return out
-
-============================================================
-AI TEXT (Deutsch)
-============================================================
-def ai_text(prompt: str) -> str:
-sys = (
-"Du bist ein sachlicher Immobilienanalyst für Banken/Investoren. "
-"Keine Markdown-Formatierung, keine Sternchen, keine Bulletpoints. "
-"Klar, kompakt, ohne Wiederholungen. Keine erfundenen Zahlen/Fakten."
-)
-r = client.chat.completions.create(
-model="gpt-4o-mini",
-temperature=0.25,
-messages=[{"role": "system", "content": sys}, {"role": "user", "content": prompt}],
-)
-return (r.choices[0].message.content or "").strip()
-def sanitize_ai(text: str, max_chars: int = 1600) -> str:
-t0 = text or ""
-t0 = re.sub(r"[#_>]+", "", t0)
-t0 = re.sub(r"^\s[-•]\s*", "", t0, flags=re.M)
-t0 = re.sub(r"\n{3,}", "\n\n", t0).strip()
-if max_chars and len(t0) > max_chars:
-t0 = t0[:max_chars].rstrip()
-return t0
-
-============================================================
-CALCULATIONS
-============================================================
-def safe_div(a: float, b: float) -> float:
-return 0.0 if not b else float(a) / float(b)
-============================================================
-ADDRESS HELPERS (Hausnummer ist in "street_full" enthalten)
-============================================================
-def full_address_for_maps(street_full: str, city: str) -> str:
-street_full = (street_full or "").strip()
-city = (city or "").strip()
-return f"{street_full}, {city}".strip().strip(",")
-============================================================
-GOOGLE MAPS HELPERS (Deutsch)
-============================================================
-def gmaps_get(url, params, timeout=25):
-r = requests.get(url, params=params, timeout=timeout)
-if r.status_code != 200:
-raise RuntimeError(f"Google API HTTP {r.status_code}")
-return r.json()
-def geocode(address: str) -> Tuple[float, float, str]:
-url = "https://maps.googleapis.com/maps/api/geocode/json"
-data = gmaps_get(url, {"address": address, "key": GMAPS_KEY, "language": "de"})
-if data.get("status") != "OK":
-raise RuntimeError(f"Geocoding fehlgeschlagen: {data.get('status')}")
-res = data["results"][0]
-loc = res["geometry"]["location"]
-return float(loc["lat"]), float(loc["lng"]), res.get("formatted_address", address)
+        add_textbox(s_last, right_x + pad_in, top_y + (top_h / 2) - 0.25, col_w - 2 * pad_in, 0.5,
+                    "Organigramm fehlt in /assets/organigramm.*", size=12.0, color=GREY, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
 
-def places_nearby(lat: float, lng: float, place_type: str, radius: int, max_results: int):
-url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
-data = gmaps_get(
-url,
-{
-"location": f"{lat},{lng}",
-"radius": radius,
-"type": place_type,
-"language": "de",
-"key": GMAPS_KEY,
-},
-)
-if data.get("status") not in ("OK", "ZERO_RESULTS"):
-return []
-out = []
-for rr in data.get("results", [])[:max_results]:
-loc = rr.get("geometry", {}).get("location", {})
-out.append({"name": rr.get("name"), "lat": loc.get("lat"), "lng": loc.get("lng"), "types": rr.get("types", [])})
-return out
+    ref_y = top_y + top_h + 0.22
+    ref_h = (content_y + content_h) - ref_y
+    ref_x = M2
+    ref_w = full_w
+    gap2 = 0.22
+    card_w = (ref_w - 3 * gap2) / 4
+    card_h = ref_h
 
-def distance_matrix(origin_lat: float, origin_lng: float, dests: List[Tuple[float, float]], mode="driving"):
-if not dests:
-return []
-url = "https://maps.googleapis.com/maps/api/distancematrix/json"
-destinations = "|".join([f"{d[0]},{d[1]}" for d in dests])
-data = gmaps_get(
-url,
-{
-"origins": f"{origin_lat},{origin_lng}",
-"destinations": destinations,
-"mode": mode,
-"units": "metric",
-"language": "de",
-"key": GMAPS_KEY,
-},
-)
-if data.get("status") != "OK":
-return [{"distance_m": None} for _ in dests]
-elements = data["rows"][0]["elements"]
-out = []
-for el in elements:
-if el.get("status") != "OK":
-out.append({"distance_m": None})
-else:
-out.append({"distance_m": float(el["distance"]["value"])})
-return out
-
-def normalize_place_name(name: str) -> str:
-n = (name or "").strip()
-n = re.sub(r"\bCentral Station\b", "Hauptbahnhof", n, flags=re.I)
-n = re.sub(r"\bMain Station\b", "Hauptbahnhof", n, flags=re.I)
-return n
-
-def label_from_types(types: List[str], fallback: str) -> str:
-tset = set(types or [])
-if "lodging" in tset:
-return "Hotel"
-if "train_station" in tset or "transit_station" in tset:
-return "Bahnhof"
-if "airport" in tset:
-return "Flughafen"
-if "supermarket" in tset or "grocery_or_supermarket" in tset:
-return "Supermarkt"
-if "convention_center" in tset:
-return "Messe"
-return fallback
-
-def pick_pois_for_macro(lat: float, lng: float) -> List[Dict]:
-candidates = []
-candidates += [{"fallback_label": "Bahnhof", "p": p} for p in places_nearby(lat, lng, "train_station", 30000, 3)]
-candidates += [{"fallback_label": "Flughafen", "p": p} for p in places_nearby(lat, lng, "airport", 90000, 3)]
-candidates += [{"fallback_label": "Messe", "p": p} for p in places_nearby(lat, lng, "convention_center", 90000, 3)]
-uniq, seen = [], set()
-for c in candidates:
-name = (c["p"].get("name") or "").strip().lower()
-if not name or name in seen:
-continue
-seen.add(name)
-uniq.append(c)
-dests = [(c["p"]["lat"], c["p"]["lng"]) for c in uniq if c["p"].get("lat") and c["p"].get("lng")]
-dists = distance_matrix(lat, lng, dests, mode="driving")
-enriched = []
-for i, c in enumerate(uniq):
-p = c["p"]
-label = label_from_types(p.get("types", []), c["fallback_label"])
-enriched.append(
-{"label": label, "name": normalize_place_name(p.get("name")), "lat": p.get("lat"), "lng": p.get("lng"),
-"distance_m": dists[i]["distance_m"] if i < len(dists) else None}
-)
-enriched.sort(key=lambda x: (x["distance_m"] is None, x["distance_m"] if x["distance_m"] is not None else 10**12))
-return enriched[:6]
-
-def pick_pois_for_micro(lat: float, lng: float) -> List[Dict]:
-tr = places_nearby(lat, lng, "train_station", 7000, 4)
-su = places_nearby(lat, lng, "supermarket", 2500, 6)
-ho = places_nearby(lat, lng, "lodging", 6000, 6)
-
-def dist_list(pl, label: str, mode="walking"):
-    dests = [(p["lat"], p["lng"]) for p in pl if p.get("lat") and p.get("lng")]
-    d = distance_matrix(lat, lng, dests, mode=mode)
-    out = []
-    for i, p in enumerate(pl):
-        real_label = label_from_types(p.get("types", []), label)
-        out.append({"name": normalize_place_name(p["name"]), "lat": p.get("lat"), "lng": p.get("lng"),
-                    "distance_m": d[i]["distance_m"] if i < len(d) else None, "label": real_label})
-    out.sort(key=lambda x: (x["distance_m"] is None, x["distance_m"] if x["distance_m"] is not None else 10**12))
-    return out
-
-flat = []
-flat += dist_list(tr, "Bahnhof", "walking")
-flat += dist_list(su, "Supermarkt", "walking")
-flat += dist_list(ho, "Hotel", "driving")
-flat.sort(key=lambda x: (x["distance_m"] is None, x["distance_m"] if x["distance_m"] is not None else 10**12))
-return flat[:6]
-def mapbox_static_image(center: str, zoom: int, size="640x360", scale=2) -> BytesIO:
-if not MAPBOX_KEY:
-raise RuntimeError("Mapbox API Key fehlt.")
-zoom = int(max(0, min(22, int(zoom))))
-try:
-width, height = [int(x) for x in str(size).lower().split("x")]
-except Exception:
-width, height = 640, 360
-scale = 2 if int(scale) == 2 else 1
-suffix = "@2x" if scale == 2 else ""
-lat_str, lng_str = [x.strip() for x in center.split(",")]
-url = (
-"https://api.mapbox.com/styles/v1/mapbox/satellite-v9/static/"
-f"{float(lng_str)},{float(lat_str)},{zoom}/{width}x{height}{suffix}"
-)
-r = requests.get(url, params={"access_token": MAPBOX_KEY}, timeout=25)
-if r.status_code != 200 or not r.content:
-raise RuntimeError(f"Mapbox Static Fehler (HTTP {r.status_code}).")
-return BytesIO(r.content)
-def _make_map_placeholder_png(text: str, w: int = 1280, h: int = 720) -> BytesIO:
-img = PILImage.new("RGBA", (w, h), (236, 236, 236, 255))
-draw = ImageDraw.Draw(img)
-try:
-font = ImageFont.truetype("Arial.ttf", 42)
-except Exception:
-font = ImageFont.load_default()
-txt = (text or "").strip() or "Karte aktuell nicht verfügbar."
-words = txt.split()
-lines = []
-cur = ""
-for wd in words:
-test = (cur + " " + wd).strip()
-if len(test) > 34 and cur:
-lines.append(cur)
-cur = wd
-else:
-cur = test
-if cur:
-lines.append(cur)
-lines = lines[:4]
-total_h = 0
-sizes = []
-for ln in lines:
-bbox = draw.textbbox((0, 0), ln, font=font)
-th = bbox[3] - bbox[1]
-sizes.append((bbox, th))
-total_h += th + 14
-total_h = max(1, total_h - 14)
-y = (h - total_h) // 2
-for i, ln in enumerate(lines):
-bbox, th = sizes[i]
-tw = bbox[2] - bbox[0]
-x = (w - tw) // 2
-draw.text((x, y), ln, fill=(90, 90, 90, 255), font=font)
-y += th + 14
-out = BytesIO()
-img.save(out, format="PNG")
-out.seek(0)
-return out
-
-def _latlng_to_pixel(lat: float, lng: float, zoom: int) -> Tuple[float, float]:
-siny = math.sin(lat * math.pi / 180.0)
-siny = min(max(siny, -0.9999), 0.9999)
-scale = 256 * (2 ** zoom)
-x = (lng + 180.0) / 360.0 * scale
-y = (0.5 - math.log((1 + siny) / (1 - siny)) / (4 * math.pi)) * scale
-return x, y
-
-def overlay_markers_on_static_map(
-base_img_bytes: BytesIO,
-center_lat: float,
-center_lng: float,
-zoom: int,
-pois: List[Dict],
-show_poi_badges: bool = True,
-project_color=(224, 5, 24, 255),
-) -> BytesIO:
-base_img_bytes.seek(0)
-img = PILImage.open(base_img_bytes).convert("RGBA")
-W, H = img.size
-cx, cy = _latlng_to_pixel(center_lat, center_lng, zoom)
-tlx = cx - W / 2.0
-tly = cy - H / 2.0
-
-def world_to_img(lat, lng):
-    xw, yw = _latlng_to_pixel(lat, lng, zoom)
-    return (xw - tlx, yw - tly)
-
-draw = ImageDraw.Draw(img)
-try:
-    font = ImageFont.truetype("Arial.ttf", 26)
-except Exception:
-    font = ImageFont.load_default()
-
-RED = project_color
-
-# Standort (Zielscheibe) — immer
-px, py = world_to_img(center_lat, center_lng)
-r_outer = 18
-r_inner = 6
-draw.ellipse((px - (r_outer + 7), py - (r_outer + 7), px + (r_outer + 7), py + (r_outer + 7)), fill=(255, 255, 255, 215))
-draw.ellipse((px - r_outer, py - r_outer, px + r_outer, py + r_outer), outline=RED, width=6)
-draw.ellipse((px - r_inner, py - r_inner, px + r_inner, py + r_inner), fill=RED)
-
-if not show_poi_badges:
-    out = BytesIO()
-    img.save(out, format="PNG")
-    out.seek(0)
-    return out
-
-def draw_centered_text(x, y, text, fill, shadow=False):
-    try:
-        if shadow:
-            draw.text((x + 2, y + 2), text, fill=(0, 0, 0, 110), font=font, anchor="mm")
-        draw.text((x, y), text, fill=fill, font=font, anchor="mm")
-    except TypeError:
-        bbox = draw.textbbox((0, 0), text, font=font)
-        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
-        if shadow:
-            draw.text((x - tw / 2 + 2, y - th / 2 + 2), text, fill=(0, 0, 0, 110), font=font)
-        draw.text((x - tw / 2, y - th / 2), text, fill=fill, font=font)
-
-badge_r = 18
-for i, p in enumerate((pois or [])[:6], start=1):
-    plat, plng = p.get("lat"), p.get("lng")
-    if plat is None or plng is None:
-        continue
-    x, y = world_to_img(plat, plng)
-    draw.ellipse((x - (badge_r + 10), y - (badge_r + 10), x + (badge_r + 10), y + (badge_r + 10)), fill=(255, 255, 255, 235))
-    draw.ellipse((x - badge_r, y - badge_r, x + badge_r, y + badge_r), fill=RED)
-    draw_centered_text(x, y, str(i), fill=(255, 255, 255, 255), shadow=True)
-
-out = BytesIO()
-img.save(out, format="PNG")
-out.seek(0)
-return out
-def try_build_map_with_fallback(lat: float, lng: float, zoom: int, pois: List[Dict], show_distances: bool) -> BytesIO:
-try:
-base = mapbox_static_image(center=f"{lat},{lng}", zoom=zoom)
-return overlay_markers_on_static_map(
-base, lat, lng, zoom, pois,
-show_poi_badges=bool(show_distances),
-project_color=(224, 5, 24, 255),
-)
-except Exception as e:
-msg = str(e)
-if "Mapbox" in msg or "MAPBOX" in msg:
-msg = f"Karte aktuell nicht verfügbar. ({msg})"
-else:
-msg = f"Karte aktuell nicht verfügbar. ({msg})"
-return _make_map_placeholder_png(msg, w=1280, h=720)
-============================================================
-PPTX PRIMITIVES
-============================================================
-def _estimate_lines(text: str, chars_per_line: int) -> int:
-if not text:
-return 1
-lines = 0
-for para in text.split("\n"):
-para = para.strip()
-if not para:
-lines += 1
-continue
-lines += max(1, math.ceil(len(para) / max(1, chars_per_line)))
-return max(1, lines)
-def add_textbox(
-slide, x, y, w, h, text, size=12, bold=False, color=RGBColor(20, 20, 20),
-align=PP_ALIGN.LEFT, leading=1.10, pad=8, v_anchor=MSO_ANCHOR.TOP
-):
-tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
-tf = tb.text_frame
-tf.clear()
-tf.word_wrap = True
-tf.margin_left = Pt(pad)
-tf.margin_right = Pt(pad)
-tf.margin_top = Pt(6)
-tf.margin_bottom = Pt(6)
-tf.vertical_anchor = v_anchor
-
-p = tf.paragraphs[0]
-p.alignment = align
-p.line_spacing = leading
-
-run = p.add_run()
-run.text = text or ""
-run.font.size = Pt(size)
-run.font.bold = bold
-run.font.color.rgb = color
-return tb
-def add_text_autofit(
-slide, x, y, w, h, text, start_size=12, min_size=7.0, color=RGBColor(20, 20, 20),
-bold=False, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.TOP
-):
-size = float(start_size)
-while size >= float(min_size):
-chars_per_line = int((w * 12.0) * (11.0 / size))
-est_lines = _estimate_lines(text or "", max(10, chars_per_line))
-needed_h = est_lines * ((size / 72.0) * 1.14) + 0.20
-if needed_h <= h:
-break
-size -= 0.5
-return add_textbox(slide, x, y, w, h, text, size=size, bold=bold, color=color, align=align, v_anchor=v_anchor)
-def add_textbox_compact(
-slide, x, y, w, h, text, size=10.0, bold=False, color=RGBColor(20, 20, 20),
-align=PP_ALIGN.LEFT, leading=1.05, pad_lr=3, pad_tb=1, v_anchor=MSO_ANCHOR.MIDDLE
-):
-tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
-tf = tb.text_frame
-tf.clear()
-tf.word_wrap = True
-tf.margin_left = Pt(pad_lr)
-tf.margin_right = Pt(pad_lr)
-tf.margin_top = Pt(pad_tb)
-tf.margin_bottom = Pt(pad_tb)
-tf.vertical_anchor = v_anchor
-p = tf.paragraphs[0]
-p.alignment = align
-p.line_spacing = leading
-run = p.add_run()
-run.text = text or ""
-run.font.size = Pt(size)
-run.font.bold = bold
-run.font.color.rgb = color
-return tb
-
-def add_text_autofit_compact(
-slide, x, y, w, h, text, start_size=9.4, min_size=6.6, color=RGBColor(20, 20, 20),
-bold=False, align=PP_ALIGN.LEFT
-):
-size = float(start_size)
-while size >= float(min_size):
-chars_per_line = int((w * 12.0) * (11.0 / size))
-est_lines = _estimate_lines(text or "", max(12, chars_per_line))
-needed_h = est_lines * ((size / 72.0) * 1.12) + 0.10
-if needed_h <= h:
-break
-size -= 0.35
-return add_textbox_compact(slide, x, y, w, h, text, size=size, bold=bold, color=color, align=align)
-
-def rect(slide, x, y, w, h, fill: RGBColor, line: Optional[RGBColor] = None, lw=1.0):
-shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
-shp.fill.solid()
-shp.fill.fore_color.rgb = fill
-if line is None:
-shp.line.fill.background()
-else:
-shp.line.color.rgb = line
-shp.line.width = Pt(lw)
-return shp
-
-def set_bg(slide, color: RGBColor):
-fill = slide.background.fill
-fill.solid()
-fill.fore_color.rgb = color
-
-def add_picture(slide, img_buf: Optional[BytesIO], x, y, w, h, placeholder_text=None, placeholder_color=RGBColor(110, 110, 110)):
-if not img_buf:
-if placeholder_text:
-add_textbox(slide, x, y, w, h, placeholder_text, size=12, color=placeholder_color, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
-return None
-return slide.shapes.add_picture(img_buf, Inches(x), Inches(y), width=Inches(w), height=Inches(h))
-
-def add_logo(slide, logo_png: Optional[BytesIO], slide_w=13.333, x_override=None, y_override=None, w_override=None, h_override=None):
-if not logo_png:
-return
-logo_w = w_override if w_override else 1.60
-logo_h = h_override if h_override else 0.65
-x = x_override if x_override is not None else (slide_w - 0.55 - logo_w)
-y = y_override if y_override is not None else 0.18
-slide.shapes.add_picture(logo_png, Inches(x), Inches(y), width=Inches(logo_w), height=Inches(logo_h))
-
-def _set_shape_fill_transparency(shape, alpha: float):
-try:
-a = int(max(0.0, min(1.0, float(alpha))) * 100000)
-spPr = shape._element.spPr
-try:
-rgb = shape.fill.fore_color.rgb
-except Exception:
-rgb = None
-rgb_hex = "FFFFFF"
-if rgb is not None:
-rgb_hex = f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"
-
-    solidFill = spPr.find(qn("a:solidFill"))
-    if solidFill is None:
-        solidFill = OxmlElement("a:solidFill")
-        spPr.insert(0, solidFill)
-    srgbClr = solidFill.find(qn("a:srgbClr"))
-    if srgbClr is None:
-        srgbClr = OxmlElement("a:srgbClr")
-        solidFill.append(srgbClr)
-    srgbClr.set("val", rgb_hex)
-
-    alpha_el = srgbClr.find(qn("a:alpha"))
-    if alpha_el is None:
-        alpha_el = OxmlElement("a:alpha")
-        srgbClr.append(alpha_el)
-    alpha_el.set("val", str(100000 - a))
-except Exception:
-    pass
-def add_3d_value(
-slide, x, y, w, h, text, size=28,
-main=RGBColor(20, 20, 20), shadow=RGBColor(210, 210, 210),
-dx=0.02, dy=0.02, bold=False, align=PP_ALIGN.LEFT
-):
-add_textbox(slide, x + dx, y + dy, w, h, text, size=size, bold=bold, color=shadow, align=align, v_anchor=MSO_ANCHOR.TOP)
-add_textbox(slide, x, y, w, h, text, size=size, bold=bold, color=main, align=align, v_anchor=MSO_ANCHOR.TOP)
-============================================================
-PPTX TABLE BORDER
-============================================================
-def _set_cell_border(cell, color="C8C8C8", width="12700"):
-tc = cell._tc
-tcPr = tc.get_or_add_tcPr()
-for edge in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
-ln = tcPr.find(qn(edge))
-if ln is None:
-ln = OxmlElement(edge)
-tcPr.append(ln)
-ln.set("w", width)
-ln.set("cap", "flat")
-ln.set("cmpd", "sng")
-ln.set("algn", "ctr")
-solidFill = ln.find(qn("a:solidFill"))
-if solidFill is None:
-solidFill = OxmlElement("a:solidFill")
-ln.append(solidFill)
-srgbClr = solidFill.find(qn("a:srgbClr"))
-if srgbClr is None:
-srgbClr = OxmlElement("a:srgbClr")
-solidFill.append(srgbClr)
-srgbClr.set("val", color)
-prstDash = ln.find(qn("a:prstDash"))
-if prstDash is None:
-prstDash = OxmlElement("a:prstDash")
-ln.append(prstDash)
-prstDash.set("val", "solid")
-def add_table(
-slide, x, y, w, h, rows: List[List[str]],
-header_fill=TABLE_GREY, header_text=RGBColor(255, 255, 255),
-zebra_a=RGBColor(255, 255, 255), zebra_b=RGBColor(248, 248, 248),
-text_color=RGBColor(20, 20, 20), border_hex="D0D0D0"
-):
-n_rows = len(rows)
-n_cols = max(len(r) for r in rows)
-tbl = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(h)).table
-
-# Spaltenbreiten (bankfähig, ohne Umbrüche)
-props = [0.20, 0.09, 0.09, 0.10, 0.09, 0.07, 0.11, 0.10, 0.08, 0.07]
-for i in range(n_cols):
-    p = props[i] if i < len(props) else 1.0 / n_cols
-    tbl.columns[i].width = Inches(w * p)
-
-tbl.rows[0].height = Pt(18)
-for r in range(1, n_rows):
-    tbl.rows[r].height = Pt(16)
-
-for r in range(n_rows):
-    for c in range(n_cols):
-        cell = tbl.cell(r, c)
-        tf = cell.text_frame
-        tf.clear()
-        tf.word_wrap = False
-        tf.margin_left = Pt(4)
-        tf.margin_right = Pt(4)
-        tf.margin_top = Pt(2)
-        tf.margin_bottom = Pt(2)
-        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
-
-        p = tf.paragraphs[0]
-        p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.RIGHT
-        run = p.add_run()
-        run.text = str(rows[r][c]) if c < len(rows[r]) else ""
-        run.font.size = Pt(8.0 if r == 0 else 8.2)
-        is_total = (rows[r][0] == "Summe") if r < len(rows) else False
-        run.font.bold = True if (r == 0 or is_total) else False
-        run.font.color.rgb = header_text if r == 0 else text_color
-
-        cell.fill.solid()
-        cell.fill.fore_color.rgb = header_fill if r == 0 else (zebra_a if (r % 2 == 0) else zebra_b)
-        _set_cell_border(cell, color=border_hex, width="12700")
-return tbl
-============================================================
-PPTX — DISTANCE LIST
-============================================================
-def draw_poi_list_vertical(slide, x, y, w, h, pois: List[Dict], palette):
-LINEC = palette["LINE"]
-TILE = palette["TILE"]
-SOFT = palette["SOFT"]
-GREY = palette["GREY"]
-TEXT = palette["TEXT_DARK"]
-ACC = palette["ACC"]
-rect(slide, x, y, w, h, fill=SOFT, line=LINEC, lw=1)
-pad = 0.10
-inner_x, inner_y = x + pad, y + pad
-inner_w, inner_h = w - 2 * pad, h - 2 * pad
-
-items = (pois or [])[:6]
-if not items:
-    rect(slide, inner_x, inner_y, inner_w, inner_h, fill=TILE, line=LINEC, lw=1)
-    add_textbox_compact(slide, inner_x, inner_y, inner_w, inner_h,
-                        "Keine Standorte gefunden",
-                        size=10.0, color=GREY, align=PP_ALIGN.CENTER)
-    return
-
-gapy = 0.06
-n = len(items)
-row_h = (inner_h - gapy * (n - 1)) / n
-if row_h < 0.58 and n > 1:
-    gapy = 0.04
-    row_h = (inner_h - gapy * (n - 1)) / n
-
-dist_col_w = min(1.10, inner_w * 0.36)
-bar_w = 0.12
-name_col_w = inner_w - dist_col_w - bar_w - 0.03
-
-for idx, p in enumerate(items):
-    i = idx + 1
-    cy = inner_y + idx * (row_h + gapy)
-    rect(slide, inner_x, cy, inner_w, row_h, fill=TILE, line=LINEC, lw=1)
-    rect(slide, inner_x, cy, bar_w, row_h, fill=ACC, line=ACC, lw=0)
-    add_textbox_compact(slide, inner_x, cy, bar_w, row_h, str(i), size=8.6, bold=True, color=RGBColor(255, 255, 255),
-                        align=PP_ALIGN.CENTER, leading=1.0, pad_lr=0, pad_tb=0, v_anchor=MSO_ANCHOR.MIDDLE)
-
-    name = ellipsize((p.get("name") or "").strip() or "—", 44)
-    label = ellipsize((p.get("label") or "").strip(), 32)
-    d = dist_fmt(p.get("distance_m"))
-
-    top_h = row_h * 0.60
-    bot_h = row_h - top_h
-
-    add_text_autofit_compact(slide, inner_x + bar_w + 0.03, cy + 0.01, name_col_w - 0.11, top_h - 0.02,
-                             f"{i}. {name}", start_size=9.0, min_size=6.8, color=TEXT, bold=True, align=PP_ALIGN.LEFT)
-    add_text_autofit_compact(slide, inner_x + bar_w + 0.03 + name_col_w, cy + 0.01, dist_col_w - 0.12, top_h - 0.02,
-                             d, start_size=8.8, min_size=6.8, color=TEXT, bold=False, align=PP_ALIGN.RIGHT)
-    add_text_autofit_compact(slide, inner_x + bar_w + 0.03, cy + top_h, inner_w - (bar_w + 0.08), bot_h,
-                             label, start_size=7.9, min_size=6.5, color=GREY, bold=False, align=PP_ALIGN.LEFT)
-============================================================
-UI: small logo
-============================================================
-def get_logo_path_ui() -> Optional[str]:
-for ext in ("png", "jpg", "jpeg"):
-p = os.path.join(ASSETS_DIR, f"logo.{ext}")
-if os.path.exists(p):
-return p
-return None
-============================================================
-Step navigation
-============================================================
-if "step" not in st.session_state:
-st.session_state.step = 1
-def set_step(n: int):
-st.session_state.step = int(n)
-
-def step_label(step_id: int) -> str:
-labels = {
-1: "Adresse",
-2: "Tabelle",
-3: "Bilder",
-4: "Export",
-}
-return labels.get(step_id, f"Schritt {step_id}")
-
-def render_stepper(active: int):
-chips = []
-for i in range(1, 5):
-cls = "step-chip active" if i == active else "step-chip"
-chips.append(f"<span class='{cls}'>Schritt {i} · {step_label(i)}</span>")
-st.markdown("<div class='cos-stepper'>" + "".join(chips) + "</div>", unsafe_allow_html=True)
-
-============================================================
-Fixed company data
-============================================================
-company_name = "Cosimo Investment Group GmbH"
-company_street = "Stapeltor 8"
-company_zip_city = "47051 Duisburg"
-company_phone = "T +49 203 92960-0"
-company_web = "www.cosimo-group.de"
-company_email = "info@cosimo-group.de"
-company_register = "Amtsgericht Duisburg · HRB 7035"
-============================================================
-Header shell
-============================================================
-logo_path_ui = get_logo_path_ui()
-st.markdown('<div class="cos-shell">', unsafe_allow_html=True)
-hL, hR = st.columns([1.55, 0.45], gap="large")
-with hL:
-st.markdown('<div class="cos-header">', unsafe_allow_html=True)
-st.markdown(
-"""
-<div>
-<div class="cos-title">Cosimo Exposé Studio</div>
-<div class="cos-sub">Enterprise-Exposé · Strukturierter Wizard · Export als PPTX</div>
-</div>
-""",
-unsafe_allow_html=True,
-)
-st.markdown("</div>", unsafe_allow_html=True)
-render_stepper(st.session_state.step)
-
-with hR:
-if logo_path_ui:
-st.image(logo_path_ui, width=120)
-
-nav = st.columns(4, gap="small")
-with nav[0]:
-if st.button("1 · Adresse", use_container_width=True):
-set_step(1)
-with nav[1]:
-if st.button("2 · Tabelle", use_container_width=True):
-set_step(2)
-with nav[2]:
-if st.button("3 · Bilder", use_container_width=True):
-set_step(3)
-with nav[3]:
-if st.button("4 · Export", use_container_width=True):
-set_step(4)
-
-st.markdown("<div class='cos-divider'></div>", unsafe_allow_html=True)
-
-============================================================
-Session init helper
-============================================================
-def ss_init(key, value):
-if key not in st.session_state:
-st.session_state[key] = value
-def card_start(title: str, desc: str = ""):
-st.markdown("<div class='cos-card'>", unsafe_allow_html=True)
-st.markdown(f"<div class='cos-card-title'>{title}</div>", unsafe_allow_html=True)
-if desc:
-st.markdown(f"<div class='cos-card-desc'>{desc}</div>", unsafe_allow_html=True)
-
-def card_end():
-st.markdown("</div>", unsafe_allow_html=True)
-
-============================================================
-Step 1 — Adresse & Basis + Karten-Zoom + Marker-Schalter
-(Hausnummerfeld entfernt -> Straße inkl. Hausnummer)
-============================================================
-ss_init("expose_type", "Bank")
-ss_init("street_full", "Babelsberger Straße 30/32")
-ss_init("city", "Potsdam")
-ss_init("district", "Stadtmitte")
-ss_init("projektart", "Neubau – Mixed Use")
-ss_init("macro_zoom", 9)
-ss_init("micro_zoom", 17)
-ss_init("macro_show_markers", True)
-ss_init("micro_show_markers", True)
-
-if st.session_state.step == 1:
-card_start("1) Adresse & Basis", "Zentrale Projektdaten für die Titelseiten und Karten.")
-topA, topB = st.columns([1, 1], gap="large")
-with topA:
-st.session_state.expose_type = st.selectbox("Exposé-Typ", ["Intern", "Bank"], index=0 if st.session_state.expose_type == "Intern" else 1)
-with topB:
-st.markdown("<div class='small-muted'> </div>", unsafe_allow_html=True)
-
-a1, a3, a4 = st.columns([1.55, 1.0, 1.0], gap="large")
-with a1:
-    st.session_state.street_full = st.text_input("Straße inkl. Hausnummer", value=st.session_state.street_full)
-with a3:
-    st.session_state.city = st.text_input("Stadt", value=st.session_state.city)
-with a4:
-    st.session_state.district = st.text_input("Stadtteil/Bezirk", value=st.session_state.district)
-
-st.session_state.projektart = st.text_input("Projektart (Titel)", value=st.session_state.projektart)
-card_end()
-
-card_start("Karten-Einstellung", "Zoom + optionale Distanzpunkte. Die Zielscheibe (Standort) wird immer angezeigt.")
-z1, z2 = st.columns([1, 1], gap="large")
-with z1:
-    st.session_state.macro_zoom = st.slider("Makrolage: Zoom (weiter weg = kleinere Zahl)", min_value=4, max_value=16, value=int(st.session_state.macro_zoom))
-with z2:
-    st.session_state.micro_zoom = st.slider("Mikrolage: Zoom (näher dran = größere Zahl)", min_value=14, max_value=20, value=int(st.session_state.micro_zoom))
-
-c1, c2 = st.columns([1, 1], gap="large")
-with c1:
-    st.session_state.macro_show_markers = st.checkbox("Makrolage: Distanzen anzeigen (1–6)", value=bool(st.session_state.macro_show_markers))
-with c2:
-    st.session_state.micro_show_markers = st.checkbox("Mikrolage: Distanzen anzeigen (1–6)", value=bool(st.session_state.micro_show_markers))
-card_end()
-
-card_start("Karten-Vorschau", "Vorschau entspricht der PowerPoint (Hybrid-Karte).")
-
-try:
-    lat, lng, _ = geocode(full_address_for_maps(st.session_state.street_full, st.session_state.city))
-    macro_pois = pick_pois_for_macro(lat, lng)
-    micro_pois = pick_pois_for_micro(lat, lng)
-
-    pL, pR = st.columns([1, 1], gap="large")
-    with pL:
-        st.markdown("<div class='small-muted'><b>Makrolage</b></div>", unsafe_allow_html=True)
-        m = try_build_map_with_fallback(lat, lng, zoom=int(st.session_state.macro_zoom), pois=macro_pois, show_distances=bool(st.session_state.macro_show_markers))
-        st.image(m, use_container_width=True)
-    with pR:
-        st.markdown("<div class='small-muted'><b>Mikrolage</b></div>", unsafe_allow_html=True)
-        mi = try_build_map_with_fallback(lat, lng, zoom=int(st.session_state.micro_zoom), pois=micro_pois, show_distances=bool(st.session_state.micro_show_markers))
-        st.image(mi, use_container_width=True)
-except Exception as e:
-    st.error(f"Karten-Vorschau nicht möglich: {e}")
-card_end()
-
-nav1, nav2 = st.columns([1, 1], gap="large")
-with nav2:
-    if st.button("Weiter zu Schritt 2 →", use_container_width=True):
-        set_step(2)
-============================================================
-Step 2 — Tabelle / Eckdaten (Kürzel) + BGF o.i./u.i. + GRZ/GFZ + Preview + freie Fußnote
-(Nur pro Einheit & pro m² – kein Kaufpreis)
-============================================================
-ss_init("site_area_m2", 0.0) # Grundstücksfläche
-ss_init("site_coverage_m2", 0.0) # Grundfläche (überbaute Fläche)
-ss_init("gross_floor_area_m2", 0.0) # Geschossfläche (für GFZ)
-ss_init("free_footnote", "") # frei editierbar
-Nutzungen: erst auswählen, dann Eingaben anzeigen
-UNIT_PRESETS = [
-{"id": "WE", "code": "WE", "label": "Wohnen"},
-{"id": "GE", "code": "GE", "label": "Gewerbe"},
-{"id": "Zi", "code": "Zi", "label": "Zimmer"},
-{"id": "EH", "code": "EH", "label": "Einheiten"},
-{"id": "APP", "code": "APP", "label": "Apartments"},
-{"id": "ST_oi", "code": "ST", "label": "Stellplätze o.i."},
-{"id": "ST_ui", "code": "ST", "label": "Stellplätze u.i."},
-{"id": "GA", "code": "GA", "label": "Garagen"},
-]
-ss_init("active_units", ["WE", "GE", "ST_oi"])
-
-DEFAULT_UNIT_VALUES = {
-"WE": {
-"bgf_oi": 3100.0,
-"bgf_ui": 120.0,
-"nf": 2600.0,
-"qty": 48,
-"bill": "pro_m2",
-"rate": 15.5,
-"marker": "",
-},
-"GE": {
-"bgf_oi": 1350.0,
-"bgf_ui": 90.0,
-"nf": 1100.0,
-"qty": 5,
-"bill": "pro_m2",
-"rate": 18.0,
-"marker": "",
-},
-"ST_oi": {
-"bgf_oi": 140.0,
-"bgf_ui": 0.0,
-"nf": 0.0,
-"qty": 40,
-"bill": "pro_einheit",
-"rate": 65.0,
-"marker": "",
-},
-}
-ss_init(
-"unit_data",
-{
-u["id"]: {
-"code": u["code"],
-"label": u["label"],
-"bgf_oi": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("bgf_oi", 0.0),
-"bgf_ui": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("bgf_ui", 0.0),
-"nf": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("nf", 0.0),
-"qty": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("qty", 0),
-"bill": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("bill", "pro_einheit" if u["id"] != "GE" else "pro_m2"),
-"rate": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("rate", 0.0),
-"marker": DEFAULT_UNIT_VALUES.get(u["id"], {}).get("marker", ""),
-}
-for u in UNIT_PRESETS
-},
-)
-
-BILLING = {
-"pro_einheit": "NM pro Einheit/Monat (€)",
-"pro_m2": "NM pro m²/Monat (€)",
-}
-
-def compute_row(row: dict) -> dict:
-code = (row.get("code") or "").strip()
-label = (row.get("label") or "").strip()
-bgf_oi = float(row.get("bgf_oi") or 0.0)
-bgf_ui = float(row.get("bgf_ui") or 0.0)
-nf = float(row.get("nf") or 0.0)
-qty = int(row.get("qty") or 0)
-bill = row.get("bill") or "pro_einheit"
-rate = float(row.get("rate") or 0.0)
-marker = (row.get("marker") or "").strip()
-
-bgf_total = bgf_oi + bgf_ui
-
-# Monatsnetto
-if bill == "pro_m2":
-    nm_month = nf * rate if nf and rate else 0.0
-    nm_unit = (nm_month / qty) if qty else 0.0
-    nm_m2 = rate
-else:  # pro_einheit
-    nm_month = qty * rate if qty and rate else 0.0
-    nm_unit = rate
-    nm_m2 = (nm_month / nf) if nf else 0.0
-
-nme_pa = nm_month * 12.0
-
-return {
-    "code": code, "label": label, "marker": marker,
-    "bgf_oi": bgf_oi, "bgf_ui": bgf_ui, "bgf_total": bgf_total,
-    "nf": nf, "qty": qty, "bill": bill, "rate": rate,
-    "nm_month": nm_month, "nm_unit": nm_unit, "nm_m2": nm_m2, "nme_pa": nme_pa
-}
-def build_table_rows_kurzeln() -> Tuple[List[List[str]], Dict[str, float]]:
-header = [
-"Kürzel / Nutzung",
-"BGF o.i. (m²)",
-"BGF u.i. (m²)",
-"BGF ges. (m²)",
-"NF (m²)",
-"Anzahl",
-"NM / Monat",
-"NM / Einheit",
-"NM / m²",
-"NME p.a."
-]
-active_rows = []
-for unit_id in st.session_state.active_units:
-    row = st.session_state.unit_data.get(unit_id)
-    if row:
-        active_rows.append(row)
-computed = [compute_row(r) for r in active_rows]
-
-sum_bgf_oi = sum(x["bgf_oi"] for x in computed)
-sum_bgf_ui = sum(x["bgf_ui"] for x in computed)
-sum_bgf = sum(x["bgf_total"] for x in computed)
-sum_nf = sum(x["nf"] for x in computed)
-sum_nm_month = sum(x["nm_month"] for x in computed)
-sum_nme = sum(x["nme_pa"] for x in computed)
-
-rows = [header]
-for x in computed:
-    name = f"{x['code']} – {x['label']}{x['marker']}"
-    rows.append([
-        name,
-        area(x["bgf_oi"], 0) if x["bgf_oi"] else "—",
-        area(x["bgf_ui"], 0) if x["bgf_ui"] else "—",
-        area(x["bgf_total"], 0) if x["bgf_total"] else "—",
-        area(x["nf"], 0) if x["nf"] else "—",
-        str(x["qty"]) if x["qty"] else "—",
-        euro(x["nm_month"], 0) if x["nm_month"] else "—",
-        euro(x["nm_unit"], 0) if x["nm_unit"] else "—",
-        euro(x["nm_m2"], 2) if x["nm_m2"] else "—",
-        euro(x["nme_pa"], 0) if x["nme_pa"] else "—",
-    ])
-
-nm_m2_total = (sum_nm_month / sum_nf) if sum_nf else 0.0
-rows.append([
-    "Summe",
-    area(sum_bgf_oi, 0) if sum_bgf_oi else "—",
-    area(sum_bgf_ui, 0) if sum_bgf_ui else "—",
-    area(sum_bgf, 0) if sum_bgf else "—",
-    area(sum_nf, 0) if sum_nf else "—",
-    "",
-    euro(sum_nm_month, 0) if sum_nm_month else "—",
-    "",
-    euro(nm_m2_total, 2) if nm_m2_total else "—",
-    euro(sum_nme, 0) if sum_nme else "—",
-])
-
-totals = {
-    "sum_bgf_oi": float(sum_bgf_oi),
-    "sum_bgf_ui": float(sum_bgf_ui),
-    "sum_bgf": float(sum_bgf),
-    "sum_nf": float(sum_nf),
-    "sum_nm_month": float(sum_nm_month),
-    "sum_nme": float(sum_nme),
-}
-return rows, totals
-def ratio_str(v: float) -> str:
-if v <= 0:
-return "—"
-return f"{v:.2f}".replace(".", ",")
-if st.session_state.step == 2:
-card_start("2) Tabelle / Eckdaten (Kürzel)", "Einheiten auswählen und nur die relevanten Eingaben anzeigen.")
-st.markdown("<div class='small-muted'>WE / GE / Zi / EH / ST (o.i./u.i.) / GA / APP frei kombinierbar. BGF getrennt nach o.i. / u.i. möglich.</div>", unsafe_allow_html=True)
-card_end()
-
-card_start("Grundstück / Kennzahlen", "Basiswerte für GRZ/GFZ und Grundstücksangaben.")
-g1, g2, g3 = st.columns(3, gap="large")
-with g1:
-    st.session_state.site_area_m2 = st.number_input("Grundstücksfläche (m²)", 0.0, value=float(st.session_state.site_area_m2))
-with g2:
-    st.session_state.site_coverage_m2 = st.number_input("Grundfläche / überbaute Fläche (m²)", 0.0, value=float(st.session_state.site_coverage_m2))
-with g3:
-    st.session_state.gross_floor_area_m2 = st.number_input("Geschossfläche (m²)", 0.0, value=float(st.session_state.gross_floor_area_m2))
-
-grz = safe_div(st.session_state.site_coverage_m2, st.session_state.site_area_m2) if st.session_state.site_area_m2 else 0.0
-gfz = safe_div(st.session_state.gross_floor_area_m2, st.session_state.site_area_m2) if st.session_state.site_area_m2 else 0.0
-
-k1, k2, k3 = st.columns(3, gap="large")
-with k1:
-    st.metric("GRZ", ratio_str(grz))
-with k2:
-    st.metric("GFZ", ratio_str(gfz))
-with k3:
-    st.metric("Grundstück", area(st.session_state.site_area_m2, 0) if st.session_state.site_area_m2 else "—")
-card_end()
-
-card_start("Einheiten auswählen", "Bitte zuerst die benötigten Einheiten aktivieren. Nur aktivierte Einheiten werden angezeigt und berechnet.")
-selected = []
-cols = st.columns(4, gap="small")
-for idx, unit in enumerate(UNIT_PRESETS):
-    with cols[idx % 4]:
-        is_checked = unit["id"] in st.session_state.active_units
-        checked = st.checkbox(f"{unit['code']} – {unit['label']}", value=is_checked, key=f"sel_{unit['id']}")
-        if checked:
-            selected.append(unit["id"])
-st.session_state.active_units = selected
-card_end()
-
-card_start("Eingaben je Einheit", "Parameter je Nutzung. Nur aktive Einheiten werden angezeigt.")
-if not st.session_state.active_units:
-    st.markdown("<div class='small-muted'>Bitte mindestens eine Einheit auswählen.</div>", unsafe_allow_html=True)
-else:
-    for unit_id in st.session_state.active_units:
-        row = st.session_state.unit_data.get(unit_id, {})
-        ss_init(f"bgfoi_{unit_id}", float(row.get("bgf_oi", 0.0)))
-        ss_init(f"bgfui_{unit_id}", float(row.get("bgf_ui", 0.0)))
-        ss_init(f"nf_{unit_id}", float(row.get("nf", 0.0)))
-        ss_init(f"qty_{unit_id}", int(row.get("qty", 0)))
-        ss_init(f"bill_{unit_id}", row.get("bill", "pro_einheit"))
-        ss_init(f"rate_{unit_id}", float(row.get("rate", 0.0)))
-        ss_init(f"marker_{unit_id}", row.get("marker", ""))
-        st.markdown(f"<div class='small-muted'><b>{row.get('code','')} – {row.get('label','')}</b></div>", unsafe_allow_html=True)
-
-        d1, d2, d3, d4 = st.columns([1, 1, 1, 1], gap="large")
-        with d1:
-            row["bgf_oi"] = st.number_input("BGF o.i. (m²)", 0.0, key=f"bgfoi_{unit_id}")
-        with d2:
-            row["bgf_ui"] = st.number_input("BGF u.i. (m²)", 0.0, key=f"bgfui_{unit_id}")
-        with d3:
-            row["nf"] = st.number_input("NF (m²)", 0.0, key=f"nf_{unit_id}")
-        with d4:
-            row["qty"] = st.number_input("Anzahl", 0, key=f"qty_{unit_id}")
-
-        e1, e2, e3 = st.columns([1, 1, 1], gap="large")
-        with e1:
-            row["bill"] = st.selectbox(
-                "Abrechnung",
-                list(BILLING.keys()),
-                format_func=lambda k: BILLING[k],
-                key=f"bill_{unit_id}",
-            )
-        with e2:
-            row["rate"] = st.number_input(BILLING.get(row["bill"], "Ansatz"), 0.0, key=f"rate_{unit_id}")
-        with e3:
-            row["marker"] = st.text_input("Marker (optional, z.B. * / **)", key=f"marker_{unit_id}")
-
-        st.session_state.unit_data[unit_id] = row
-        st.markdown("<div class='cos-divider'></div>", unsafe_allow_html=True)
-card_end()
-
-card_start("Preview: Tabelle / Rechnung", "Nur aktivierte Einheiten werden berücksichtigt.")
-rows, totals = build_table_rows_kurzeln()
-
-kk1, kk2, kk3, kk4 = st.columns(4, gap="large")
-with kk1:
-    st.metric("BGF gesamt", area(totals["sum_bgf"], 0) if totals["sum_bgf"] else "—")
-with kk2:
-    st.metric("NF gesamt", area(totals["sum_nf"], 0) if totals["sum_nf"] else "—")
-with kk3:
-    st.metric("NM / Monat", euro(totals["sum_nm_month"], 0) if totals["sum_nm_month"] else "—")
-with kk4:
-    st.metric("NME p.a.", euro(totals["sum_nme"], 0) if totals["sum_nme"] else "—")
-
-header = rows[0]
-body = rows[1:]
-table_as_dicts = [dict(zip(header, r + [""] * (len(header) - len(r)))) for r in body]
-st.dataframe(table_as_dicts, use_container_width=True, hide_index=True)
-card_end()
-
-card_start("Freie Fußnote", "Optionaler Zusatz für die Tabelle.")
-st.session_state.free_footnote = st.text_area("Fußnote(n) (frei)", value=st.session_state.free_footnote, height=90)
-card_end()
-
-nav1, nav2 = st.columns([1, 1], gap="large")
-with nav1:
-    if st.button("← Zurück zu Schritt 1", use_container_width=True):
-        set_step(1)
-with nav2:
-    if st.button("Weiter zu Schritt 3 →", use_container_width=True):
-        set_step(3)
-============================================================
-Step 3 — Uploads + Titel-Auswahl
-============================================================
-def uniq_by_content(upload_list):
-seen = set()
-out = []
-for u in upload_list or []:
-try:
-key = (getattr(u, "name", ""), getattr(u, "size", None))
-except Exception:
-key = (id(u), None)
-if key in seen:
-continue
-seen.add(key)
-out.append(u)
-return out
-def show_filenames(files, title: str):
-files = [f for f in (files or []) if f]
-if not files:
-st.markdown(f"<div class='small-muted'>{title}: —</div>", unsafe_allow_html=True)
-return
-names = [getattr(f, "name", "Datei") for f in files]
-st.markdown(f"<div class='small-muted'><b>{title}:</b> " + " · ".join([f"{n}" for n in names]) + "</div>", unsafe_allow_html=True)
-
-ss_init("deckbild", None)
-ss_init("visu_imgs", [])
-ss_init("flurkarte", None)
-ss_init("bauten_imgs", [])
-ss_init("floorplans", [])
-ss_init("gallery_title_choice", "Bilder aktueller Bautenstand")
-ss_init("bautenstand_text", "Aktueller Bautenstand")
-
-TITLE_CHOICES = [
-"Bilder aktueller Bautenstand",
-"Aktuelle Objektbilder (Bestand)",
-"Bestandsbilder – Zustand bei Ankauf",
-"Modernisierung – aktueller Stand",
-"Kernsanierung – aktueller Stand",
-"Projektstatus / Dokumentation",
-]
-
-if st.session_state.step == 3:
-card_start("3) Bilder & Medien", "Uploads werden nicht als Vorschau angezeigt – nur Dateinamen.")
-
-st.session_state.gallery_title_choice = st.selectbox(
-    "Titel für diese Bildstrecke (Bautenstand/Objektbilder)",
-    TITLE_CHOICES,
-    index=TITLE_CHOICES.index(st.session_state.gallery_title_choice) if st.session_state.gallery_title_choice in TITLE_CHOICES else 0,
-)
-st.session_state.bautenstand_text = st.text_input("Bautenstand (frei editierbar)", value=st.session_state.bautenstand_text)
-card_end()
-
-card_start("Uploads", "Dateien für Exposé und Visualisierungen.")
-upA, upB = st.columns([1.05, 1.0], gap="large")
-with upA:
-    deckbild = st.file_uploader("Deckblatt-Bild", ["png", "jpg", "jpeg"], key="deck")
-    visu_imgs = st.file_uploader(
-        "Visualisierungen (mehrere) – automatische Verteilung",
-        ["png", "jpg", "jpeg"],
-        accept_multiple_files=True,
-        key="visus",
-    )
-    flurkarte = st.file_uploader("Flurkarte (optional)", ["png", "jpg", "jpeg"], key="flur")
-
-    show_filenames([deckbild] if deckbild else [], "Deckblatt")
-    show_filenames(visu_imgs or [], "Visualisierungen")
-    show_filenames([flurkarte] if flurkarte else [], "Flurkarte")
-
-with upB:
-    bauten_imgs = st.file_uploader(
-        "Bilder (Bautenstand/Objekt) – bis 8 pro Folie",
-        ["png", "jpg", "jpeg"],
-        accept_multiple_files=True,
-        key="bau",
-    )
-    floorplans = st.file_uploader(
-        "Grundrisse (mehrere) – pro Folie 1",
-        ["png", "jpg", "jpeg"],
-        accept_multiple_files=True,
-        key="fp",
-    )
-    show_filenames(bauten_imgs or [], "Bilderstrecke")
-    show_filenames(floorplans or [], "Grundrisse")
-card_end()
-
-st.session_state.deckbild = deckbild
-st.session_state.visu_imgs = visu_imgs or []
-st.session_state.flurkarte = flurkarte
-st.session_state.bauten_imgs = bauten_imgs or []
-st.session_state.floorplans = floorplans or []
-
-nav1, nav2 = st.columns([1, 1], gap="large")
-with nav1:
-    if st.button("← Zurück zu Schritt 2", use_container_width=True):
-        set_step(2)
-with nav2:
-    if st.button("Weiter zu Schritt 4 →", use_container_width=True):
-        set_step(4)
-============================================================
-PPTX BUILD — HELPERS
-============================================================
-def build_company_lines_for_businesscard(managing_director: str) -> List[str]:
-lines = []
-if company_name:
-lines.append(company_name)
-if company_street:
-lines.append(company_street)
-if company_zip_city:
-lines.append(company_zip_city)
-if company_phone:
-lines.append(company_phone)
-if company_email:
-lines.append(company_email)
-if company_web:
-lines.append(company_web)
-if managing_director:
-lines.append(managing_director)
-return lines[:9]
-def build_project_description_text_kurzeln() -> str:
-rows, totals = build_table_rows_kurzeln()
-grz = safe_div(float(st.session_state.site_coverage_m2 or 0.0), float(st.session_state.site_area_m2 or 0.0)) if float(st.session_state.site_area_m2 or 0.0) else 0.0
-gfz = safe_div(float(st.session_state.gross_floor_area_m2 or 0.0), float(st.session_state.site_area_m2 or 0.0)) if float(st.session_state.site_area_m2 or 0.0) else 0.0
-
-facts = {
-    "Adresse": f"{st.session_state.street_full}, {st.session_state.city} ({st.session_state.district})",
-    "Projektart": st.session_state.projektart,
-    "BGF gesamt (m²)": float(totals["sum_bgf"] or 0.0),
-    "NF gesamt (m²)": float(totals["sum_nf"] or 0.0),
-    "NM / Monat (€)": float(totals["sum_nm_month"] or 0.0),
-    "NME p.a. (€)": float(totals["sum_nme"] or 0.0),
-    "Grundstück (m²)": float(st.session_state.site_area_m2 or 0.0),
-    "GRZ": float(grz),
-    "GFZ": float(gfz),
-    "Positionen": rows[1:-1],
-}
-
-prompt = (
-    "Schreibe einen professionellen, bankfähigen Fließtext (1 Absatz, 95–130 Wörter) "
-    "für die Exposé-Seite „Vorhabensbeschreibung / Eckdaten“. "
-    "Nutze ausschließlich die Daten. Keine Bulletpoints, keine Sternchen. Erfinde nichts.\n\n"
-    f"Daten:\n{facts}\n\n"
-    "Hinweis: Wenn Werte 0/leer sind, formuliere neutral ohne Zahlen."
-)
-return sanitize_ai(ai_text(prompt), max_chars=950)
-def build_company_about_text_extra(expose_type: str, managing_director: str) -> str:
-facts = {
-"Unternehmen": company_name,
-"Sitz": company_zip_city,
-"Register": company_register,
-"Geschäftsführer": managing_director,
-"Website": company_web,
-"Exposé-Typ": expose_type,
-}
-prompt = (
-"Schreibe einen kurzen, bankfähigen Zusatzabsatz (max. 70–90 Wörter) "
-"zur Unternehmensbeschreibung. Keine Bulletpoints. Keine erfundenen Zahlen. "
-"Neutral, seriös, passend für ein Immobilien-Exposé.\n\n"
-f"Daten:\n{facts}"
-)
-return sanitize_ai(ai_text(prompt), max_chars=900)
-============================================================
-PPTX BUILD
-============================================================
-def build_pptx() -> Tuple[BytesIO, str]:
-prs = Presentation()
-prs.slide_width = Inches(13.333)
-prs.slide_height = Inches(7.5)
-W, H = 13.333, 7.5
-BG = PALETTE["BG"]
-HEADBG = PALETTE["HEADER_BG"]
-LINEC = PALETTE["LINE"]
-ACC = PALETTE["ACC"]
-GREY = PALETTE["GREY"]
-SOFT = PALETTE["SOFT"]
-TEXT = PALETTE["TEXT_DARK"]
-TILE = PALETTE["TILE"]
-
-logo_png = build_logo_png()
-bg_png = to_png_bytes_from_path(os.path.join(ASSETS_DIR, "background.png"), remove_white=False)
-
-nowb = datetime.now(ZoneInfo("Europe/Berlin"))
-stand_val = nowb.strftime("%d.%m.%Y")
-
-TOP_H = 1.05
-
-# ✅ Einheitliche Ränder (links/rechts/oben/unten konsistent)
-M = 0.35
-CONTENT_X = M
-RIGHT_MARGIN = M
-CONTENT_W = W - CONTENT_X - RIGHT_MARGIN
-
-def header2(slide, title_txt: str, subtitle_txt: str = ""):
-    if bg_png:
-        bg_png.seek(0)
-        slide.shapes.add_picture(bg_png, Inches(0), Inches(0), width=Inches(W), height=Inches(H))
-    else:
-        set_bg(slide, BG)
-    rect(slide, 0, TOP_H - 0.06, W, 0.06, fill=ACC, line=ACC, lw=0)
-
-    add_textbox(slide, CONTENT_X, 0.18, 9.10, 0.52, title_txt, size=21.0, bold=True, color=TEXT)
-    if subtitle_txt:
-        add_textbox(slide, CONTENT_X, 0.70, 9.10, 0.30, subtitle_txt, size=11.0, color=GREY)
-
-    add_logo(slide, logo_png, slide_w=W, x_override=W - RIGHT_MARGIN - 2.00, y_override=0.22, w_override=2.00, h_override=0.70)
-
-def kpi_row_1x4(slide, tiles: List[Tuple[str, str]], x0, y0, w, h):
-    gapx = 0.20
-    cell_w = (w - gapx * 3) / 4
     for i in range(4):
-        x = x0 + i * (cell_w + gapx)
-        rect(slide, x, y0, cell_w, h, fill=TILE, line=LINEC, lw=1)
-        rect(slide, x, y0, 0.08, h, fill=ACC, line=ACC, lw=0)
-        label, value = tiles[i] if i < len(tiles) else ("", "—")
-        add_textbox(slide, x + 0.18, y0 + 0.14, cell_w - 0.30, 0.30, label, size=10.6, color=GREY, bold=True, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE)
-        add_3d_value(slide, x + 0.18, y0 + 0.42, cell_w - 0.30, h - 0.55, value, size=24, main=TEXT, shadow=RGBColor(220, 220, 220), dx=0.02, dy=0.02, bold=False, align=PP_ALIGN.LEFT)
-
-def company_businesscard_overlay(slide, x, y, w, h, lines: List[str], show_title: bool = True):
-    card = rect(slide, x, y, w, h, fill=TILE, line=LINEC, lw=1)
-    _set_shape_fill_transparency(card, alpha=0.12)
-    rect(slide, x, y, 0.08, h, fill=ACC, line=ACC, lw=0)
-
-    if show_title:
-        add_textbox(slide, x + 0.16, y + 0.14, w - 0.26, 0.28, "Unternehmen", size=11.0, bold=True, color=TEXT)
-        add_text_autofit(slide, x + 0.16, y + 0.44, w - 0.26, h - 0.56, "\n".join(lines), start_size=11.0, min_size=8.2, color=TEXT, align=PP_ALIGN.LEFT)
-    else:
-        add_text_autofit(slide, x + 0.16, y + 0.14, w - 0.26, h - 0.26, "\n".join(lines), start_size=11.0, min_size=8.2, color=TEXT, align=PP_ALIGN.LEFT)
-
-deckbild = st.session_state.get("deckbild", None)
-visu_imgs = st.session_state.get("visu_imgs", [])
-flurkarte = st.session_state.get("flurkarte", None)
-bauten_imgs = st.session_state.get("bauten_imgs", [])
-floorplans = st.session_state.get("floorplans", [])
-
-deck_buf = image_fill_box_no_round(deckbild, 3200, 2100) if deckbild else None
-cover_h = int(3200 * ((H - TOP_H) / W))
-deck_cover_buf = image_fill_box_no_round(deckbild, 3200, cover_h) if deckbild else None
-visu_list_uploads = uniq_by_content([u for u in (visu_imgs or []) if u])
-all_visus = visu_list_uploads[:]
-
-managing_director = "Geschäftsführer: Dipl.-Ing. Oral Coskun"
-
-# ✅ Totals aus Step2
-rows_table, totals = build_table_rows_kurzeln()
-sum_bgf = float(totals["sum_bgf"] or 0.0)
-sum_nf = float(totals["sum_nf"] or 0.0)
-total_month = float(totals["sum_nm_month"] or 0.0)
-total_year = float(totals["sum_nme"] or 0.0)
-footnote_free = (st.session_state.get("free_footnote") or "").strip()
-
-# Slide 1 — Deckblatt
-s1 = prs.slides.add_slide(prs.slide_layouts[6])
-header2(s1, st.session_state.projektart, f"{st.session_state.city}")
-
-add_picture(s1, deck_cover_buf, 0, TOP_H, W, H - TOP_H,
-            placeholder_text="Kein Bild vorhanden.", placeholder_color=GREY)
-
-info_w, info_h = 5.20, 1.18
-info_x, info_y = CONTENT_X + 0.25, 5.90
-addr_box = rect(s1, info_x, info_y, info_w, info_h, fill=TILE, line=LINEC, lw=1)
-_set_shape_fill_transparency(addr_box, alpha=0.10)
-rect(s1, info_x, info_y, 0.08, info_h, fill=ACC, line=ACC, lw=0)
-
-add_textbox(s1, info_x + 0.24, info_y + 0.12, info_w - 0.34, 0.42, st.session_state.street_full, size=13.0, bold=True, color=TEXT)
-add_textbox(s1, info_x + 0.24, info_y + 0.52, info_w - 0.34, 0.30, f"{st.session_state.district} · {st.session_state.city}", size=10.8, color=GREY)
-add_textbox(s1, info_x + 0.24, info_y + 0.82, info_w - 0.34, 0.26, f"Stand: {stand_val}", size=10.2, color=GREY)
-
-company_businesscard_overlay(
-    s1,
-    CONTENT_X + CONTENT_W - 3.20, 1.45,
-    3.20, 1.85,
-    build_company_lines_for_businesscard(managing_director),
-    show_title=False,
-)
-
-# Slide 2 — Vorhabensbeschreibung / Eckdaten
-s2 = prs.slides.add_slide(prs.slide_layouts[6])
-header2(
-    s2,
-    "Vorhabensbeschreibung / Eckdaten",
-    f"{st.session_state.city} · {st.session_state.street_full}",
-)
-
-TOP_Y = 1.28
-GRID_H = 6.05
-PAD = 0.12
-GAP_X = 0.22
-GAP_Y = 0.18
-
-full_x = CONTENT_X
-full_w = CONTENT_W
-
-kpi_h = 1.28
-kpi_row_1x4(
-    s2,
-    [
-        ("BGF gesamt", area(sum_bgf, 0) if sum_bgf else "—"),
-        ("Nutzfläche", area(sum_nf, 0) if sum_nf else "—"),
-        ("NM / Monat", euro(total_month, 0) if total_month else "—"),
-        ("NME p.a.", euro(total_year, 0) if total_year else "—"),
-    ],
-    x0=full_x + PAD, y0=TOP_Y + PAD, w=full_w - 2 * PAD, h=kpi_h - 2 * PAD
-)
-
-below_y = TOP_Y + kpi_h + GAP_Y
-below_h = GRID_H - kpi_h - GAP_Y
-
-left_w = 7.15
-right_w = full_w - left_w - GAP_X
-left_x = full_x
-right_x = full_x + left_w + GAP_X
-
-rect(s2, left_x, below_y, left_w, below_h, fill=SOFT, line=LINEC, lw=1)
-rect(s2, right_x, below_y, right_w, below_h, fill=SOFT, line=LINEC, lw=1)
-
-desc_h = 1.55
-desc_x = left_x + PAD
-desc_y = below_y + PAD
-desc_w = left_w - 2 * PAD
-
-rect(s2, desc_x, desc_y, desc_w, desc_h, fill=TILE, line=LINEC, lw=1)
-
-add_textbox(s2, desc_x + 0.16, desc_y + 0.12, desc_w - 0.26, 0.28,
-            "Vorhabensbeschreibung", size=11.2, bold=True, color=TEXT, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE)
-
-desc_text = build_project_description_text_kurzeln()
-
-add_text_autofit(
-    s2, desc_x + 0.16, desc_y + 0.44, desc_w - 0.26, desc_h - 0.56,
-    desc_text, start_size=9.6, min_size=7.8, color=TEXT, align=PP_ALIGN.JUSTIFY, v_anchor=MSO_ANCHOR.TOP
-)
-
-table_x = left_x + PAD
-table_y = desc_y + desc_h + GAP_Y
-table_w = left_w - 2 * PAD
-table_h = below_h - (table_y - below_y) - PAD - 0.22
-
-rect(s2, table_x, table_y, table_w, table_h, fill=TILE, line=LINEC, lw=1)
-add_table(
-    s2,
-    x=table_x + 0.06, y=table_y + 0.06,
-    w=table_w - 0.12, h=table_h - 0.12,
-    rows=rows_table,
-    header_fill=TABLE_GREY, header_text=RGBColor(255, 255, 255),
-    zebra_a=RGBColor(255, 255, 255), zebra_b=RGBColor(248, 248, 248),
-    text_color=RGBColor(20, 20, 20), border_hex="D0D0D0"
-)
-
-if footnote_free:
-    add_textbox(s2, table_x, table_y + table_h + 0.06, table_w, 0.30,
-                footnote_free,
-                size=9.0, color=GREY, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.MIDDLE, pad=6)
-
-img_pad = PAD
-inner_rx = right_x + img_pad
-inner_ry = below_y + img_pad
-inner_rw = right_w - 2 * img_pad
-inner_rh = below_h - 2 * img_pad
-img_gap = 0.18
-each_h = (inner_rh - img_gap) / 2
-
-rect(s2, inner_rx, inner_ry, inner_rw, each_h, fill=TILE, line=LINEC, lw=1)
-add_picture(s2, deck_buf, inner_rx + 0.06, inner_ry + 0.06, inner_rw - 0.12, each_h - 0.12,
-            placeholder_text="Kein Bild vorhanden.", placeholder_color=GREY)
-
-v2 = image_fill_box_no_round(all_visus[0], 3200, 1800) if len(all_visus) >= 1 else None
-rect(s2, inner_rx, inner_ry + each_h + img_gap, inner_rw, each_h, fill=TILE, line=LINEC, lw=1)
-add_picture(s2, v2, inner_rx + 0.06, inner_ry + each_h + img_gap + 0.06, inner_rw - 0.12, each_h - 0.12,
-            placeholder_text="Kein Bild vorhanden.", placeholder_color=GREY)
-
-# Slide 3/4 — Makro / Mikro
-lat, lng, _ = geocode(full_address_for_maps(st.session_state.street_full, st.session_state.city))
-macro_pois = pick_pois_for_macro(lat, lng)
-micro_pois = pick_pois_for_micro(lat, lng)
-
-def info_left_map_right(slide, title_txt, sub_txt, zoom, pois, prompt_txt, show_distances=True):
-    header2(slide, title_txt, sub_txt)
-
-    left_w = 5.85
-    gap_x = 0.22
-    right_x = CONTENT_X + left_w + gap_x
-    right_w = CONTENT_W - left_w - gap_x
-
-    rect(slide, CONTENT_X, 1.35, left_w, 5.90, fill=SOFT, line=LINEC, lw=1)
-
-    rect(slide, CONTENT_X + 0.14, 1.53, left_w - 0.28, 2.92, fill=TILE, line=LINEC, lw=1)
-    txt = sanitize_ai(ai_text(prompt_txt), max_chars=1600)
-    add_text_autofit(slide, CONTENT_X + 0.26, 1.64, left_w - 0.52, 2.70, txt,
-                     start_size=9.6, min_size=7.0, color=TEXT, align=PP_ALIGN.JUSTIFY)
-
-    list_x = CONTENT_X + 0.14
-    list_y = 4.62
-    list_w = left_w - 0.28
-    list_h = 2.63
-
-    rect(slide, list_x, list_y, list_w, list_h, fill=TILE, line=LINEC, lw=1)
-    draw_poi_list_vertical(slide, list_x, list_y, list_w, list_h, pois, PALETTE)
-
-    rect(slide, right_x, 1.35, right_w, 5.90, fill=SOFT, line=LINEC, lw=1)
-    mp = try_build_map_with_fallback(lat, lng, zoom=zoom, pois=pois, show_distances=bool(show_distances))
-    add_picture(slide, mp, right_x + 0.10, 1.45, right_w - 0.20, 5.70)
-
-s3 = prs.slides.add_slide(prs.slide_layouts[6])
-macro_prompt = (
-    f"Erstelle einen bankentauglichen Zusatztext zur Makrolage (120–170 Wörter) "
-    f"für {st.session_state.street_full}, {st.session_state.city}. "
-    f"Fokus: Einbindung in Stadt/Region, überregionale Anbindung (Straße/Schiene), Umfeld. Keine erfundenen Zahlen."
-)
-info_left_map_right(
-    s3,
-    "Makrolage / Analyse",
-    f"{st.session_state.city} · {st.session_state.street_full}",
-    zoom=int(st.session_state.macro_zoom),
-    pois=macro_pois,
-    prompt_txt=macro_prompt,
-    show_distances=bool(st.session_state.macro_show_markers),
-)
-
-s4 = prs.slides.add_slide(prs.slide_layouts[6])
-micro_prompt = (
-    f"Erstelle einen bankentauglichen Zusatztext zur Mikrolage (120–170 Wörter) "
-    f"für {st.session_state.street_full}, {st.session_state.city} ({st.session_state.district}). "
-    f"Fokus: Nahversorgung, ÖPNV, Umfeld, Nutzungsqualität. Keine erfundenen Zahlen."
-)
-info_left_map_right(
-    s4,
-    "Mikrolage / Analyse",
-    f"{st.session_state.city} · {st.session_state.street_full}",
-    zoom=int(st.session_state.micro_zoom),
-    pois=micro_pois,
-    prompt_txt=micro_prompt,
-    show_distances=bool(st.session_state.micro_show_markers),
-)
-
-# Flurkarte
-if flurkarte:
-    s5 = prs.slides.add_slide(prs.slide_layouts[6])
-    header2(s5, "Aktuelle Flurkarte", f"{st.session_state.city} · {st.session_state.street_full}")
-    rect(s5, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
-    pic = image_fill_box_no_round(flurkarte, 3600, 2200)
-    rect(s5, CONTENT_X + 0.10, 1.45, CONTENT_W - 0.20, 5.70, fill=TILE, line=LINEC, lw=1)
-    add_picture(s5, pic, CONTENT_X + 0.16, 1.51, CONTENT_W - 0.32, 5.58)
-
-# Galleries
-def gallery_construction(title_txt: str, uploads: List):
-    if not uploads:
-        return
-    imgs = [u for u in uploads if u]
-    while imgs:
-        s = prs.slides.add_slide(prs.slide_layouts[6])
-        header2(s, title_txt, f"{st.session_state.city} · {st.session_state.projektart}")
-        rect(s, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
-
-        batch = imgs[:8]
-        imgs = imgs[8:]
-        n = len(batch)
-        x0, y0 = CONTENT_X + 0.22, 1.42
-        area_w, area_h = CONTENT_W - 0.44, 5.76
-        gapg = 0.18
-
-        if n <= 3:
-            cols, rowsN = n, 1
-        elif n == 4:
-            cols, rowsN = 2, 2
-        elif n in (5, 6):
-            cols, rowsN = 3, 2
-        else:
-            cols, rowsN = 4, 2
-
-        cell_w = (area_w - gapg * (cols - 1)) / cols
-        cell_h = (area_h - gapg * (rowsN - 1)) / rowsN
-
-        for i in range(n):
-            r = i // cols
-            c = i % cols
-            if r == rowsN - 1:
-                last_row_count = n - (cols * (rowsN - 1))
-                shift = (((cols - last_row_count) * (cell_w + gapg)) / 2.0) if last_row_count < cols else 0.0
-            else:
-                shift = 0.0
-            x = x0 + c * (cell_w + gapg) + shift
-            y = y0 + r * (cell_h + gapg)
-            rect(s, x, y, cell_w, cell_h, fill=TILE, line=LINEC, lw=1)
-            pic = image_fill_box_no_round(batch[i], int(cell_w * 1000), int(cell_h * 1000))
-            add_picture(s, pic, x + 0.06, y + 0.06, cell_w - 0.12, cell_h - 0.12)
-
-def gallery_visuals_hero(title_txt: str, deck: Optional[BytesIO], uploads: List):
-    vis = []
-    if deck:
-        vis.append(deck)
-    for u in uploads or []:
-        if u:
-            vis.append(u)
-    if not vis:
-        return
-    first_batch = True
-    remaining = vis[:]
-    while remaining:
-        sN = prs.slides.add_slide(prs.slide_layouts[6])
-        header2(sN, title_txt, f"{st.session_state.city} · {st.session_state.projektart}")
-        rect(sN, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
-
-        batch = remaining[:8]
-        remaining = remaining[8:]
-        n = len(batch)
-        x0b, y0b = CONTENT_X + 0.22, 1.42
-        area_wb, area_hb = CONTENT_W - 0.44, 5.76
-        gapb = 0.18
-
-        if n <= 3:
-            cols, rowsN = n, 1
-        elif n == 4:
-            cols, rowsN = 2, 2
-        elif n in (5, 6):
-            cols, rowsN = 3, 2
+        x = ref_x + i * (card_w + gap2)
+        y = ref_y
+        rect(s_last, x, y, card_w, card_h, fill=SOFT, line=LINEC, lw=1)
+
+        img_buf = ref_imgs_bufs[i] if i < len(ref_imgs_bufs) else None
+        if img_buf:
+            pic = image_fill_box_no_round(img_buf, 2400, 1500)
+            pad_img = 0.12
+            add_picture(s_last, pic, x + pad_img, y + pad_img, card_w - 2 * pad_img, card_h - 2 * pad_img)
         else:
-            cols, rowsN = 4, 2
-
-        cell_w = (area_wb - gapb * (cols - 1)) / cols
-        cell_h = (area_hb - gapb * (rowsN - 1)) / rowsN
-
-        for i in range(n):
-            r = i // cols
-            c = i % cols
-            x = x0b + c * (cell_w + gapb)
-            y = y0b + r * (cell_h + gapb)
-            rect(sN, x, y, cell_w, cell_h, fill=TILE, line=LINEC, lw=1)
-            inner_pad = 0.04 if (first_batch and i == 0) else 0.06
-            img = image_fill_box_no_round(batch[i], int(cell_w * 1000), int(cell_h * 1000))
-            add_picture(sN, img, x + inner_pad, y + inner_pad, cell_w - (inner_pad * 2), cell_h - (inner_pad * 2))
-        first_batch = False
-
-if bauten_imgs:
-    construction_title = (st.session_state.get("bautenstand_text") or "").strip()
-    if not construction_title:
-        construction_title = st.session_state.get("gallery_title_choice", "Bilder aktueller Bautenstand")
-    gallery_construction(construction_title, bauten_imgs)
-
-if deck_buf or all_visus:
-    gallery_visuals_hero("Visualisierungen", deck_buf, all_visus)
-
-# Grundrisse
-if floorplans:
-    for fp in floorplans:
-        s = prs.slides.add_slide(prs.slide_layouts[6])
-        header2(s, "Grundriss", f"{st.session_state.city} · {st.session_state.street_full}")
-        rect(s, CONTENT_X, 1.35, CONTENT_W, 5.90, fill=SOFT, line=LINEC, lw=1)
-        rect(s, CONTENT_X + 0.10, 1.45, CONTENT_W - 0.20, 5.70, fill=TILE, line=LINEC, lw=1)
-        pic = image_fill_box_no_round(fp, 3600, 2200)
-        add_picture(s, pic, CONTENT_X + 0.16, 1.51, CONTENT_W - 0.32, 5.58)
-
-# Letzte Folie
-org_left_text_de = (
-    "Cosimo Investment Group GmbH ist ein inhabergeführtes Familienunternehmen mit Sitz in Duisburg "
-    "und seit 1995 erfolgreich im deutschen Immobilienmarkt tätig. Hauptgesellschafter und Geschäftsführer "
-    "ist Herr Dipl.-Ing. Oral Coskun.\n\n"
-    "Der Tätigkeitsschwerpunkt der Unternehmensgruppe liegt im Ankauf, der Planung, Projektentwicklung, "
-    "baulichen Umsetzung sowie der mittel- bis langfristigen Bestandshaltung von Wohn- und Gewerbeimmobilien. "
-    "Ergänzend erfolgt der Verkauf ausgewählter Projekte nach Fertigstellung.\n\n"
-    "Die Cosimo Group deckt wesentliche Wertschöpfungsstufen gruppenintern ab – von der Projektentwicklung "
-    "und Ingenieurleistung über die Bauausführung bis hin zum Asset- und Property-Management."
-)
+            add_textbox(s_last, x + 0.12, y + (card_h / 2) - 0.2, card_w - 0.24, 0.4,
+                        "Kein Bild vorhanden.", size=10.5, color=GREY, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
 
-org_text_extra = build_company_about_text_extra(st.session_state.expose_type, managing_director)
-org_text = (org_left_text_de + "\n\n" + org_text_extra).strip()
-
-org_diagram_buf = load_org_diagram()
-ref_imgs_bufs = load_ref_images()
-
-s_last = prs.slides.add_slide(prs.slide_layouts[6])
-header2(s_last, "Investor / Organigramm", f"{company_name}")
-
-M2 = M
-full_w = W - 2 * M2
-content_y = 1.30
-content_h = 6.05
-top_y = content_y
-top_h = 3.55
-gapc = 0.24
-col_w = (full_w - gapc) / 2
-left_x = M2
-right_x = M2 + col_w + gapc
-
-rect(s_last, left_x, top_y, col_w, top_h, fill=SOFT, line=LINEC, lw=1)
-rect(s_last, right_x, top_y, col_w, top_h, fill=SOFT, line=LINEC, lw=1)
-
-pad_in = 0.14
-rect(s_last, left_x + pad_in, top_y + pad_in, col_w - 2 * pad_in, top_h - 2 * pad_in, fill=TILE, line=LINEC, lw=1)
-add_text_autofit(
-    s_last,
-    left_x + pad_in + 0.06, top_y + pad_in + 0.06,
-    col_w - 2 * pad_in - 0.12, top_h - 2 * pad_in - 0.12,
-    org_text,
-    start_size=10.0, min_size=7.0, color=TEXT, align=PP_ALIGN.JUSTIFY
-)
+    out = BytesIO()
+    prs.save(out)
+    out.seek(0)
+    fname = f"Expose_{sanitize_filename(st.session_state.street_full)}.pptx"
+    return out, fname
 
-if org_diagram_buf:
-    dimg = image_fill_box_no_round(org_diagram_buf, 3000, 1800)
-    inner_pad = 0.10
-    rect(s_last, right_x + inner_pad, top_y + inner_pad, col_w - 2 * inner_pad, top_h - 2 * inner_pad, fill=TILE, line=LINEC, lw=1)
-    add_picture(s_last, dimg, right_x + inner_pad + 0.05, top_y + inner_pad + 0.05, col_w - 2 * inner_pad - 0.10, top_h - 2 * inner_pad - 0.10)
-else:
-    add_textbox(s_last, right_x + pad_in, top_y + (top_h / 2) - 0.25, col_w - 2 * pad_in, 0.5,
-                "Organigramm fehlt in /assets/organigramm.*", size=12.0, color=GREY, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
-
-ref_y = top_y + top_h + 0.22
-ref_h = (content_y + content_h) - ref_y
-ref_x = M2
-ref_w = full_w
-gap2 = 0.22
-card_w = (ref_w - 3 * gap2) / 4
-card_h = ref_h
-
-for i in range(4):
-    x = ref_x + i * (card_w + gap2)
-    y = ref_y
-    rect(s_last, x, y, card_w, card_h, fill=SOFT, line=LINEC, lw=1)
-
-    img_buf = ref_imgs_bufs[i] if i < len(ref_imgs_bufs) else None
-    if img_buf:
-        pic = image_fill_box_no_round(img_buf, 2400, 1500)
-        pad_img = 0.12
-        add_picture(s_last, pic, x + pad_img, y + pad_img, card_w - 2 * pad_img, card_h - 2 * pad_img)
-    else:
-        add_textbox(s_last, x + 0.12, y + (card_h / 2) - 0.2, card_w - 0.24, 0.4,
-                    "Kein Bild vorhanden.", size=10.5, color=GREY, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
-
-out = BytesIO()
-prs.save(out)
-out.seek(0)
-fname = f"Expose_{sanitize_filename(st.session_state.street_full)}.pptx"
-return out, fname
-============================================================
-Step 4 — Export
-============================================================
+# ============================================================
+# Step 4 - Export
+# ============================================================
 if st.session_state.step == 4:
-card_start("4) Export", "Erstellt die PowerPoint und bietet sie direkt als Download an.")
-cL, cR = st.columns([1.2, 1.0], gap="large")
-with cL:
-if st.button("📥 PowerPoint erstellen", use_container_width=True):
-prog = st.progress(0, text="Export wird vorbereitet …")
-try:
-prog.progress(20, text="Daten werden geprüft …")
-time.sleep(0.05)
-            prog.progress(45, text="Inhalte werden aufgebaut …")
-            time.sleep(0.05)
-
-            prog.progress(65, text="Karten werden vorbereitet …")
-            time.sleep(0.05)
-
-            prog.progress(85, text="PowerPoint wird erstellt …")
-
-            pptx_bytes, fname = build_pptx()
-
-            prog.progress(100, text="Fertig ✅")
-            st.success("PowerPoint erstellt.")
-            st.download_button(
-                "⬇️ Exposé (PPTX) herunterladen",
-                pptx_bytes,
-                file_name=fname,
-                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
-                use_container_width=True,
-            )
-        except Exception as e:
-            prog.empty()
-            st.error(f"Erstellung fehlgeschlagen: {e}")
+    card_start("4) Export", "Erstellt die PowerPoint und bietet sie direkt als Download an.")
+    cL, cR = st.columns([1.2, 1.0], gap="large")
+    with cL:
+        if st.button(" PowerPoint erstellen", use_container_width=True):
+            prog = st.progress(0, text="Export wird vorbereitet ...")
+            try:
+                prog.progress(20, text="Daten werden geprueft ...")
+                time.sleep(0.05)
+
+                prog.progress(45, text="Inhalte werden aufgebaut ...")
+                time.sleep(0.05)
+
+                prog.progress(65, text="Karten werden vorbereitet ...")
+                time.sleep(0.05)
+
+                prog.progress(85, text="PowerPoint wird erstellt ...")
+
+                pptx_bytes, fname = build_pptx()
+
+                prog.progress(100, text="Fertig ")
+                st.success("PowerPoint erstellt.")
+                st.download_button(
+                    " Expos (PPTX) herunterladen",
+                    pptx_bytes,
+                    file_name=fname,
+                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
+                    use_container_width=True,
+                )
+            except Exception as e:
+                prog.empty()
+                st.error(f"Erstellung fehlgeschlagen: {e}")
+
+    with cR:
+        st.markdown(
+            "<div class='small-muted'>Hinweis: Inhalte werden aus deinen Eingaben erzeugt. "
+            "Wenn Karten nicht verfuegbar sind, wird automatisch ein Platzhalterbild genutzt.</div>",
+            unsafe_allow_html=True,
+        )
+    card_end()
 
-with cR:
-    st.markdown(
-        "<div class='small-muted'>Hinweis: Inhalte werden aus deinen Eingaben erzeugt. "
-        "Wenn Karten nicht verfügbar sind, wird automatisch ein Platzhalterbild genutzt.</div>",
-        unsafe_allow_html=True,
-    )
-card_end()
+    nav1, nav2 = st.columns([1, 1], gap="large")
+    with nav1:
+        if st.button(" Zurueck zu Schritt 3", use_container_width=True):
+            set_step(3)
 
-nav1, nav2 = st.columns([1, 1], gap="large")
-with nav1:
-    if st.button("← Zurück zu Schritt 3", use_container_width=True):
-        set_step(3)
 st.markdown("</div>", unsafe_allow_html=True)
 
EOF
)
