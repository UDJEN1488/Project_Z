from __future__ import annotations

import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

from sgp4_part1.errors import InputError
from sgp4_part1.timegrid import make_time_grid, parse_utc, step_microseconds
from sgp4_part1.tle import parse_tle, tle_checksum

UTC = timezone.utc
LINE1 = "1 00005U 58002B   00179.78495062  .00000023  00000-0  28098-4 0  4753"
LINE2 = "2 00005  34.2682 348.7242 1859667 331.7664  19.3264 10.82419157413667"


def with_checksum(body: str) -> str:
    assert len(body) == 68, (len(body), body)
    return body + str(tle_checksum(body))


class TLETests(unittest.TestCase):
    def test_parse_known_vallado_tle(self):
        tle = parse_tle(LINE1 + "\n" + LINE2 + "\n")
        self.assertEqual(tle.satellite_id, "00005")
        self.assertEqual(tle.epoch_utc, datetime(2000, 6, 27, 18, 50, 19, 733568, tzinfo=UTC))

    def test_example_tle_file_is_valid(self):
        example = Path(__file__).parents[1] / "examples" / "vanguard-1.tle"
        tle = parse_tle(example.read_text(encoding="utf-8"))
        self.assertEqual(tle.name, "VANGUARD 1")
        self.assertEqual(tle.satellite_id, "00005")

        tle = parse_tle("0 VANGUARD 1\n" + LINE1 + "\n" + LINE2)
        self.assertEqual(tle.name, "VANGUARD 1")

    def test_accepts_checksum_correct_alpha5_catalogue_id(self):
        l1 = with_checksum("1 E8493U 58002B   00179.78495062  .00000023  00000-0  28098-4 0  475")
        l2 = with_checksum("2 E8493  34.2682 348.7242 1859667 331.7664  19.3264 10.8241915741366")
        self.assertEqual(parse_tle(l1 + "\n" + l2).satellite_id, "E8493")

    def test_rejects_wrong_checksum(self):
        bad = LINE1[:-1] + str((int(LINE1[-1]) + 1) % 10)
        with self.assertRaisesRegex(InputError, "контрольная сумма"):
            parse_tle(bad + "\n" + LINE2)

    def test_rejects_catalogue_id_mismatch(self):
        body = "2 00006" + LINE2[7:68]
        second = with_checksum(body)
        with self.assertRaisesRegex(InputError, "не совпадают"):
            parse_tle(LINE1 + "\n" + second)

    def test_rejects_truncated_fixed_width_line(self):
        with self.assertRaisesRegex(InputError, "69 символов"):
            parse_tle(LINE1[:-1] + "\n" + LINE2)

    def test_rejects_arbitrary_prose(self):
        with self.assertRaises(InputError):
            parse_tle("Satellite is called Vanguard")

    def test_leap_second_is_explicitly_out_of_scope(self):
        with self.assertRaises(InputError):
            parse_utc("2024-01-01T23:59:60Z")


class TimeTests(unittest.TestCase):
    def test_normalizes_offset_to_utc(self):
        self.assertEqual(parse_utc("2026-01-01T03:00:00+03:00"),
                         datetime(2026, 1, 1, tzinfo=UTC))

    def test_requires_timezone(self):
        with self.assertRaises(InputError):
            parse_utc("2026-01-01T00:00:00")

    def test_time_grid_includes_nonaligned_endpoint(self):
        start = datetime(2026, 1, 1, tzinfo=UTC)
        result = make_time_grid(start, start + timedelta(seconds=25), Decimal("10"))
        self.assertEqual([int((item - start).total_seconds()) for item in result], [0, 10, 20, 25])

    def test_zero_duration_is_one_sample(self):
        start = datetime(2026, 1, 1, tzinfo=UTC)
        self.assertEqual(make_time_grid(start, start, Decimal("0.5")), [start])

    def test_fractional_microsecond_step_rejected_not_rounded(self):
        with self.assertRaisesRegex(InputError, "микросекунда"):
            step_microseconds("0.0000001")

    def test_excessive_sample_count_rejected_before_allocation(self):
        start = datetime(2026, 1, 1, tzinfo=UTC)
        with self.assertRaisesRegex(InputError, "предел"):
            make_time_grid(start, start + timedelta(seconds=100_001), Decimal("1"))

    def test_naive_datetime_rejected(self):
        with self.assertRaises(InputError):
            make_time_grid(datetime(2026, 1, 1), datetime(2026, 1, 1), Decimal("1"))


if __name__ == "__main__":
    unittest.main()
