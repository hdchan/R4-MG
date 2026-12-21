from typing import Any, Generic, TypeVar

T = TypeVar("T")
class Encodable:
    def to_data(self) -> dict[str, Any]:
        raise Exception

class Decodable(Generic[T]):
    @classmethod
    def from_json(cls, json: dict[str, Any]) -> T | None:
        raise Exception

class Codable(Decodable, Encodable):
    pass