

from typing import Any

from AppCore.CoreDependenciesInternalProviding import CoreDependenciesInternalProviding
from AppCore.Models import DeploymentCardResource
from Libraries.Utilities.GeneralWorker import AsyncWorker

from .DataSourceMatchesResourceDeploymentClientProtocol import (
    DataSourceMatchesResourceDeploymentClientProtocol,
)
from .DataSourceMatchesResourceDeploymentProtocol import (
    DataSourceMatchesResourceDeploymentProtocol,
    Match,
    MatchDeploymentConfiguration,
    MatchResourceDeploymentMap,
    PlayerResourceDeploymentMap,
)
from .Events.MatchListUpdatedEvent import MatchListUpdatedEvent


class DataSourceMatchesResourceDeployment(DataSourceMatchesResourceDeploymentProtocol):

    match_resource_deployment_configuration_key = "match_resource_deployment_configuration_map"

    def __init__(self,
                 core_dependencies_internal_provider: CoreDependenciesInternalProviding,
                 matches_client: DataSourceMatchesResourceDeploymentClientProtocol):
        self._core_dependencies_internal_provider = core_dependencies_internal_provider
        self._data_source_image_resource_deployer = self._core_dependencies_internal_provider.data_source_image_resource_deployer
        self._configuration_manager = self._core_dependencies_internal_provider.configuration_manager
        self._observation_tower = self._core_dependencies_internal_provider.observation_tower

        self._matches_client = matches_client
        self._async_worker = AsyncWorker()
        self._match_list: list[Match] = []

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

    def deployment_string_for_index_path(self, index_path: list[int]) -> str | None:
        if len(index_path) < 3:
            return None

        match_config_index = index_path[0]
        player_config_index = index_path[1]
        card_resource_config_index = index_path[2]


        deployment_file_path_string = self._matches_deployment_configuration.match_resources[match_config_index].player_resources[player_config_index].deployment_source_file_paths[card_resource_config_index]

        if deployment_file_path_string is None:
            return None

        return deployment_file_path_string

    def deployment_resource_for_index_path(self, index_path: list[int]) -> DeploymentCardResource | None:
        deployment_file_path_string = self.deployment_string_for_index_path(index_path)
        
        return self._data_source_image_resource_deployer.deployment_resource_for_file_name(deployment_file_path_string)

    def stage_match_resource(self, match_resource: Match, index: int):
        def _deployment_resources_for_player(player: PlayerResourceDeploymentMap) -> list[DeploymentCardResource | None]:
            mapped_resources = [self._data_source_image_resource_deployer.deployment_resource_for_file_name(
                x) for x in player.deployment_source_file_paths]
            return mapped_resources
        def _mapped_deployment_resources(index: int):
            match_resource_deployment_map = self.matches_deployment_configuration.match_resources[index]
            mapped_deployment_resources = [_deployment_resources_for_player(x) for x in match_resource_deployment_map.player_resources]
            return mapped_deployment_resources
        _match_resource_deployment_map = _mapped_deployment_resources(index=index)
        
        for i, row in enumerate(_match_resource_deployment_map):
            row_map = _match_resource_deployment_map[i]
            match_resource_i = match_resource.competitors[i]
            for j, col in enumerate(row_map):
                col_map = row_map[j]
                match_resource_j = match_resource_i[j]
                # we need to retrieve a local resource before staging
                pass

    def add_new_match_configuration(self):
        # 1v1 two cards
        match_deployment_map = MatchResourceDeploymentMap([
            PlayerResourceDeploymentMap([None, None]),
            PlayerResourceDeploymentMap([None, None])
        ])
        self._matches_deployment_configuration.add_match_deployment_map(match_deployment_map)
        mutable_configuration = self._configuration_manager.mutable_configuration()
        mutable_configuration.set_encodable_configuration_for_key(
            self.match_resource_deployment_configuration_key, self._matches_deployment_configuration)
        self._configuration_manager.save_configuration(mutable_configuration)

    def delete_match_configuration(self, index: int):
        self._matches_deployment_configuration.delete_match_deployment_map(index)
        mutable_configuration = self._configuration_manager.mutable_configuration()
        mutable_configuration.set_encodable_configuration_for_key(
            self.match_resource_deployment_configuration_key, self._matches_deployment_configuration)
        self._configuration_manager.save_configuration(mutable_configuration)

    def save_deployment_configuration(self, deployment_card_resource: DeploymentCardResource | None, index_path: list[int]):
        mutable_configuration = self._configuration_manager.mutable_configuration()
        if deployment_card_resource:
            self._matches_deployment_configuration.match_resources[index_path[0]].player_resources[index_path[1]].deployment_source_file_paths[index_path[2]] = deployment_card_resource.production_resource.file_name_with_ext
        else:
            self._matches_deployment_configuration.match_resources[index_path[0]].player_resources[index_path[1]].deployment_source_file_paths[index_path[2]] = None

        mutable_configuration.set_encodable_configuration_for_key(
            self.match_resource_deployment_configuration_key, self._matches_deployment_configuration)
        self._configuration_manager.save_configuration(mutable_configuration)
