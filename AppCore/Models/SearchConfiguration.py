from typing import Any
from uuid import UUID, uuid4


class SearchConfiguration:
    def __init__(self):
        self.search_id: UUID = uuid4()
        self.card_name: str = ""
        self.metadata: dict[str, Any] = {}

    def __eq__(self, other):  # type: ignore
        if not isinstance(other, SearchConfiguration):
            # don't attempt to compare against unrelated types
            raise NotImplementedError

        return (self.search_id == other.search_id)

    def __hash__(self):
        return hash(self.search_id)

    def __str__(self):
        return f"""
        search_id: {self.search_id},
        card_name: {self.card_name},
        metadata: {self.metadata}
        """

    class Keys:
        CARD_NAME = 'card_name'
        METADATA = 'metadata'

    def to_data(self) -> dict[str, Any]:
        return {
            self.Keys.CARD_NAME: self.card_name,
            self.Keys.METADATA: self.metadata
        }

    @classmethod
    def from_json(cls, json: dict[str, Any]):
        obj = cls.__new__(cls)
        super(SearchConfiguration, obj).__init__()
        obj.card_name = json[SearchConfiguration.Keys.CARD_NAME]
        obj.metadata = json[SearchConfiguration.Keys.METADATA]
        return obj
