from tinydb import Query
from database import DatabaseConnector
from serializable import Serializable


class User(Serializable):

    db_connector = DatabaseConnector().get_table("users")

    def __init__(self, id: str, name: str):
        super().__init__(id.strip().lower())
        self.name = name.strip()

    def store_data(self):
        if not self.name or not self.id:
            raise ValueError("Bitte alle Felder ausfüllen.")

        if "@" not in self.id:
            raise ValueError("Ungültige E-Mail-Adresse.")

        user_query = Query()

        if self.db_connector.contains(user_query.id == self.id):
            raise ValueError("Nutzer existiert bereits.")

        self.db_connector.insert({
            "id": self.id,
            "name": self.name
        })

    def delete(self):
        devices_table = DatabaseConnector().get_table("devices")

        # Nutzer darf nicht gelöscht werden, solange er
        # für ein Gerät verantwortlich ist.
        if devices_table.contains(
            Query().managed_by_user_id == self.id
        ):
            raise ValueError(
                "Nutzer ist noch für ein Gerät verantwortlich."
            )

        reservations_table = DatabaseConnector().get_table("reservations")

        # Bestehende Reservierungen des Nutzers müssen zuerst gelöscht werden.
        if reservations_table.contains(
            Query().user_id == self.id
        ):
            raise ValueError(
                "Nutzer hat noch bestehende Reservierungen."
            )

        # Wartende Bedarfe dürfen ihre Zuordnung nicht verlieren.
        queue_table = DatabaseConnector().get_table("reservation_queue")
        if queue_table.contains(Query().user_id == self.id):
            raise ValueError("Nutzer hat noch wartende Reservierungsbedarfe.")

        super().delete()

    @classmethod
    def instantiate_from_dict(cls, data):
        return cls(data["id"], data["name"])

    @classmethod
    def find_by_attribute(cls, by_attribute, attribute_value, num_to_return=1):
        if by_attribute == "id":
            attribute_value = attribute_value.strip().lower()

        return super().find_by_attribute(
            by_attribute, attribute_value, num_to_return
        )

    def __str__(self):
        return f"{self.name} ({self.id})"
