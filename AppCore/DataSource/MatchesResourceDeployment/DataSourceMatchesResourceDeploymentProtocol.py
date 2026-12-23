
from AppCore.Models import SearchConfiguration
from AppCore.Models.Codable import Codable
from typing import Any
from AppCore.Models import DeploymentCardResource

class Competitor:
    @property
    def name(self) -> str:
        raise Exception

    @property
    def search_config(self) -> list[SearchConfiguration]:
        raise Exception


class Match:
    def __init__(self):
        pass

    @property
    def table(self) -> str | None:
        raise Exception

    @property
    def match_description(self) -> str:
        raise Exception

    @property
    def competitors(self) -> list[Competitor]:
        raise Exception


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

    @property
    def match_resources(self) -> list[MatchResourceDeploymentMap]:
        return self._match_resources

    def add_match_deployment_map(self, match_deployment_map: MatchResourceDeploymentMap):
        self._match_resources.append(match_deployment_map)


class DataSourceMatchesResourceDeploymentProtocol:
    @property
    def matches_deployment_configuration(self) -> MatchDeploymentConfiguration:
        raise Exception

    def deployment_resources_for_match(self, match: MatchResourceDeploymentMap) -> list[list[DeploymentCardResource | None] | None]:
        raise Exception

    @property
    def match_list(self) -> list[Match]:
        return []

    def retrieve_matches_list(self, tournament_id: str):
        raise Exception

    def add_new_match_configuration(self):
        raise Exception

    def save_configuration(self, deployment_card_resource: DeploymentCardResource | None, index_path: list[int]):
        raise Exception


class DataSourceMatchesResourceDeploymentProviding:
    @property
    def data_source_matches(self) -> DataSourceMatchesResourceDeploymentProtocol:
        raise Exception
