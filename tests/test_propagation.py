from __future__ import annotations

import unittest
from datetime import datetime, timezone

from sgp4_part1.errors import DependencyError
from sgp4_part1.propagation import SGP4Propagator
from sgp4_part1.tle import parse_tle

LINE1 = "1 00005U 58002B   00179.78495062  .00000023  00000-0  28098-4 0  4753"
LINE2 = "2 00005  34.2682 348.7242 1859667 331.7664  19.3264 10.82419157413667"


class SGP4VerificationTests(unittest.TestCase):
    def test_vallado_reference_state_at_tle_epoch(self):
        try:
            propagator = SGP4Propagator(parse_tle(LINE1 + "\n" + LINE2))
        except DependencyError:
            self.skipTest("Установите проект: python -m pip install -e .")
        epoch = datetime(2000, 6, 27, 18, 50, 19, 733568, tzinfo=timezone.utc)
        state = propagator.propagate(epoch)
        expected_position = (7022.46529266, -1400.08296755, 0.03995155)
        expected_velocity = (1.893841015, 6.405893759, 4.534807250)
        for actual, expected in zip(state.position_km, expected_position):
            self.assertAlmostEqual(actual, expected, places=5)
        for actual, expected in zip(state.velocity_km_s, expected_velocity):
            self.assertAlmostEqual(actual, expected, places=7)


if __name__ == "__main__":
    unittest.main()
