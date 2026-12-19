"""Strict, dependency-free checks for one conventional fixed-width TLE."""

from __future__ import annotations

import calendar
import math
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

from .errors import InputError

UTC = timezone.utc
SATELLITE_ID = re.compile(r"(?:[0-9]{5}|[A-HJ-NP-Z][0-9]{4})\Z")


def tle_checksum(first_68_columns: str) -> int:
    """TLE: sum decimal digits and count each minus sign as 1, modulo 10."""
    return sum(int(c) if c.isascii() and c.isdigit() else c == "-"
               for c in first_68_columns) % 10


def _number(field: str, name: str) -> float:
    try:
        result = float(field)
    except ValueError as exc:
        raise InputError(f"Поле TLE «{name}» не является числом.") from exc
    if not math.isfinite(result):
        raise InputError(f"Поле TLE «{name}» должно быть конечным числом.")
    return result


@dataclass(frozen=True)
class TLE:
    """Validated source lines and metadata; epoch is an aware UTC datetime."""

    name: str | None
    line1: str
    line2: str
    satellite_id: str
    epoch_utc: datetime


def parse_tle(text: str) -> TLE:
    """Read exactly one two-line record, optionally preceded by its name.

    Blank lines and a UTF-8 BOM are allowed. Fixed-width orbital lines must
    retain all spaces and consist of exactly 69 printable ASCII characters.
    Multi-satellite catalogues are intentionally rejected.
    """
    lines = [line for line in text.lstrip("\ufeff").splitlines() if line.strip()]
    name = None
    if len(lines) == 3:
        name = lines.pop(0).strip()
        if name.startswith("0 "):
            name = name[2:].strip()
        if not name or name.startswith(("1 ", "2 ")):
            raise InputError("Некорректная строка названия КА.")
    if len(lines) != 2:
        raise InputError("Нужен один TLE: две строки либо название и две строки.")
    line1, line2 = lines
    for index, line in enumerate(lines, 1):
        if len(line) != 69:
            raise InputError(f"Строка TLE {index}: нужно ровно 69 символов, получено {len(line)}.")
        if any(not 32 <= ord(c) <= 126 for c in line):
            raise InputError(f"Строка TLE {index}: разрешены только печатные ASCII-символы.")
        if not line.startswith(f"{index} "):
            raise InputError(f"Строка TLE {index} должна начинаться с «{index} ».")
        if not line[68].isdigit() or tle_checksum(line[:68]) != int(line[68]):
            raise InputError(f"Строка TLE {index}: неверная контрольная сумма.")
    satellite_id = line1[2:7]
    if not SATELLITE_ID.fullmatch(satellite_id):
        raise InputError("Неверный номер КА; поддерживаются 5 цифр и формат Alpha-5.")
    if satellite_id != line2[2:7]:
        raise InputError("Номера КА в двух строках TLE не совпадают.")

    # Fixed separators and numeric fields are also checked by sgp4.io later.
    for line, positions in [(line1, (8, 17, 32, 43, 52, 61, 63)),
                            (line2, (7, 16, 25, 33, 42, 51))]:
        if any(line[i] != " " for i in positions):
            raise InputError("Нарушено расположение разделительных пробелов TLE.")
    if not re.fullmatch(r"[0-9]{2}[0-9]{3}\.[0-9]{8}", line1[18:32]):
        raise InputError("Неверный формат эпохи TLE (ожидается YYDDD.dddddddd).")
    year2 = int(line1[18:20])
    year = 2000 + year2 if year2 < 57 else 1900 + year2
    day = Decimal(line1[20:32])
    if not Decimal(1) <= day < Decimal(367 if calendar.isleap(year) else 366):
        raise InputError("Номер дня эпохи TLE выходит за пределы года.")
    epoch = datetime(year, 1, 1, tzinfo=UTC) + timedelta(
        microseconds=int((day - 1) * Decimal(86_400_000_000))
    )

    if not re.fullmatch(r"[ +\-]\.[0-9]{8}", line1[33:43]):
        raise InputError("Неверный формат первой производной среднего движения.")
    for label, field in [("nddot", line1[44:52]), ("BSTAR", line1[53:61])]:
        if not re.fullmatch(r"[ +\-][0-9]{5}[+\-][0-9]", field):
            raise InputError(f"Неверный формат поля {label} в TLE.")
    if not line1[62].isdigit() or not line1[64:68].strip().isdigit():
        raise InputError("Неверный тип эфемерид или номер набора TLE.")
    inclination = _number(line2[8:16], "наклонение")
    if not 0 <= inclination <= 180:
        raise InputError("Наклонение TLE должно быть в диапазоне [0, 180] градусов.")
    for label, field in [("RAAN", line2[17:25]),
                         ("аргумент перицентра", line2[34:42]),
                         ("средняя аномалия", line2[43:51])]:
        if not 0 <= _number(field, label) < 360:
            raise InputError(f"Поле «{label}» должно быть в диапазоне [0, 360).")
    if not re.fullmatch(r"[0-9]{7}", line2[26:33]):
        raise InputError("Эксцентриситет TLE должен содержать 7 цифр без точки.")
    if _number(line2[52:63], "среднее движение") <= 0:
        raise InputError("Среднее движение должно быть положительным.")
    if not line2[63:68].strip().isdigit():
        raise InputError("Неверный номер витка в TLE.")
    return TLE(name, line1, line2, satellite_id, epoch)


def load_tle(path: str | Path) -> TLE:
    """Load a UTF-8 file without silently altering its fixed-width columns."""
    try:
        return parse_tle(Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError) as exc:
        raise InputError(f"Не удалось прочитать TLE: {exc}") from exc
