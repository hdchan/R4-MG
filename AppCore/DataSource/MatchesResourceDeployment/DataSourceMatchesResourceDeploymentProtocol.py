
from typing import Any

from AppCore.Models import DeploymentCardResource, SearchConfiguration
from AppCore.Models.Codable import Codable


class Competitor:
    @property
    def name(self) -> str:
        raise NotImplementedError

    @property
    def competitor_description(self) -> str:
        raise NotImplementedError

    @property
    def search_config(self) -> list[SearchConfiguration]:
        raise NotImplementedError


class Match:
    def __init__(self):
        pass

    @property
    def table(self) -> str | None:
        raise NotImplementedError

    @property
    def match_description(self) -> str:
        raise NotImplementedError

    @property
    def competitors(self) -> list[Competitor]:
        raise NotImplementedError


class PlayerResourceDeploymentMap(Codable):
    class Keys:
        DEPLOYMENT_SOURCE_FILE_PATHS = 'deployment_source_file_paths'

    def __init__(self, deployment_source_file_paths: list[str | None]):
        self._deployment_source_file_paths = deployment_source_file_paths

    def to_data(self) -> dict[str, Any]:
        return {
            self.Keys.DEPLOYMENT_SOURCE_FILE_PATHS: self._deployment_source_file_paths
        }

    @classmethod
    def from_json(cls, json: dict[str, Any]):
        deployment_source_file_paths = json[PlayerResourceDeploymentMap.Keys.DEPLOYMENT_SOURCE_FILE_PATHS]
        return cls(deployment_source_file_paths=deployment_source_file_paths)

    @classmethod
    def default(cls):
        return cls([])

    @property
    def deployment_source_file_paths(self) -> list[str | None]:
        return self._deployment_source_file_paths


class MatchResourceDeploymentMap(Codable):
    class Keys:
        MATCH_RESOURCE_NAME = 'match_resource_name'
        PLAYER_RESOURCES = 'player_resources'

    def __init__(self, player_resources: list[PlayerResourceDeploymentMap]):
        # self._match_resource_name = match_resource_name
        self._player_resources = player_resources

    def to_data(self) -> dict[str, Any]:
        return {
            # self.Keys.MATCH_RESOURCE_NAME: self._match_resource_name,
            self.Keys.PLAYER_RESOURCES: [x.to_data()
                                         for x in self._player_resources]
        }

    @classmethod
    def from_json(cls, json: dict[str, Any]):
        # match_resource_name = json[MatchResourceDeploymentMap.Keys.MATCH_RESOURCE_NAME]
        player_resources_json = json[MatchResourceDeploymentMap.Keys.PLAYER_RESOURCES]
        player_resources = [PlayerResourceDeploymentMap.from_json(
            x) for x in player_resources_json]
        return cls(
            player_resources=player_resources)

    @classmethod
    def default(cls):
        return cls([])

    @property
    def player_resources(self) -> list[PlayerResourceDeploymentMap]:
        return self._player_resources

    @property
    def match_resource_name(self) -> str:
        return self._match_resource_name


class MatchDeploymentConfiguration(Codable):
    class Keys:
        MATCH_RESOURCES = 'match_resources'

    def __init__(self,
                 match_resources: list[MatchResourceDeploymentMap]):
        self._match_resources = match_resources

    def to_data(self) -> dict[str, Any]:
        return {
            self.Keys.MATCH_RESOURCES: [x.to_data()
                                        for x in self._match_resources]
        }

    @classmethod
    def from_json(cls, json: dict[str, Any]):
        match_resources_json = json[MatchDeploymentConfiguration.Keys.MATCH_RESOURCES]
        match_resources = [MatchResourceDeploymentMap.from_json(
            x) for x in match_resources_json]
        return cls(match_resources=match_resources)

    @classmethod
    def default(cls):
        return cls([])

    @property
    def match_resources(self) -> list[MatchResourceDeploymentMap]:
        return self._match_resources

    def add_match_deployment_map(self, match_deployment_map: MatchResourceDeploymentMap):
        self._match_resources.append(match_deployment_map)

    def delete_match_deployment_map(self, index: int):
        self._match_resources.pop(index)


class DataSourceMatchesResourceDeploymentProtocol:

    @property
    def match_list(self) -> list[Match]:
        return []

    def retrieve_matches_list(self):
        raise NotImplementedError

    def deployment_string_for_index_path(self, index_path: list[int]) -> str | None:
        raise NotImplementedError
    
    def deployment_resource_for_index_path(self, index_path: list[int]) -> DeploymentCardResource | None:
        raise NotImplementedError

    def unstage_match_resource(self, index: int):
        raise NotImplementedError

    def stage_match_resource(self, match_resource: Match, index: int):
        raise NotImplementedError

    def publish(self):
        raise NotImplementedError

    def add_new_match_configuration(self):
        raise NotImplementedError

    def delete_match_configuration(self, index: int):
        raise NotImplementedError

    def save_deployment_configuration(self, deployment_card_resource: DeploymentCardResource | None, index_path: list[int]):
        raise NotImplementedError


class DataSourceMatchesResourceDeploymentProviding:
    @property
    def data_source_matches(self) -> DataSourceMatchesResourceDeploymentProtocol:
        raise NotImplementedError
