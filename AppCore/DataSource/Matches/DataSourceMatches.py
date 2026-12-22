

from typing import Any

from AppCore.CoreDependenciesInternalProviding import CoreDependenciesInternalProviding
from AppCore.Models.Codable import Codable
from Libraries.Utilities.GeneralWorker import AsyncWorker

from .DataSourceMatchesClientProtocol import DataSourceMatchesClientProtocol
from .DataSourceMatchesProtocol import DataSourceMatchesProtocol, Match
from .Events.MatchListUpdatedEvent import MatchListUpdatedEvent
from AppCore.Models import DeploymentCardResource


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
        MATCH_RESOURCE_NAME = 'match_resource_name'
        PLAYER_RESOURCES = 'player_resources'

    def __init__(self, match_resource_name: str, player_resources: list[PlayerResourceDeploymentMap]):
        self._match_resource_name = match_resource_name
        self._player_resources = player_resources

    def to_data(self) -> dict[str, Any]:
        return {
            self.Keys.MATCH_RESOURCE_NAME: self._match_resource_name,
            self.Keys.PLAYER_RESOURCES: [x.to_data()
                                         for x in self._player_resources]
        }

    @classmethod
    def from_json(cls, json: dict[str, Any]):
        match_resource_name = json[MatchResourceDeploymentMap.Keys.MATCH_RESOURCE_NAME]
        player_resources_json = json[MatchResourceDeploymentMap.Keys.PLAYER_RESOURCES]
        player_resources = [PlayerResourceDeploymentMap.from_json(
            x) for x in player_resources_json]
        return cls(match_resource_name=match_resource_name,
                   player_resources=player_resources)

    @property
    def player_resources(self) -> list[PlayerResourceDeploymentMap]:
        return self._player_resources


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


class DataSourceMatches(DataSourceMatchesProtocol):

    match_resource_deployment_configuration_key = "match_resource_deployment_configuration_map"

    def __init__(self,
                 core_dependencies_internal_provider: CoreDependenciesInternalProviding,
                 matches_client: DataSourceMatchesClientProtocol):
        self._core_dependencies_internal_provider = core_dependencies_internal_provider
        self._data_source_image_resource_deployer = self._core_dependencies_internal_provider.data_source_image_resource_deployer
        self._configuration_manager = self._core_dependencies_internal_provider.configuration_manager
        self._observation_tower = self._core_dependencies_internal_provider.observation_tower

        self._matches_client = matches_client
        self._async_worker = AsyncWorker()
        self._match_list: list[Match] = []

        # self._matches_deployment_configuration = MatchDeploymentConfiguration([
        #     MatchResourceDeploymentMap('match 1', player_resources=[
        #         PlayerResourceDeploymentMap(deployment_source_file_paths=['1', '2']),
        #         PlayerResourceDeploymentMap(deployment_source_file_paths=['3', '4'])
        #     ]),
        #     MatchResourceDeploymentMap('match 2', player_resources=[
        #         PlayerResourceDeploymentMap(deployment_source_file_paths=['5', '6']),
        #         PlayerResourceDeploymentMap(deployment_source_file_paths=['7', '8'])
        #     ]),
        # ])
        # self.save_configuration()

        self._matches_deployment_configuration = MatchDeploymentConfiguration([])

        loaded_config = self._configuration_manager.configuration.configuration_decoded_for_key(
            self.match_resource_deployment_configuration_key, MatchDeploymentConfiguration)
        if loaded_config:
            self._matches_deployment_configuration = loaded_config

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
    def matches_deployment_configuration(self) -> MatchDeploymentConfiguration:
        return self._matches_deployment_configuration

    def _deployment_resources_for_player(self, player: PlayerResourceDeploymentMap) -> list[DeploymentCardResource | None]:
        mapped_resources = [self._data_source_image_resource_deployer.deployment_resource_for_file_name(
            x) for x in player.deployment_source_file_paths]
        return mapped_resources

    def deployment_resources_for_match(self, match: MatchResourceDeploymentMap) -> list[list[DeploymentCardResource | None] | None]:
        mapped_resources = [self._deployment_resources_for_match(
            x) for x in match.player_resources]
        return mapped_resources

    def save_configuration(self):
        config = self._configuration_manager.mutable_configuration()
        config.set_encodable_configuration_for_key(
            self.match_resource_deployment_configuration_key, self._matches_deployment_configuration)
        self._configuration_manager.save_configuration(config)
