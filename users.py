from tinydb import Query
from database import DatabaseConnector


class User:

    db_connector = DatabaseConnector().get_table("users")

    def __init__(self, id: str, name: str):
        self.id = id.strip().lower()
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

        if devices_table.contains(
            Query().managed_by_user_id == self.id
        ):
            raise ValueError(
                "Nutzer ist noch für ein Gerät verantwortlich."
            )

        self.db_connector.remove(Query().id == self.id)

    @classmethod
    def find_all(cls):
        return [
            cls(data["id"], data["name"])
            for data in cls.db_connector.all()
        ]

    @classmethod
    def find_by_attribute(cls, by_attribute, attribute_value):
        if by_attribute == "id":
            attribute_value = attribute_value.strip().lower()

        result = cls.db_connector.get(
            Query()[by_attribute] == attribute_value
        )

        if result is None:
            return None

        return cls(result["id"], result["name"])

    def __str__(self):
        return f"{self.name} ({self.id})"

    def __repr__(self):
        return self.__str__()
