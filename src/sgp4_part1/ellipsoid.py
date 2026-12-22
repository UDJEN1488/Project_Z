"""
Эллипсоид вращения по ГОСТ 32453-2017 (ПЗ-90.11) и преобразования координат:
инерциальная система (ECI) -> гринвичская (ECEF) -> геодезические координаты.
"""

import math
from datetime import datetime, timezone

# --- ГОСТ 32453-2017, параметры общеземного эллипсоида ПЗ-90.11 ---
ELLIPSOID_A = 6378136.0            # большая полуось, м
ELLIPSOID_ALPHA = 1.0 / 298.25784  # сжатие

_B = ELLIPSOID_A * (1.0 - ELLIPSOID_ALPHA)
_E2 = ELLIPSOID_ALPHA * (2.0 - ELLIPSOID_ALPHA)  # первый эксцентриситет в квадрате


def jd_from_datetime(dt: datetime) -> float:
    """Юлианская дата из объекта datetime (время считается в UTC/UT1)."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp() / 86400.0 + 2440587.5


def gmst_from_datetime(dt: datetime) -> float:
    """Гринвичское среднее звёздное время (рад) по юлианской дате (IERS 1992)."""
    jd = jd_from_datetime(dt)
    t = (jd - 2451545.0) / 36525.0
    gmst_sec = (67310.54841
                + (876600.0 * 3600.0 + 8640184.812866) * t
                + 0.093104 * t * t
                - 6.2e-6 * t * t * t)
    gmst_sec %= 86400.0
    return math.radians(gmst_sec / 240.0)  # 1 сек времени = 1/240 градуса


def eci_to_ecef(r_eci, dt: datetime):
    """Перевод вектора КА из инерциальной системы в гринвичскую (поворот на GMST)."""
    theta = gmst_from_datetime(dt)
    c, s = math.cos(theta), math.sin(theta)
    x, y, z = r_eci
    return (c * x + s * y, -s * x + c * y, z)


def ecef_to_geodetic(x: float, y: float, z: float):
    """
    ECEF -> (широта, долгота, высота) в радианах и метрах.
    Итерационный метод (Боуринг), сходимость ~1e-9 рад.
    """
    r = math.hypot(x, y)
    if r < 1e-9 and abs(z) < 1e-9:
        raise ValueError("Нулевой вектор координат")

    lon = math.atan2(y, x)

    # начальное приближение
    lat = math.atan2(z, r * (1.0 - _E2))
    for _ in range(30):
        sin_lat = math.sin(lat)
        n = ELLIPSOID_A / math.sqrt(1.0 - _E2 * sin_lat * sin_lat)
        h = r / math.cos(lat) - n
        lat_new = math.atan2(z, r * (1.0 - _E2 * n / (n + h)))
        if abs(lat_new - lat) < 1e-12:
            lat = lat_new
            break
        lat = lat_new

    return lat, lon, h

