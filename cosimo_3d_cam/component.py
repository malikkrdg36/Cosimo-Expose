import os
from typing import Optional

import streamlit.components.v1 as components

_FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "frontend")

_component = components.declare_component(
    "cosimo_3d_cam",
    path=_FRONTEND_DIR,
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
