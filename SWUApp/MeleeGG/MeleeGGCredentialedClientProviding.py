
from Libraries.MeleeGGAPI.MeleeGGAPI import MeleeGGAPI
from .MeleeConfigState import MeleeConfigState


class MeleeGGCredentialedClientProviding:

    @property
    def state_config(self) -> MeleeConfigState:
        raise NotImplementedError

    @property
    def credentialed_api(self) -> MeleeGGAPI:
        raise NotImplementedError