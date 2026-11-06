
import copy

from AppCore.Config import Configuration, ConfigurationManager, MutableConfiguration
from AppUI.Models import (
    DraftListStyleSheet,
    PlayerStandingsListStyleSheet,
    WindowDimensions,
    MatchResourceDeploymentSettings
)


class AppUIConfiguration():
    
    def __init__(self, configuration: MutableConfiguration):
        super().__init__()
        self._configuration = configuration
        
    class Keys:
        DRAFT_LIST_STYLES = 'draft_list_styles'
        MATCH_TO_CUSTOM_ASSET_MAP_FILE_KEY = 'matches_card_to_custom_asset_mapper_file'
        MATCH_RESOURCE_DEPLOYMENT_SETTINGS = 'match_resource_deployment_settings'
        MELEE_GG_CLIENT_ID = 'melee_gg_client_id'
        MELEE_GG_CLIENT_SECRET = 'melee_gg_client_secret'
        PLAYER_STANDINGS_LIST_STYLES = 'player_standings_list_styles'
        PLAYER_STANDINGS_COUNT = 'player_standings_count'
        PLAYER_STANDINGS_HEADER_TEXT = 'player_standings_header_text'
        WINDOW_DIMENSIONS = 'window_dimensions'
    
    @property
    def core_configuration(self) -> Configuration:
        return self._configuration
    
    @property
    def core_mutable_configuration(self) -> MutableConfiguration:
        return self._configuration
    
    @property
    def draft_list_styles(self) -> DraftListStyleSheet:
        styles_json = self._configuration.configuration_for_key(self.Keys.DRAFT_LIST_STYLES)
        if styles_json is not None:
            return DraftListStyleSheet.from_json(styles_json)
        return DraftListStyleSheet.default_style()

    @property
    def match_to_custom_asset_map_file(self) -> str | None:
        return self._configuration.configuration_for_key(self.Keys.MATCH_TO_CUSTOM_ASSET_MAP_FILE_KEY)

    @property
    def match_resource_deployment_settings(self) -> MatchResourceDeploymentSettings | None:
        return self._configuration.configuration_decoded_for_key(self.Keys.MATCH_RESOURCE_DEPLOYMENT_SETTINGS, MatchResourceDeploymentSettings)

    @property
    def melee_gg_client_id(self) -> bytes | None:
        return self._configuration.configuration_for_key(self.Keys.MELEE_GG_CLIENT_ID)
    
    @property
    def melee_gg_client_secret(self) -> bytes | None:
        return self._configuration.configuration_for_key(self.Keys.MELEE_GG_CLIENT_SECRET)

    @property
    def player_standings_list_styles(self) -> PlayerStandingsListStyleSheet:
        styles_json = self._configuration.configuration_for_key(self.Keys.PLAYER_STANDINGS_LIST_STYLES)
        if styles_json is not None:
            return PlayerStandingsListStyleSheet.from_json(styles_json)
        return PlayerStandingsListStyleSheet.default_style()

    @property
    def player_standings_count(self) -> int:
        count = self._configuration.configuration_for_key(self.Keys.PLAYER_STANDINGS_COUNT)
        if count is None or count < 0:
            return 8
        return count
    
    @property
    def player_standings_header_text(self) -> str:
        text = self._configuration.configuration_for_key(self.Keys.PLAYER_STANDINGS_HEADER_TEXT)
        if text is None:
            return "Player Standings"
        return text
    
    @property
    def window_dimensions(self) -> WindowDimensions:
        json = self._configuration.configuration_for_key(self.Keys.WINDOW_DIMENSIONS)
        if json is not None:
            return WindowDimensions.from_json(json)
        return WindowDimensions.default()
    
class MutableAppUIConfiguration(AppUIConfiguration):
    def set_draft_list_styles(self, value: DraftListStyleSheet):
        self._configuration.set_encodable_configuration_for_key(self.Keys.DRAFT_LIST_STYLES, value)

    def set_match_to_custom_asset_map_file(self, value: str | None):
        self._configuration.set_configuration_for_key(self.Keys.MATCH_TO_CUSTOM_ASSET_MAP_FILE_KEY, value)

    def set_match_resource_deployment_settings(self, value: MatchResourceDeploymentSettings):
        self._configuration.set_encodable_configuration_for_key(self.Keys.MATCH_RESOURCE_DEPLOYMENT_SETTINGS, value)

    def set_melee_gg_client_id(self, value: bytes):
        self._configuration.set_configuration_for_key(self.Keys.MELEE_GG_CLIENT_ID, value)

    def set_melee_gg_client_secret(self, value: bytes):
        self._configuration.set_configuration_for_key(self.Keys.MELEE_GG_CLIENT_SECRET, value)

    def set_player_standings_list_styles(self, value: PlayerStandingsListStyleSheet):
        self._configuration.set_encodable_configuration_for_key(self.Keys.PLAYER_STANDINGS_LIST_STYLES, value)

    def set_player_standings_count(self, value: int):
        self._configuration.set_configuration_for_key(self.Keys.PLAYER_STANDINGS_COUNT, value)
        
    def set_player_standings_header_text(self, value: str):
        self._configuration.set_configuration_for_key(self.Keys.PLAYER_STANDINGS_HEADER_TEXT, value)
        
    def set_window_dimensions(self, value: WindowDimensions):
        self._configuration.set_encodable_configuration_for_key(self.Keys.WINDOW_DIMENSIONS, value)

class AppUIConfigurationManager:
    def __init__(self, configuration_manager: ConfigurationManager):
        super().__init__()
        self._configuration_manager = configuration_manager
    
    @property
    def configuration(self) -> AppUIConfiguration:
        return self.mutable_configuration()
    
    def mutable_configuration(self) -> MutableAppUIConfiguration:
        return MutableAppUIConfiguration(copy.deepcopy(self._configuration_manager.mutable_configuration()))
    
    def save_configuration(self, new_configuration: MutableAppUIConfiguration):
        print('saving app UI configuration')
        self._configuration_manager.save_configuration(new_configuration.core_mutable_configuration)