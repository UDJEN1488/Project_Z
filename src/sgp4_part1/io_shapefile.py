"""
Загрузка полигона района съёмки из ESRI Shapefile (библиотека pyshp).
"""

from .area import ShootingArea


def load_polygon_from_shapefile(path: str, record_index: int = 0, name: str = "area") -> ShootingArea:
    """
    Загружает полигон из shapefile.

    path         : путь к файлу .shp (рядом должны лежать .shx и .dbf);
    record_index : номер записи (для файла с несколькими полигонами);
    name         : имя района съёмки.

    Берётся первое (внешнее) кольцо полигона; координаты — (долгота, широта)
    в градусах (WGS-84; при необходимости конвертируйте в ПЗ-90.11 заранее).
    """
    try:
        import shapefile  # pyshp
    except ImportError:
        raise ImportError("Для загрузки shapefile установите pyshp: pip install pyshp")

    sf = shapefile.Reader(path)
    shape = sf.shape(record_index)
    if shape.shapeType not in (5, 15, 25):  # POLYGON / POLYGONZ / POLYGONM
        raise ValueError(f"Запись {record_index} не является полигоном "
                         f"(shapeType={shape.shapeType})")

    points = shape.points
    parts = list(shape.parts) + [len(points)]
    outer = points[parts[0]:parts[1]]  # первое кольцо = внешняя граница

    vertices = [(float(lon), float(lat)) for lon, lat in outer]
    sf.close()
    return ShootingArea(vertices, name=name)
