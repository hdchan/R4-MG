
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QSplitter

from .Components import HorizontalBoxLayout
from .RWidget import RWidget


class Splitter(QSplitter):
    def __init__(self,
                 orientation: Qt.Orientation,
                 widgets: list[RWidget],
                 weights: list[int | None] = []):
        super().__init__()
        self.setOrientation(orientation)
        self._widgets: list[RWidget] = []
        self.add_widgets(widgets, weights)

    def add_widget(self, widget: RWidget):
        self.add_widgets([widget], [])

    def add_widgets(self,
                    widgets: list[RWidget],
                    weights: list[int | None]):
        for i, w in enumerate(widgets):
            self._widgets.append(w)
            self.addWidget(w)
            if i < len(weights):
                weight = weights[i]
                if weight is not None:
                    self.setStretchFactor(i, weight)


class HorizontalSplitter(Splitter):
    def __init__(self,
                 widgets: list[RWidget] = [],
                 weights: list[int | None] = []):
        super().__init__(Qt.Orientation.Horizontal, widgets, weights)


class HorizontalSplitterWidget(HorizontalBoxLayout):
    def __init__(self,
                 widgets: list[RWidget] = [],
                 weights: list[int | None] = []):
        self._splitter = HorizontalSplitter(widgets=widgets, weights=weights)
        super().__init__([self._splitter])

    def set_sizes(self, sizes: list[int]):
        self._splitter.setSizes(sizes)

    def set_stretch_factor(self, index: int, stretch: int):
        self._splitter.setStretchFactor(index, stretch)


class VerticalSplitter(Splitter):
    def __init__(self,
                 widgets: list[RWidget] = [],
                 weights: list[int | None] = []):
        super().__init__(Qt.Orientation.Vertical, widgets, weights)
