
from datetime import datetime
from tinydb import Query
from database import DatabaseConnector
from serializable import Serializable


# Gemeinsame Methoden von Serializable übernehmen
class Reservation(Serializable):

    db_connector = DatabaseConnector().get_table("reservations")

    def __init__(
        self,
        id: int,
        user_id: str,
        device_id: int,
        start_date: datetime,
        end_date: datetime
    ):
        super().__init__(id)
        self.user_id = user_id
        self.device_id = device_id
        self.start_date = start_date
        self.end_date = end_date

    def store_data(self):

        # Prüfen, ob der Zeitraum gültig ist
        if self.start_date >= self.end_date:
            raise ValueError(
                "Das Enddatum muss nach dem Startdatum liegen."
            )

        # Reservierungsdaten für die Datenbank vorbereiten
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "device_id": self.device_id,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat()
        }

        # Reservierung speichern oder aktualisieren
        self.db_connector.upsert(
            data, Query().id == self.id
        )

    @classmethod
    def instantiate_from_dict(cls, data):

        # Gespeicherte Daten wieder in ein Objekt umwandeln
        return cls(
            id=data["id"],
            user_id=data["user_id"],
            device_id=data["device_id"],
            start_date=datetime.fromisoformat(
                data["start_date"]
            ),
            end_date=datetime.fromisoformat(
                data["end_date"]
            )
        )

    def __str__(self):
        return f"Reservierung {self.id} - Gerät {self.device_id}"
