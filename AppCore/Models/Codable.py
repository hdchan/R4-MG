from typing import Any, Generic, TypeVar

T = TypeVar("T")
class Encodable:
    def to_data(self) -> dict[str, Any]:
        raise NotImplementedError

class Decodable(Generic[T]):
    @classmethod
    def from_json(cls, json: dict[str, Any]) -> T | None:
        raise NotImplementedError

    @classmethod
    def default(cls) -> T:
        raise NotImplementedError

class Codable(Decodable, Encodable):
    pass