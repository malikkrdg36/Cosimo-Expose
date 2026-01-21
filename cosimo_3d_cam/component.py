import os
from typing import Optional

import streamlit.components.v1 as components

_FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "frontend"))
_component = components.declare_component(
    "cosimo_3d_cam_component",
    path=_FRONTEND_DIR,
)


def cosimo_3d_cam_(
    token: str,
    lat: float,
    lng: float,
    zoom: float,
    bearing: float,
    pitch: float,
    height: int = 360,
    site_lat: Optional[float] = None,
    site_lng: Optional[float] = None,
    style_id: Optional[str] = None,
    key: Optional[str] = None,
):
    return _component(
        token=token,
        lat=lat,
        lng=lng,
        zoom=zoom,
        bearing=bearing,
        pitch=pitch,
        height=height,
        site_lat=site_lat,
        site_lng=site_lng,
        style_id=style_id,
        key=key,
    )
