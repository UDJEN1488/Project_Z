"""
Вычисление моментов входа и выхода КА в зону съёмки.

Алгоритм:
1) сканирование временного интервала с постоянным шагом;
2) обнаружение смены признака "внутри/вне" полигона;
3) уточнение границы методом бисекции до заданной точности.

Интерфейс не зависит от модели движения: снаружи передаётся функция
pos_fn(datetime) -> (lat_deg, lon_deg) подспутниковой точки, которую
адаптируют к результатам SGP4 (модуль sgp4_part1).
"""

from datetime import datetime, timezone


def find_sessions(pos_fn, area, t_start: datetime, t_end: datetime,
                  step_s: float = 1.0, tol_s: float = 0.01):
    """
    Возвращает список сеансов съёмки:
        [{"start": datetime, "end": datetime, "duration_s": float}, ...]

    pos_fn : callable(datetime) -> (lat_deg, lon_deg) — подспутниковая точка;
    area   : ShootingArea — район съёмки;
    step_s : шаг первичного сканирования, с;
    tol_s  : точность уточнения границы методом бисекции, с.
    """
    if t_end <= t_start:
        raise ValueError("t_end должен быть позже t_start")
    if t_start.tzinfo is None:
        t_start = t_start.replace(tzinfo=timezone.utc)
    if t_end.tzinfo is None:
        t_end = t_end.replace(tzinfo=timezone.utc)

    t0, t1 = t_start.timestamp(), t_end.timestamp()

    def inside(ts: float) -> bool:
        lat, lon = pos_fn(datetime.fromtimestamp(ts, tz=timezone.utc))
        return area.contains(lat, lon)

    sessions = []
    state = inside(t0)
    if state:  # КА уже над районом в момент начала расчёта
        sessions.append({"start": t_start, "end": None, "duration_s": None})

    n = int((t1 - t0) / step_s)
    for i in range(1, n + 1):
        ts = min(t0 + i * step_s, t1)
        now = inside(ts)
        if now and not state:      # вход в зону
            t_in = _bisect(inside, ts - step_s, ts, tol_s)
            sessions.append({"start": _as_utc(t_in), "end": None,
                             "duration_s": None})
        elif not now and state:    # выход из зоны
            t_out = _bisect(inside, ts - step_s, ts, tol_s)
            if sessions:
                sessions[-1]["end"] = _as_utc(t_out)
        state = now

    if sessions and sessions[-1]["end"] is None:  # сеанс не закончился до t_end
        sessions[-1]["end"] = t_end

    for s in sessions:
        s["duration_s"] = (s["end"] - s["start"]).total_seconds()
    return sessions


def _bisect(inside, a: float, b: float, tol: float) -> float:
    """Бисекция границы: inside(a) != inside(b); возвращает момент излома."""
    fa = inside(a)
    for _ in range(64):
        if (b - a) <= tol:
            break
        m = 0.5 * (a + b)
        if inside(m) == fa:
            a = m
        else:
            b = m
    return b


def _as_utc(ts: float) -> datetime:
    return datetime.fromtimestamp(ts, tz=timezone.utc)
