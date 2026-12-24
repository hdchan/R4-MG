
import base64
import json
from urllib.request import Request, urlopen
from urllib.parse import urlencode
import warnings

# https://melee.gg/swagger/index.html


class MeleeGGAPI:

    class Parameters:
        def __init__(self, page: int, page_size: int):
            self._page = page
            self._page_size = page_size

        @property
        def query_params(self) -> str:
            result = urlencode({
                'Page': self._page,
                'PageSize': self._page_size
            })
            return result


    def __init__(self, client_id: str | None = None, client_secret: str | None = None):
        self._client_id = client_id
        self._client_secret = client_secret

    def set_credentials(self, client_id: str, client_secret: str):
        self._client_id = client_id
        self._client_secret = client_secret

    @property
    def _auth_token(self) -> str:
        token = base64.b64encode(
            f"{self._client_id}:{self._client_secret}".encode("utf-8")).decode("ascii")
        return token

    def _make_request(self, endpoint: str, params: "MeleeGGAPI.Parameters | None" = None):
        request = Request(
            f"https://melee.gg/api/{endpoint}?{params.query_params}",
            headers={"Authorization": f"Basic {self._auth_token}"},
        )

        # TODO: cache with ttl policy
        with urlopen(request, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))
            return data

    def get_decklist_list(self, tournament_id: int, params: "MeleeGGAPI.Parameters | None" = None):
        """
        decklist for tournament.
        """
        return self._make_request(f"decklist/list/{tournament_id}")

    def get_match_list_current(self, tournament_id: str, params: "MeleeGGAPI.Parameters | None" = None):
        # return self._make_request(f"match/list/current/{tournament_id}", params)
        # TODO
        warnings.warn("REMOVE FROM PROD")
        return self._make_request(f"match/list/round/{1775592}", params) 

    def get_match_list_round(self, round_id: str):
        return self._make_request(f"match/list/round/{round_id}")

    def get_player_list(self, tournament_id: str):
        """
        Lists all players in a specific tournament
        """
        return self._make_request(f"player/list/{tournament_id}")

    

    def get_standing_list_current(self, tournament_id: str):
        """
        Lists the current standings for a specific tournament. Supports pagination through query parameters
        """
        return self._make_request(f"standing/list/current/{tournament_id}")

    def get_standing_list_round(self, round_id: str):
        """
        Lists standings for a specific round of a tournament.
        """
        return self._make_request(f"standing/list/round/{round_id}")

    def get_tournament_list(self):
        """
        Lists tournaments accessible to the authenticated staff member, with support for pagination.
        """
        return self._make_request("tournament/list")
