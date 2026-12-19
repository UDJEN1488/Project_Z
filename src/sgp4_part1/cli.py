"""Command-line interface for TLE-to-TEME propagation."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Sequence

from . import __version__
from .errors import DependencyError, InputError, PropagationError
from .propagation import SGP4Propagator
from .timegrid import iso_utc, make_time_grid, parse_utc
from .tle import load_tle


def _decimal_seconds(value: str) -> Decimal:
    try:
        result = Decimal(value)
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError("ожидается число секунд") from exc
    if not result.is_finite() or result <= 0:
        raise argparse.ArgumentTypeError("шаг должен быть конечным числом больше нуля")
    return result


def _time(value: str) -> datetime:
    try:
        return parse_utc(value)
    except InputError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sgp4-part1",
        description="Расчёт положения/скорости КА по TLE с использованием SGP4 (выход TEME).",
        epilog="Пример: sgp4-part1 --tle examples/iss.tle --start 2024-01-01T00:00:00Z "
               "--end 2024-01-01T00:10:00Z --step 10 --output result.json",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--tle", required=True, type=Path, help="UTF-8 файл с одним TLE")
    parser.add_argument("--start", required=True, type=_time, help="начальное время ISO 8601 с зоной")
    parser.add_argument("--end", required=True, type=_time, help="конечное время ISO 8601 с зоной")
    parser.add_argument("--step", required=True, type=_decimal_seconds, help="шаг расчёта в секундах")
    parser.add_argument("--output", "-o", type=Path, help="файл JSON; без параметра JSON выводится в stdout")
    return parser


def run(tle_path: Path, start: datetime, end: datetime, step: Decimal) -> dict:
    tle = load_tle(tle_path)
    grid = make_time_grid(start, end, step)
    propagator = SGP4Propagator(tle)
    states = [propagator.propagate(moment).to_dict() for moment in grid]
    return {
        "schema_version": "1.0",
        "producer": {"name": "sgp4-part1", "version": __version__},
        "satellite": {"name": tle.name, "catalog_number": tle.satellite_id,
                      "epoch_utc": iso_utc(tle.epoch_utc)},
        "propagation": {
            "model": "SGP4", "gravity_constants": "WGS72",
            "reference_frame": "TEME", "position_unit": "km",
            "velocity_unit": "km/s", "time_scale": "UTC",
            "requested_start_utc": iso_utc(start),
            "requested_end_utc": iso_utc(end),
            "nominal_step_seconds": float(step),
            "sample_count": len(states),
            "final_step_may_be_shorter": True,
        },
        "states": states,
        "limitations": [
            "State vectors are TEME, not Earth-fixed coordinates.",
            "No geodetic/subsatellite point or ground-track computation is performed.",
            "No imaging, access-window or camera-pointing computation is performed.",
            "Accuracy depends on TLE age and quality.",
        ],
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        result = run(args.tle, args.start, args.end, args.step)
        text = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(text, encoding="utf-8")
            print(f"Сохранено: {args.output} ({result['propagation']['sample_count']} точек)", file=sys.stderr)
        else:
            sys.stdout.write(text)
        return 0
    except (InputError, DependencyError, PropagationError, OSError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
