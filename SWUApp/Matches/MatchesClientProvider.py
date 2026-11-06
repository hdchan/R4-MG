import csv
from pathlib import Path

from AppCore.DataSource.MatchesResourceDeployment.DataSourceMatchesResourceDeploymentClientProtocol import (
    DataSourceMatchesResourceDeploymentClientProtocol,
)
from AppCore.DataSource.MatchesResourceDeployment.DataSourceMatchesResourceDeploymentProtocol import (
    Match,
)
from AppCore.Models import SearchConfiguration
from AppUI.Configuration.AppUIConfiguration import AppUIConfiguration
from AppUI.Models import MatchResourceDeploymentSettings
from Libraries.MeleeGGAPI.MeleeGGAPI import MeleeGGAPI
from Libraries.Utilities.StringComparison import compare_strings_alphanum
from SWUApp.Config.SWUAppConfiguration import SWUAppConfigurationManager
from SWUApp.MeleeGG.MeleeConfigState import MeleeConfigState
from SWUApp.Models import SWUCardSearchConfiguration
from SWUApp.SWUAppDependenciesProviding import SWUAppDependenciesProviding

from .MeleeMatch import MeleeMatch


class MatchesClientProvider(DataSourceMatchesResourceDeploymentClientProtocol):
    def __init__(self, swu_app_dependencies_provider: SWUAppDependenciesProviding):
        self._swu_app_dependencies_provider = swu_app_dependencies_provider

    @property
    def _state_config(self) -> MeleeConfigState:
        return self._swu_app_dependencies_provider.credentialed_melee_gg_client_provider.state_config

    @property
    def _credentialed_api(self) -> MeleeGGAPI:
        return self._swu_app_dependencies_provider.credentialed_melee_gg_client_provider.credentialed_api

    @property
    def _configuration_manager(self) -> SWUAppConfigurationManager:
        return self._swu_app_dependencies_provider.configuration_manager

    def mrdc_matches_list_current(self) -> list[Match]:
        # TODO: add call lock and cool down
        tournament_id = self._state_config.tournament_id
        if tournament_id is None:
            return []
        try:
            page = 1
            result: list[MeleeMatch] = []
            while True:
                response = self._credentialed_api.get_match_list_current(
                    tournament_id, MeleeGGAPI.Parameters(page, 250))
                content = response['Content']
                page += 1
                result += [MeleeMatch(x) for x in content]
                if response['HasMore'] is False:
                    break
            sorted_result = sorted(result)
            return sorted_result
        except Exception as e:
            return []

    def mrdc_will_process_search_config(self, search_configuration: SearchConfiguration) -> SearchConfiguration:
        result = []

        settings: MatchResourceDeploymentSettings | None = self._configuration_manager.configuration.core_configuration.configuration_decoded_for_key(
            AppUIConfiguration.Keys.MATCH_RESOURCE_DEPLOYMENT_SETTINGS, MatchResourceDeploymentSettings)

        if settings is None:
            return SWUCardSearchConfiguration()

        def get_mapping():
            file_path: str | None = settings.csv_mapper_file_path
            try:
                file_path = Path(file_path)
                if file_path.is_file():
                    with open(file_path, newline='', encoding='utf-8') as file:
                        reader = csv.DictReader(file)
                        for i, row in enumerate(reader):
                            result.append(row)
                return result
            except Exception as e:
                return result

        mapping = get_mapping()
        swu_search_configuration = SWUCardSearchConfiguration.from_search_configuration(
            search_configuration)

        def filter_fn(individual_mapping):
            if compare_strings_alphanum(individual_mapping[settings.csv_header_key_card_name], swu_search_configuration.card_name):
                if swu_search_configuration.subtitle is not None:
                    return compare_strings_alphanum(individual_mapping[settings.csv_header_key_card_subtitle], swu_search_configuration.subtitle)
                return True  # if no subtitle comparison then just return True
            return False
        results = list(filter(filter_fn, mapping))
        if len(results) > 0:
            mapped_search_config = SearchConfiguration()
            mapped_search_config.card_name = results[0][settings.csv_header_key_custom_asset_file_name].strip(
            )
            return mapped_search_config

        return search_configuration
