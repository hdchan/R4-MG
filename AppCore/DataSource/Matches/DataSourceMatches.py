

from typing import Any

from AppCore.CoreDependenciesInternalProviding import CoreDependenciesInternalProviding
from AppCore.Models.Codable import Codable
from Libraries.Utilities.GeneralWorker import AsyncWorker

from .DataSourceMatchesClientProtocol import DataSourceMatchesClientProtocol
from .DataSourceMatchesProtocol import DataSourceMatchesProtocol, Match
from .Events.MatchListUpdatedEvent import MatchListUpdatedEvent


class PlayerResourceDeploymentMap(Codable):
    class Keys:
        DEPLOYMENT_SOURCE_FILE_PATHS = 'deployment_source_file_paths'

    def __init__(self, deployment_source_file_paths: list[str]):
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
    def deployment_source_file_paths(self) -> list[str]:
        return self._deployment_source_file_paths

class MatchResourceDeploymentMap(Codable):
    class Keys:
        PLAYER_RESOURCES = 'player_resources'

    def __init__(self, player_resources: list[PlayerResourceDeploymentMap]):
        self._player_resources = player_resources

    def to_data(self) -> dict[str, Any]:
        return {
            self.Keys.PLAYER_RESOURCES: [x.to_data() for x in self._player_resources]
        }

    @classmethod
    def from_json(cls, json: dict[str, Any]):
        player_resources_json = json[MatchResourceDeploymentMap.Keys.PLAYER_RESOURCES]
        player_resources = [PlayerResourceDeploymentMap.from_json(x) for x in player_resources_json]
        return cls(player_resources=player_resources)

    @property
    def player_resources(self) -> list[PlayerResourceDeploymentMap]:
        return self._player_resources

class MatchDeploymentConfiguration(Codable):
    class Keys:
        MATCH_RESOURCES = 'match_resources'

    def __init__(self, match_resources: list[MatchResourceDeploymentMap]):
        self._match_resources = match_resources

    def to_data(self) -> dict[str, Any]:
        return {
            self.Keys.MATCH_RESOURCES: [x.to_data() for x in self._match_resources]
        }

    @classmethod
    def from_json(cls, json: dict[str, Any]):
        match_resources_json = json[MatchDeploymentConfiguration.Keys.MATCH_RESOURCES]
        match_resources = [MatchResourceDeploymentMap.from_json(x) for x in match_resources_json]
        return cls(match_resources=match_resources)

    @property
    def match_resources(self) -> list[MatchResourceDeploymentMap]:
        return self._match_resources

class DataSourceMatches(DataSourceMatchesProtocol):

    match_resource_deployment_map_key = "match_resource_deployment_map"

    def __init__(self,
                 core_dependencies_internal_provider: CoreDependenciesInternalProviding,
                 matches_client: DataSourceMatchesClientProtocol):
        self._core_dependencies_internal_provider = core_dependencies_internal_provider
        self._configuration_manager = self._core_dependencies_internal_provider.configuration_manager
        self._observation_tower = self._core_dependencies_internal_provider.observation_tower
        
        self._matches_client = matches_client
        self._async_worker = AsyncWorker()
        self._match_list: list[Match] = []

        self._matches_resource_deployment_map = MatchResourceDeploymentMap([PlayerResourceDeploymentMap])
        
        loaded_config = self._configuration_manager.configuration.configuration_decoded_for_key(self.match_resource_deployment_map_key, MatchDeploymentConfiguration)
        if loaded_config:
            self._matches_resource_deployment_map = loaded_config
        

    @property
    def match_list(self) -> list[Match]:
        return self._match_list

    def retrieve_matches_list(self, tournament_id: str):
        def completed_with_result(result: list[Match]):
            self._match_list = result
            self._observation_tower.notify(MatchListUpdatedEvent())

        def _runnable_fn():
            return self._matches_client.matches_list_current(tournament_id)

        self._async_worker.run(_runnable_fn, completed_with_result)

    @property
    def matches_resource_deployment_map(self) -> MatchResourceDeploymentMap:
        return self._matches_resource_deployment_map

    def save_configuration(self):
        config = self._configuration_manager.mutable_configuration()
        config.set_encodable_configuration_for_key(self.match_resource_deployment_map_key, self._matches_resource_deployment_map)
        self._configuration_manager.save_configuration(config)
