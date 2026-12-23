import unittest
from datetime import datetime
from unittest.mock import patch, Mock

from reservation_service import ReservationService


class TestReservationProcessing(unittest.TestCase):
    @patch("reservation_service.ReservationQueue")
    @patch.object(ReservationService, "create_reservation")
    def test_success(self, create, queue_class):
        queue = queue_class.return_value
        queue.peek.return_value = Mock(id=1, user_id="test@mci.edu", device_id=1,
                                       start_date=datetime(2027, 1, 1),
                                       end_date=datetime(2027, 1, 2))
        def save(*args, **kwargs):
            queue.dequeue.assert_not_called()
            return queue.peek.return_value
        create.side_effect = save
        self.assertEqual(ReservationService.process_next_request(1).id, 1)
        queue.dequeue.assert_called_once()

    @patch("reservation_service.ReservationQueue")
    @patch.object(ReservationService, "create_reservation")
    def test_conflict(self, create, queue_class):
        queue = queue_class.return_value
        queue.peek.return_value = Mock()
        create.side_effect = ValueError("Überschneidung")
        with self.assertRaises(ValueError):
            ReservationService.process_next_request(1)
        queue.dequeue.assert_not_called()

    @patch("reservation_service.ReservationQueue")
    def test_empty(self, queue_class):
        queue = queue_class.return_value
        queue.peek.return_value = None
        with self.assertRaises(ValueError):
            ReservationService.process_next_request(1)
        queue.dequeue.assert_not_called()


if __name__ == "__main__":
    unittest.main()
