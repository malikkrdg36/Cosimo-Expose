import os
from typing import Optional

import streamlit as st
import streamlit.components.v1 as components

_BASE_DIR = os.path.dirname(__file__)
_FRONTEND_DIR = os.path.join(_BASE_DIR, "frontend")
_FRONTEND_BUILD_DIR = os.path.join(_FRONTEND_DIR, "build")

def _resolve_frontend_path() -> Optional[str]:
    build_index = os.path.join(_FRONTEND_BUILD_DIR, "index.html")
    if os.path.exists(build_index):
        return _FRONTEND_BUILD_DIR

    frontend_index = os.path.join(_FRONTEND_DIR, "index.html")
    if os.path.exists(frontend_index):
        component_lib = os.path.join(_FRONTEND_DIR, "streamlit-component-lib.js")
        if not os.path.exists(component_lib):
            st.error(
                "cosimo_3d_cam: streamlit-component-lib.js fehlt im frontend-Verzeichnis."
            )
            return None
        return _FRONTEND_DIR

    st.error(
        "cosimo_3d_cam: Frontend konnte nicht gefunden werden. "
        "Erwartet index.html in frontend/build oder frontend."
    )
    return None


_RESOLVED_FRONTEND_PATH = _resolve_frontend_path()
_component = (
    components.declare_component("cosimo_3d_cam", path=_RESOLVED_FRONTEND_PATH)
    if _RESOLVED_FRONTEND_PATH
    else None
)

def cosimo_3d_cam(
    api_key: str,
    lat: float,
    lng: float,
    zoom: float,
    heading: float,
    tilt: float,
    range_m: Optional[float] = None,
    height: int = 360,
    site_lat: Optional[float] = None,
    site_lng: Optional[float] = None,
    capture_token: Optional[str] = None,
    key: Optional[str] = None,
):
    if not _component:
        st.error(
            "cosimo_3d_cam: Frontend-Assets fehlen oder sind nicht erreichbar."
        )
        return None

    return _component(
        api_key=api_key,
        lat=lat,
        lng=lng,
        zoom=zoom,
        heading=heading,
        tilt=tilt,
        range_m=range_m,
        height=height,
        site_lat=site_lat,
        site_lng=site_lng,
        capture_token=capture_token,
        key=key,
    )
