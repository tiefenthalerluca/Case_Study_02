from datetime import datetime
from tinydb import Query
from database import DatabaseConnector
from serializable import Serializable


class MaintenancePlan(Serializable):

    db_connector = DatabaseConnector().get_table("maintenance")

    def __init__(self, device_id, first_maintenance, interval_days, cost):
        # Pro Gerät gibt es einen Wartungsplan mit der Geräte-ID
        super().__init__(device_id)
        self.device_id = device_id
        self.first_maintenance = first_maintenance
        self.interval_days = interval_days
        self.cost = cost

    def store_data(self):
        # Nur gültige Werte speichern
        if not isinstance(self.first_maintenance, datetime):
            raise ValueError("Ungültiges Wartungsdatum.")
        if not isinstance(self.interval_days, int) or self.interval_days <= 0:
            raise ValueError("Das Wartungsintervall muss größer als 0 sein.")
        if not isinstance(self.cost, (int, float)) or self.cost < 0:
            raise ValueError("Die Wartungskosten dürfen nicht negativ sein.")

        self.db_connector.upsert({
            "id": self.id,
            "device_id": self.device_id,
            "first_maintenance": self.first_maintenance.isoformat(),
            "interval_days": self.interval_days,
            "cost": self.cost
        }, Query().id == self.id)

    @classmethod
    def instantiate_from_dict(cls, data):
        # Daten aus der Datenbank wieder in einen Plan umwandeln
        return cls(
            device_id=data["device_id"],
            first_maintenance=datetime.fromisoformat(data["first_maintenance"]),
            interval_days=data["interval_days"],
            cost=data["cost"]
        )

    def __str__(self):
        return f"Wartungsplan für Gerät {self.device_id}"
