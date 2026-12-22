"""
Пример использования части Shape:
    1) загрузка района съёмки из shapefile (или тестовый полигон);
    2) стыковка с моделью движения SGP4 (модуль sgp4_part1);
    3) расчёт моментов входа/выхода и длительности сеансов.

Запуск из корня репозитория:
    python examples/example_shape.py путь/к/полигону.shp
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timedelta, timezone

from src.shape_part import (
    ShootingArea, find_sessions,
    load_polygon_from_shapefile,
    eci_to_ecef, ecef_to_geodetic, ELLIPSOID_A,
)

TLE_LINE1 = ("1 25544U 98067A   26001.00000000  .00016717  00000-0  "
             "10270-3 0  9990")
TLE_LINE2 = ("2 25544  51.6400 208.9163 0006317  69.9862  25.2906 "
             "15.50580000000000")


def get_position_fn():
    """Возвращает функцию datetime -> (lat, lon). SGP4, если доступен."""
    try:
        from sgp4.api import Satrec, jday
        sat = Satrec.twoline2rv(TLE_LINE1, TLE_LINE2)

        def pos_fn(t):
            jd, fr = jday(t.year, t.month, t.day,
                          t.hour, t.minute, t.second + t.microsecond * 1e-6)
            e, r, _ = sat.sgp4(jd, fr)
            if e != 0:
                raise RuntimeError(f"SGP4 error {e}")
            x, y, z = eci_to_ecef(r, t)
            lat, lon, _h = ecef_to_geodetic(x, y, z)
            from math import degrees
            return degrees(lat), degrees(lon)
        return pos_fn, "SGP4 (TLE ISS)"
    except ImportError:
        # запасной режим без sgp4: круговая орбита 500 км, i = 51.6 град
        from math import degrees, radians, cos, sin, sqrt

        def pos_fn(t):
            t0 = datetime(2026, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
            dt = (t - t0).total_seconds()
            mu = 3.986004418e14
            r = ELLIPSOID_A + 500e3
            n = sqrt(mu / r ** 3)
            u = radians(0.0) + n * dt          # аргумент широты
            inc, raan = radians(51.6), radians(0.0)
            x = r * (cos(raan) * cos(u) - sin(raan) * sin(u) * cos(inc))
            y = r * (sin(raan) * cos(u) + cos(raan) * sin(u) * cos(inc))
            z = r * sin(u) * sin(inc)
            x, y, z = eci_to_ecef((x, y, z), t)   # поворот на GMST: ECI -> ECEF
            lat, lon, _h = ecef_to_geodetic(x, y, z)
            return degrees(lat), degrees(lon)
        return pos_fn, "упрощённая круговая орбита (без sgp4)"


def main():
    # --- район съёмки ---
    if len(sys.argv) > 1:
        area = load_polygon_from_shapefile(sys.argv[1], name="съёмочный участок")
        print(f"Район загружен из {sys.argv[1]}: {area}")
    else:
        # полигон внутри диапазона широт орбиты (наклонение 51.6 град)
        area = ShootingArea([(36.0, 40.0), (40.0, 40.0),
                             (40.0, 43.0), (36.0, 43.0)], "demo")
        print(f"Тестовый полигон: {area}")

    # --- модель движения ---
    pos_fn, source = get_position_fn()
    print(f"Модель движения: {source}")

    # --- расчёт сеансов за сутки ---
    t0 = datetime(2026, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
    sessions = find_sessions(pos_fn, area, t0, t0 + timedelta(days=1),
                             step_s=1.0, tol_s=0.01)

    print(f"\nНайдено сеансов съёмки: {len(sessions)}")
    for i, s in enumerate(sessions, 1):
        print(f"  {i}. начало {s['start']:%Y-%m-%d %H:%M:%S}  "
              f"окончание {s['end']:%H:%M:%S}  "
              f"длительность {s['duration_s']:.1f} с")


if __name__ == "__main__":
    main()
