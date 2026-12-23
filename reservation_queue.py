from tinydb import Query
from database import DatabaseConnector
from reservations import Reservation


class ReservationQueue:
    def __init__(self, device_id):
        # Wartende Bedarfe getrennt von bestätigten Reservierungen speichern.
        self.device_id = device_id
        self._table = DatabaseConnector().get_table("reservation_queue")

    def contains_id(self, reservation_id):
        # Reservierungsnummern müssen auch geräteübergreifend eindeutig sein.
        return self._table.contains(Query().id == reservation_id)

    def enqueue(self, reservation):
        # Nur Reservierungsbedarfe für dieses Gerät aufnehmen.
        if reservation.device_id != self.device_id:
            raise ValueError("Reservierung gehört zu einem anderen Gerät.")

        self._table.insert({
            "id": reservation.id,
            "user_id": reservation.user_id,
            "device_id": reservation.device_id,
            "start_date": reservation.start_date.isoformat(),
            "end_date": reservation.end_date.isoformat()
        })

    def peek(self):
        # Ältesten Bedarf lesen, ohne ihn zu löschen.
        requests = self._table.search(Query().device_id == self.device_id)
        if not requests:
            return None
        first = min(requests, key=lambda request: request.doc_id)
        return Reservation.instantiate_from_dict(first)

    def dequeue(self):
        requests = self._table.search(Query().device_id == self.device_id)
        if not requests:
            return None

        # Die kleinste Dokument-ID ist der älteste Eintrag.
        first = min(requests, key=lambda request: request.doc_id)
        reservation = Reservation.instantiate_from_dict(first)

        # Nur den entnommenen Bedarf aus der Datenbank löschen.
        self._table.remove(doc_ids=[first.doc_id])
        return reservation

    def size(self):
        return self._table.count(Query().device_id == self.device_id)
