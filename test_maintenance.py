import unittest
from datetime import date, datetime
from unittest.mock import patch

from tinydb import TinyDB
from tinydb.storages import MemoryStorage

from devices import Device
from maintenance import MaintenancePlan
from maintenance_service import MaintenanceService


class TestMaintenance(unittest.TestCase):

    def setUp(self):
        # Die Tests benutzen eine eigene Datenbank nur im Speicher
        self.db = TinyDB(storage=MemoryStorage)
        self.old_table = MaintenancePlan.db_connector
        MaintenancePlan.db_connector = self.db.table("maintenance")
        self.device = Device.__new__(Device)
        self.device.id = 1
        self.device.end_of_life = datetime(2027, 1, 1)
        self.device_patch = patch.object(
            Device, "find_by_attribute",
            side_effect=lambda name, value: self.device if value == 1 else None
        )
        self.device_patch.start()

    def tearDown(self):
        MaintenancePlan.db_connector = self.old_table
        self.device_patch.stop()
        self.db.close()

    def save(self, first=datetime(2026, 1, 15), interval=90, cost=120.0):
        return MaintenanceService.save_plan(1, first, interval, cost)

    def test_speichern_und_laden(self):
        self.save()
        plan = MaintenancePlan.find_by_attribute("id", 1)
        self.assertEqual(plan.interval_days, 90)
        self.assertEqual(plan.cost, 120.0)

    def test_plan_aendern(self):
        self.save()
        self.save(datetime(2026, 2, 1), 30, 50.0)
        self.assertEqual(len(MaintenancePlan.find_all()), 1)
        self.assertEqual(MaintenancePlan.find_all()[0].interval_days, 30)

    def test_unbekanntes_geraet(self):
        with self.assertRaises(ValueError):
            MaintenanceService.save_plan(2, datetime(2026, 1, 15), 90, 100)

    def test_ungueltiges_intervall(self):
        for interval in (0, -1):
            with self.subTest(interval=interval), self.assertRaises(ValueError):
                self.save(interval=interval)

    def test_negative_kosten(self):
        with self.assertRaises(ValueError):
            self.save(cost=-1)

    def test_naechste_wartung_vor_start(self):
        self.save()
        self.assertEqual(MaintenanceService.next_maintenance(1, date(2026, 1, 1)), date(2026, 1, 15))

    def test_naechste_wartung_am_termin(self):
        self.save()
        self.assertEqual(MaintenanceService.next_maintenance(1, date(2026, 1, 15)), date(2026, 1, 15))

    def test_naechste_wartung_nach_start(self):
        self.save()
        self.assertEqual(MaintenanceService.next_maintenance(1, date(2026, 3, 1)), date(2026, 4, 15))

    def test_lebensende_wird_beachtet(self):
        self.save()
        self.device.end_of_life = datetime(2026, 4, 15)
        self.assertIsNone(MaintenanceService.next_maintenance(1, date(2026, 2, 1)))

    def test_keine_wartung_ohne_plan(self):
        self.assertIsNone(MaintenanceService.next_maintenance(1, date(2026, 1, 1)))

    def test_kosten_quartale(self):
        self.save()
        self.assertEqual(MaintenanceService.cost_per_quarter(2026, 1), 120.0)
        self.assertEqual(MaintenanceService.cost_per_quarter(2026, 2), 120.0)

    def test_mehrere_wartungen_im_quartal(self):
        self.save(interval=30, cost=40.0)
        self.assertEqual(MaintenanceService.cost_per_quarter(2026, 1), 120.0)

    def test_kein_termin_nach_lebensende(self):
        self.save(interval=30, cost=40.0)
        self.device.end_of_life = datetime(2026, 3, 1)
        self.assertEqual(MaintenanceService.cost_per_quarter(2026, 1), 80.0)

    def test_plan_verschieben(self):
        self.save()
        self.save(first=datetime(2026, 2, 1))
        self.assertEqual(MaintenanceService.next_maintenance(1, date(2026, 1, 1)), date(2026, 2, 1))

    def test_quartal_ungueltig(self):
        with self.assertRaises(ValueError):
            MaintenanceService.cost_per_quarter(2026, 5)

    def test_jahr_ungueltig(self):
        with self.assertRaises(ValueError):
            MaintenanceService.cost_per_quarter(9999, 4)


if __name__ == "__main__":
    unittest.main()
