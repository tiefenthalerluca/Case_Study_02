import unittest
from types import SimpleNamespace

from reservation_queue import ReservationQueue


class TestReservationQueue(unittest.TestCase):
    def setUp(self):
        # Reservierungsbedarfe ohne Datenbank für die Queue testen.
        self.queue = ReservationQueue(1)
        self.first = SimpleNamespace(id=1, device_id=1)
        self.second = SimpleNamespace(id=2, device_id=1)

    def test_fifo_reihenfolge(self):
        self.queue.enqueue(self.first)
        self.queue.enqueue(self.second)
        self.assertIs(self.queue.dequeue(), self.first)
        self.assertIs(self.queue.dequeue(), self.second)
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
            self.queue.enqueue(SimpleNamespace(id=3, device_id=2))
        self.assertEqual(self.queue.size(), 0)

    def test_getrennte_warteschlangen(self):
        other_queue = ReservationQueue(2)
        self.queue.enqueue(self.first)
        other = SimpleNamespace(id=3, device_id=2)
        other_queue.enqueue(other)
        self.assertIs(other_queue.dequeue(), other)
        self.assertIs(self.queue.dequeue(), self.first)

    def test_nach_entnahme_erneut_einfuegen(self):
        self.queue.enqueue(self.first)
        self.queue.dequeue()
        self.queue.enqueue(self.second)
        self.assertIs(self.queue.dequeue(), self.second)


if __name__ == "__main__":
    unittest.main()
