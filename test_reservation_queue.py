import unittest
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from tinydb import TinyDB
from database import DatabaseConnector
from reservation_queue import ReservationQueue
from reservations import Reservation


class TestReservationQueue(unittest.TestCase):
    def setUp(self):
        # Eine eigene Datenbankdatei für jeden Test verwenden.
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "test_database.json"
        self.db = TinyDB(self.path)
        self.addCleanup(lambda: self.db.close())

        self.connector = DatabaseConnector()
        connector_patch = patch.object(self.connector, "db", self.db)
        connector_patch.start()
        self.addCleanup(connector_patch.stop)

        reservation_patch = patch.object(
            Reservation, "db_connector", self.db.table("reservations")
        )
        reservation_patch.start()
        self.addCleanup(reservation_patch.stop)

        self.queue = ReservationQueue(1)
        self.first = self.create_request(1, 1, 12)
        self.second = self.create_request(2, 1, 9)

    def create_request(self, id, device_id, hour):
        return Reservation(
            id, "test@mci.edu", device_id,
            datetime(2027, 1, 10, hour), datetime(2027, 1, 10, hour + 1)
        )

    def reopen_database(self):
        # Datenbank schließen und wie nach einem Neustart öffnen.
        self.db.close()
        self.db = TinyDB(self.path)
        self.connector.db = self.db
        Reservation.db_connector = self.db.table("reservations")
        self.queue = ReservationQueue(1)

    def test_fifo_reihenfolge(self):
        self.queue.enqueue(self.first)
        self.queue.enqueue(self.second)
        self.assertEqual(self.queue.dequeue().id, self.first.id)
        self.assertEqual(self.queue.dequeue().id, self.second.id)
        self.assertEqual(self.queue.size(), 0)

    def test_leere_warteschlange(self):
        self.assertIsNone(self.queue.dequeue())
        self.assertEqual(self.queue.size(), 0)

    def test_groesse(self):
        self.queue.enqueue(self.first)
        self.assertEqual(self.queue.size(), 1)
        self.queue.enqueue(self.second)
        self.assertEqual(self.queue.size(), 2)
        self.queue.dequeue()
        self.assertEqual(self.queue.size(), 1)

    def test_falsches_geraet(self):
        with self.assertRaises(ValueError):
            self.queue.enqueue(self.create_request(3, 2, 10))
        self.assertEqual(self.queue.size(), 0)

    def test_getrennte_warteschlangen(self):
        other_queue = ReservationQueue(2)
        self.queue.enqueue(self.first)
        other_queue.enqueue(self.create_request(3, 2, 10))
        self.reopen_database()
        other_queue = ReservationQueue(2)
        self.assertEqual(other_queue.size(), 1)
        self.assertEqual(other_queue.dequeue().id, 3)
        self.assertEqual(self.queue.dequeue().id, self.first.id)

    def test_nach_entnahme_erneut_einfuegen(self):
        self.queue.enqueue(self.first)
        self.queue.dequeue()
        self.queue.enqueue(self.second)
        self.assertEqual(self.queue.dequeue().id, self.second.id)

    def test_speichern_und_laden(self):
        self.queue.enqueue(self.first)
        self.queue.enqueue(self.second)
        self.reopen_database()
        self.assertEqual(self.queue.size(), 2)
        loaded = self.queue.dequeue()
        self.assertIsInstance(loaded, Reservation)
        self.assertEqual(vars(loaded), vars(self.first))
        self.assertEqual(self.queue.dequeue().id, self.second.id)

    def test_entfernen_bleibt_gespeichert(self):
        self.queue.enqueue(self.first)
        self.queue.enqueue(self.second)
        self.queue.dequeue()
        self.reopen_database()
        self.assertEqual(self.queue.size(), 1)
        self.assertEqual(self.queue.dequeue().id, self.second.id)
        self.reopen_database()
        self.assertIsNone(self.queue.dequeue())

    def test_getrennt_von_bestaetigten_reservierungen(self):
        self.first.store_data()
        self.queue.enqueue(self.first)
        self.queue.enqueue(self.second)
        self.assertEqual(len(Reservation.find_all()), 1)
        self.queue.dequeue()
        self.assertEqual(Reservation.find_all()[0].id, self.first.id)
        self.assertEqual(self.queue.size(), 1)

    def test_gleiche_reservierungsnummer(self):
        self.queue.enqueue(self.first)
        self.queue.enqueue(self.create_request(self.first.id, 1, 8))
        self.assertEqual(self.queue.dequeue().start_date.hour, 12)
        self.assertEqual(self.queue.dequeue().start_date.hour, 8)


if __name__ == "__main__":
    unittest.main()
