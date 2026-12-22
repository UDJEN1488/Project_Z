"""Part 1: propagate a TLE to TEME positions and velocities."""
"""
Модуль shape_part — работа с районом съёмки (ESRI Shapefile) и
вычисление моментов входа/выхода КА в зону съёмки.

Часть проекта: расчёт и визуализация орбитального движения КА.
Автор части "Shape": <ФИО>
"""

from .area import ShootingArea, point_in_polygon
from .io_shapefile import load_polygon_from_shapefile
from .ellipsoid import (
    ELLIPSOID_A,
    ELLIPSOID_ALPHA,
    ecef_to_geodetic,
    eci_to_ecef,
    gmst_from_datetime,
    jd_from_datetime,
)
from .session import find_sessions

__all__ = [
    "ShootingArea",
    "point_in_polygon",
    "load_polygon_from_shapefile",
    "ELLIPSOID_A",
    "ELLIPSOID_ALPHA",
    "ecef_to_geodetic",
    "eci_to_ecef",
    "gmst_from_datetime",
    "jd_from_datetime",
    "find_sessions",
]
__version__ = "0.1.0"
