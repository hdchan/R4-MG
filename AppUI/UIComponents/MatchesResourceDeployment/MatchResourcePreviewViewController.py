from AppCore.DataSource.MatchesResourceDeployment.DataSourceMatchesResourceDeploymentProtocol import (
    Match,
)
from R4UI import Label, RWidget, VerticalBoxLayout


class DataSourceSelectedMatchResourceProtocol:
    @property
    def selected_match_resources(self) -> Match | None:
        raise NotImplementedError
        
class DataSourceMatchResourceProviding:
    @property
    def data_source(self) -> DataSourceSelectedMatchResourceProtocol:
        raise NotImplementedError

class MatchResourcePreviewViewController(RWidget,
                                         DataSourceSelectedMatchResourceProtocol,
                                         DataSourceMatchResourceProviding):

    def __init__(self):
        super().__init__()
        self._match: Match | None = None
        self._setup_view()

    def _setup_view(self):
        self._label = Label()
        VerticalBoxLayout([
            self._label
        ]).set_layout_to_widget(self)

    def set_selected_match(self, match: Match):
        self._match = match
        self._label.set_text(match.match_detailed_description)

    @property
    def selected_match_resources(self) -> Match | None:
        return self._match

    @property
    def data_source(self) -> DataSourceSelectedMatchResourceProtocol:
        return self
