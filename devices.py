from datetime import datetime
from tinydb import Query
from database import DatabaseConnector
from users import User


class Device:

    db_connector = DatabaseConnector().get_table("devices")

    def __init__(
        self,
        id: int,
        name: str,
        responsible_person: User,
        end_of_life: datetime,
        creation_date=None,
        last_update=None,
        is_active=True
    ):
        self.id = id
        self.name = name.strip()
        self.responsible_person = responsible_person
        self.end_of_life = end_of_life
        self.is_active = is_active

        self.__creation_date = creation_date or datetime.now()
        self.__last_update = last_update or self.__creation_date

    @property
    def creation_date(self):
        return self.__creation_date

    @property
    def last_update(self):
        return self.__last_update

    @property
    def managed_by_user_id(self):
        return self.responsible_person.id

    def validate(self):
        if not isinstance(self.id, int) or self.id <= 0:
            raise ValueError("Ungültige Inventarnummer.")

        if not self.name:
            raise ValueError("Bitte Gerätenamen eingeben.")

        if not isinstance(self.end_of_life, datetime):
            raise ValueError("Ungültiges Lebensende.")

        if not isinstance(self.responsible_person, User):
            raise ValueError("Bitte einen Nutzer zuweisen.")

        if User.find_by_attribute(
            "id", self.responsible_person.id
        ) is None:
            raise ValueError("Nutzer existiert nicht.")

    def store_data(self):
        self.validate()

        table = self.db_connector
        device_query = Query()

        existing = table.get(device_query.id == self.id)

        if existing is not None:
            self.__creation_date = datetime.fromisoformat(
                existing["creation_date"]
            )

        self.__last_update = datetime.now()

        data = {
            "id": self.id,
            "name": self.name,
            "managed_by_user_id": self.managed_by_user_id,
            "creation_date": self.creation_date.isoformat(),
            "last_update": self.last_update.isoformat(),
            "end_of_life": self.end_of_life.isoformat(),
            "is_active": self.is_active
        }

        table.upsert(data, device_query.id == self.id)

    def delete(self):
        self.db_connector.remove(Query().id == self.id)

    def set_managed_by_user_id(self, managed_by_user_id: str):
        user = User.find_by_attribute(
            "id", managed_by_user_id
        )

        if user is None:
            raise ValueError("Nutzer existiert nicht.")

        self.responsible_person = user

    @classmethod
    def instantiate_from_dict(cls, data):
        user = User.find_by_attribute(
            "id", data["managed_by_user_id"]
        )

        if user is None:
            raise ValueError(
                "Verantwortlicher Nutzer wurde nicht gefunden."
            )

        return cls(
            id=data["id"],
            name=data["name"],
            responsible_person=user,
            end_of_life=datetime.fromisoformat(
                data["end_of_life"]
            ),
            creation_date=datetime.fromisoformat(
                data["creation_date"]
            ),
            last_update=datetime.fromisoformat(
                data["last_update"]
            ),
            is_active=data["is_active"]
        )

    @classmethod
    def find_all(cls):
        data = cls.db_connector.all()

        return [
            cls.instantiate_from_dict(item)
            for item in data
        ]

    @classmethod
    def find_by_attribute(
        cls, by_attribute, attribute_value, num_to_return=1
    ):
        if by_attribute == "device_name":
            by_attribute = "name"

        if isinstance(attribute_value, datetime):
            attribute_value = attribute_value.isoformat()

        result = cls.db_connector.search(
            Query()[by_attribute] == attribute_value
        )

        if not result:
            return None

        devices = [
            cls.instantiate_from_dict(data)
            for data in result[:num_to_return]
        ]

        if num_to_return > 1:
            return devices

        return devices[0]

    def __str__(self):
        return f"{self.id} - {self.name}"

    def __repr__(self):
        return self.__str__()
