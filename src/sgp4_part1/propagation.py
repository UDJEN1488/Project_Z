"""Library adapter: TLE -> (position, velocity), always in TEME.

No Earth-fixed transform, geodetic coordinates or imaging logic belongs here.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from .errors import DependencyError, InputError, PropagationError
from .timegrid import as_utc, iso_utc
from .tle import TLE


def _load_backend() -> tuple[Any, ...]:
    """Lazy import lets structural validation / offline tests run without sgp4."""
    try:
        from sgp4.api import SGP4_ERRORS, Satrec, WGS72, jday
        from sgp4.earth_gravity import wgs72
        from sgp4.io import twoline2rv
    except ImportError as exc:
        raise DependencyError(
            'Не установлена библиотека sgp4. В корне проекта выполните: python -m pip install -e .'
        ) from exc
    return Satrec, WGS72, jday, SGP4_ERRORS, twoline2rv, wgs72


@dataclass(frozen=True)
class State:
    time_utc: datetime
    position_km: tuple[float, float, float]
    velocity_km_s: tuple[float, float, float]

    def to_dict(self) -> dict[str, Any]:
        return {
            "time_utc": iso_utc(self.time_utc),
            "position_km": list(self.position_km),
            "velocity_km_s": list(self.velocity_km_s),
        }


class SGP4Propagator:
    """Use the established SGP4 implementation and WGS72 gravity constants.

    WGS72 is the SGP4 gravity-constant set, NOT the project's eventual Earth
    surface model. Do not replace it by a GOST ellipsoid or use TLE elements
    as ordinary unperturbed Keplerian elements.
    """

    def __init__(self, tle: TLE):
        Satrec, gravity, self._jday, self._errors, check_tle, constants = _load_backend()
        self.tle = tle
        try:
            # The pure-Python reader checks format more strictly than the fast
            # extension. Propagation itself still uses the fast Satrec API.
            check_tle(tle.line1, tle.line2, constants)
            self._satellite = Satrec.twoline2rv(tle.line1, tle.line2, gravity)
        except (ValueError, OverflowError) as exc:
            raise InputError(f"Библиотека SGP4 отклонила TLE: {exc}") from exc
        error = int(self._satellite.error)
        if error:
            raise PropagationError(self._message(error, "инициализация TLE"))

    def _message(self, code: int, context: str) -> str:
        return f"SGP4, код {code} ({context}): {self._errors.get(code, 'неизвестная ошибка')}"

    def propagate(self, time_utc: datetime) -> State:
        time_utc = as_utc(time_utc)
        # Keep Julian date as a split pair; summing jd + fraction sacrifices
        # timestamp resolution and makes later event refinement less stable.
        jd, fraction = self._jday(
            time_utc.year, time_utc.month, time_utc.day,
            time_utc.hour, time_utc.minute,
            time_utc.second + time_utc.microsecond / 1_000_000,
        )
        code, position, velocity = self._satellite.sgp4(jd, fraction)
        if code:
            raise PropagationError(self._message(code, iso_utc(time_utc)))
        values = tuple(position) + tuple(velocity)
        if len(position) != 3 or len(velocity) != 3 or not all(math.isfinite(x) for x in values):
            raise PropagationError(f"SGP4 вернул некорректный вектор в {iso_utc(time_utc)}.")
        return State(time_utc, tuple(position), tuple(velocity))
