"""
Полигональная модель района съёмки и проверка попадания точки внутрь полигона.
Алгоритм: габаритный отсев (bounding box) + проверка лучом (ray casting).
"""

from math import inf


class ShootingArea:
    """
    Район съёмки — простой полигон (внешнее кольцо, без дырок).

    vertices : список вершин [(lon1, lat1), (lon2, lat2), ...] в градусах,
               порядок обхода любой (алгоритм нечувствителен к ориентации).
    name     : произвольное имя участка (для отчёта и логов).
    """

    def __init__(self, vertices, name="area"):
        if len(vertices) < 3:
            raise ValueError("Полигон должен содержать не менее 3 вершин")
        self.name = name
        self.vertices = list(vertices)
        lons = [v[0] for v in self.vertices]
        lats = [v[1] for v in self.vertices]
        self.bbox = (min(lons), max(lons), min(lats), max(lats))

    def __repr__(self):
        return f"ShootingArea({self.name!r}, {len(self.vertices)} вершин)"

    def maybe_inside(self, lat: float, lon: float) -> bool:
        """Быстрый отсев по габаритному прямоугольнику."""
        lon_min, lon_max, lat_min, lat_max = self.bbox
        return (lon_min <= lon <= lon_max) and (lat_min <= lat <= lat_max)

    def contains(self, lat: float, lon: float) -> bool:
        """True, если точка (lat, lon) внутри полигона или на его границе."""
        if not self.maybe_inside(lat, lon):
            return False
        return point_in_polygon(lat, lon, self.vertices)


def point_in_polygon(lat: float, lon: float, polygon) -> bool:
    """
    Проверка принадлежности точки полигону алгоритмом "луча".
    polygon — список вершин [(x, y), ...]; проверяемая точка — (y, x).
    Луч ведётся вдоль оси абсцисс (широты), пересечения считаются по рёбрам.
    """
    n = len(polygon)
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = polygon[i]   # (lon, lat)
        xj, yj = polygon[j]
        # ребро пересекает горизонтальный луч y = lat
        if (yi > lat) != (yj > lat):
            x_cross = (xj - xi) * (lat - yi) / (yj - yi) + xi
            if lon < x_cross:
                inside = not inside
        j = i
    return inside
