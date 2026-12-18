
from abc import ABC, abstractmethod
from tinydb import Query


class Serializable(ABC):

    db_connector = None

    def __init__(self, id):
        self.id = id

    @abstractmethod
    def store_data(self):
        pass

    @classmethod
    @abstractmethod
    def instantiate_from_dict(cls, data):
        pass

    def delete(self):
        self.db_connector.remove(Query().id == self.id)

    @classmethod
    def find_all(cls):
        return [
            cls.instantiate_from_dict(data)
            for data in cls.db_connector.all()
        ]

    @classmethod
    def find_by_attribute(
        cls, by_attribute, attribute_value, num_to_return=1
    ):
        result = cls.db_connector.search(
            Query()[by_attribute] == attribute_value
        )

        if not result:
            return None

        objects = [
            cls.instantiate_from_dict(data)
            for data in result[:num_to_return]
        ]

        if num_to_return > 1:
            return objects

        return objects[0]

    @abstractmethod
    def __str__(self):
        pass

    def __repr__(self):
        return self.__str__()
