from typing import Any

from AppCore.Models.Codable import Codable


class MatchResourceDeploymentSettings(Codable):
    def __init__(self,
                 csv_mapper_file_path: str | None = None,
                 csv_header_key_card_name: str | None = None,
                 csv_header_key_card_subtitle: str | None = None,
                 csv_header_key_custom_asset_file_name: str | None = None):
        self.csv_mapper_file_path = csv_mapper_file_path
        self.csv_header_key_card_name = csv_header_key_card_name
        self.csv_header_key_card_subtitle = csv_header_key_card_subtitle
        self.csv_header_key_custom_asset_file_name = csv_header_key_custom_asset_file_name

    class Keys:
        CSV_MAPPER_FILE_PATH = 'csv_mapper_file_path'
        CSV_HEADER_KEY_CARD_NAME = 'csv_header_key_card_name'
        CSV_HEADER_KEY_CARD_SUBTITLE = 'csv_header_key_card_subtitle'
        CSV_HEADER_KEY_CUSTOM_ASSET_FILE_NAME = 'csv_header_key_custom_asset_file_name'

    def to_data(self) -> dict[str, Any]:
        return {
            self.Keys.CSV_MAPPER_FILE_PATH: self.csv_mapper_file_path,
            self.Keys.CSV_HEADER_KEY_CARD_NAME: self.csv_header_key_card_name,
            self.Keys.CSV_HEADER_KEY_CARD_SUBTITLE: self.csv_header_key_card_subtitle,
            self.Keys.CSV_HEADER_KEY_CUSTOM_ASSET_FILE_NAME: self.csv_header_key_custom_asset_file_name
        }

    @classmethod
    def from_json(cls, json: dict[str, Any]):
        return cls(
            csv_mapper_file_path=json.get(cls.Keys.CSV_MAPPER_FILE_PATH),
            csv_header_key_card_name=json.get(cls.Keys.CSV_HEADER_KEY_CARD_NAME),
            csv_header_key_card_subtitle=json.get(
                cls.Keys.CSV_HEADER_KEY_CARD_SUBTITLE),
            csv_header_key_custom_asset_file_name=json.get(cls.Keys.CSV_HEADER_KEY_CUSTOM_ASSET_FILE_NAME)
        )

    @classmethod
    def default(cls):
        return cls()

    def set_csv_header_key_card_name(self, value: str):
        self.csv_header_key_card_name = value

    def set_csv_header_key_card_subtitle(self, value: str):
        self.csv_header_key_card_subtitle = value

    def set_csv_header_key_custom_asset_file_name(self, value: str):
        self.csv_header_key_custom_asset_file_name = value