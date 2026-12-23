from datetime import datetime

from devices import Device
from reservations import Reservation
from reservation_queue import ReservationQueue
from users import User


class ReservationService:
    """Prüft Reservierungen und speichert sie über die Klasse Reservation."""

    @staticmethod
    def check_conflict(device_id, start_date, end_date, reservation_id=None):
        # Alle Reservierungen des gewählten Geräts durchsuchen
        for existing in Reservation.find_all():
            if existing.device_id != device_id:
                continue
            if existing.id == reservation_id:
                continue

            # Eine Überschneidung liegt vor, wenn beide Zeiträume sich schneiden
            if start_date < existing.end_date and end_date > existing.start_date:
                return True

        return False

    @staticmethod
    def is_reserved(device_id, date_time):
        # Prüfen, ob das Gerät zu diesem Zeitpunkt reserviert ist
        for reservation in Reservation.find_all():
            # Reservierungen anderer Geräte überspringen
            if reservation.device_id != device_id:
                continue

            # Am Endzeitpunkt ist das Gerät wieder frei
            if reservation.start_date <= date_time < reservation.end_date:
                return True

        # Keine passende Reservierung gefunden
        return False

    @staticmethod
    def validate_request(id, user_id, device_id, start_date, end_date):
        # Eingaben und Zeitraum prüfen
        if not isinstance(id, int) or id <= 0:
            raise ValueError("Ungültige Reservierungsnummer.")

        if not isinstance(start_date, datetime) or not isinstance(end_date, datetime):
            raise ValueError("Bitte gültige Datumswerte eingeben.")

        if start_date >= end_date:
            raise ValueError("Das Enddatum muss nach dem Startdatum liegen.")

        user_id = user_id.strip().lower()
        if User.find_by_attribute("id", user_id) is None:
            raise ValueError("Nutzer existiert nicht.")

        if Device.find_by_attribute("id", device_id) is None:
            raise ValueError("Gerät existiert nicht.")

        if Reservation.find_by_attribute("id", id) is not None:
            raise ValueError("Reservierungsnummer existiert bereits.")

        return Reservation(id, user_id, device_id, start_date, end_date)

    @staticmethod
    def add_request(id, user_id, device_id, start_date, end_date):
        # Ein Bedarf darf auch bei belegtem Gerät warten.
        request = ReservationService.validate_request(id, user_id, device_id, start_date, end_date)
        queue = ReservationQueue(device_id)
        if queue.contains_id(id):
            raise ValueError("Reservierungsnummer ist bereits in der Warteschlange.")
        queue.enqueue(request)

    @staticmethod
    def queue_size(device_id):
        return ReservationQueue(device_id).size()

    @staticmethod
    def process_next_request(device_id):
        queue = ReservationQueue(device_id)
        request = queue.peek()
        if request is None:
            raise ValueError("Die Warteschlange ist leer.")

        # Erst speichern, dann den Bedarf entfernen.
        reservation = ReservationService.create_reservation(
            request.id, request.user_id, request.device_id,
            request.start_date, request.end_date, from_queue=True
        )
        queue.dequeue()
        return reservation

    @staticmethod
    def create_reservation(id, user_id, device_id, start_date, end_date, from_queue=False):
        reservation = ReservationService.validate_request(id, user_id, device_id, start_date, end_date)
        if not from_queue and ReservationQueue(device_id).contains_id(id):
            raise ValueError("Reservierungsnummer ist bereits in der Warteschlange.")
        if ReservationService.check_conflict(device_id, start_date, end_date):
            raise ValueError("Das Gerät ist in diesem Zeitraum bereits reserviert.")

        reservation.store_data()
        return reservation

    @staticmethod
    def get_reservations(device_id):
        # Nur Reservierungen des Geräts anzeigen, sortiert nach Beginn
        reservations = [
            reservation for reservation in Reservation.find_all()
            if reservation.device_id == device_id
        ]
        return sorted(reservations, key=lambda reservation: reservation.start_date)

    @staticmethod
    def delete_reservation(reservation_id):
        reservation = Reservation.find_by_attribute("id", reservation_id)
        if reservation is None:
            raise ValueError("Reservierung existiert nicht.")

        reservation.delete()
