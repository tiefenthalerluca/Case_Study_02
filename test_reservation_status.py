import unittest
from datetime import datetime
from unittest.mock import patch

from reservation_service import ReservationService
from reservations import Reservation


class TestReservationStatus(unittest.TestCase):

    def setUp(self):
        # Zwei Geräte und eine Reservierung als Testdaten
        self.reservation = Reservation(
            id=1,
            user_id="test@mci.edu",
            device_id=1,
            start_date=datetime(2026, 12, 21, 9),
            end_date=datetime(2026, 12, 21, 11)
        )
        self.patcher = patch.object(Reservation, "find_all", return_value=[self.reservation])
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()

    def test_vor_dem_start_frei(self):
        self.assertFalse(ReservationService.is_reserved(1, datetime(2026, 12, 21, 8)))

    def test_genau_am_start_reserviert(self):
        self.assertTrue(ReservationService.is_reserved(1, datetime(2026, 12, 21, 9)))

    def test_waehrend_reservierung(self):
        self.assertTrue(ReservationService.is_reserved(1, datetime(2026, 12, 21, 10)))

    def test_genau_am_ende_frei(self):
        self.assertFalse(ReservationService.is_reserved(1, datetime(2026, 12, 21, 11)))

    def test_nach_dem_ende_frei(self):
        self.assertFalse(ReservationService.is_reserved(1, datetime(2026, 12, 21, 12)))

    def test_anderes_geraet_frei(self):
        self.assertFalse(ReservationService.is_reserved(2, datetime(2026, 12, 21, 10)))

    def test_keine_reservierungen(self):
        with patch.object(Reservation, "find_all", return_value=[]):
            self.assertFalse(ReservationService.is_reserved(1, datetime(2026, 12, 21, 10)))


if __name__ == "__main__":
    unittest.main()
