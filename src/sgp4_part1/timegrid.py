"""Unambiguous UTC timestamps and bounded time grids."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation

from .errors import InputError

UTC = timezone.utc
MAX_SAMPLES = 100_000


def as_utc(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise InputError("Нужно явно указать часовой пояс: Z или смещение, например +03:00.")
    return value.astimezone(UTC)


def parse_utc(text: str) -> datetime:
    """Accept ISO 8601 date-time with Z/offset, normalize to UTC.

    Python datetime has microsecond resolution and does not support :60 leap
    seconds. Reject longer fractions instead of silently discarding digits.
    """
    import re

    text = text.strip()
    if not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
        r"(?:\.[0-9]{1,6})?(?:Z|[+\-][0-9]{2}:[0-9]{2})", text
    ):
        raise InputError("Время: YYYY-MM-DDTHH:MM:SS[.ffffff]Z или с часовым поясом +HH:MM.")
    try:
        return as_utc(datetime.fromisoformat(text[:-1] + "+00:00" if text.endswith("Z") else text))
    except (ValueError, OverflowError) as exc:
        raise InputError(f"Некорректное время «{text}».") from exc


def iso_utc(value: datetime) -> str:
    return as_utc(value).isoformat(timespec="microseconds").replace("+00:00", "Z")


def step_microseconds(value: str | Decimal) -> int:
    try:
        seconds = Decimal(value)
    except (InvalidOperation, ValueError) as exc:
        raise InputError("Шаг времени должен быть числом секунд.") from exc
    if not seconds.is_finite() or seconds <= 0 or seconds > Decimal(315_576_000):
        raise InputError("Шаг должен быть конечным числом > 0 и не более 10 юлианских лет.")
    microseconds = seconds * 1_000_000
    if microseconds != microseconds.to_integral_value():
        raise InputError("Минимальная точность шага — 1 микросекунда; лишние знаки не округляются.")
    return int(microseconds)


def make_time_grid(start: datetime, end: datetime, step: str | Decimal) -> list[datetime]:
    """Include both endpoints; a non-aligned final interval is shorter.

    Calculate size before allocating the list. Integer microseconds prevent
    cumulative floating-point drift. A zero-duration interval has one sample.
    """
    start, end = as_utc(start), as_utc(end)
    if end < start:
        raise InputError("Конец интервала должен быть не раньше начала.")
    step_us = step_microseconds(step)
    duration = end - start
    duration_us = (duration.days * 86400 + duration.seconds) * 1_000_000 + duration.microseconds
    full_steps, remainder = divmod(duration_us, step_us)
    count = full_steps + 1 + bool(remainder)
    if count > MAX_SAMPLES:
        raise InputError(f"Запрошено {count} точек; предел — {MAX_SAMPLES}. Увеличьте шаг или сократите интервал.")
    result = [start + timedelta(microseconds=i * step_us) for i in range(full_steps + 1)]
    if remainder:
        result.append(end)
    return result
