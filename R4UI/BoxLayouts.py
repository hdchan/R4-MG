from typing import List, Optional, Sequence

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QLayout
from PySide6.QtWidgets import (QBoxLayout, QGridLayout, QHBoxLayout, QSpacerItem,
                             QVBoxLayout)

from .RWidget import RWidget


class BoxLayout(RWidget):
    def __init__(self, 
                 layout: QBoxLayout,  
                 widgets: Sequence[QWidget] = [], 
                 weights: List[Optional[int]] = []):
        super().__init__()
        self._widgets: Sequence[QWidget] = []
        self._layout = layout
        self.setLayout(self._layout)
        self.add_widgets(widgets, weights)
    
    def set_alignment_for_all_widgets(self, alignment: Qt.AlignmentFlag) -> 'BoxLayout':
        for w in self._widgets:
            self._layout.setAlignment(w, alignment)
        return self
            
    def set_alignment_top(self) -> 'BoxLayout':
        return self.set_alignment_for_all_widgets(Qt.AlignmentFlag.AlignTop)

    def set_alignment_center_h(self) -> 'BoxLayout':
        return self.set_alignment_for_all_widgets(Qt.AlignmentFlag.AlignHCenter)
    
    def add_widgets(self, widgets: Sequence[QWidget], weights: List[Optional[int]] = []):
        for i, w in enumerate(widgets):
            if i < len(weights):
                self.add_widget(w, weight=weights[i])
            else:
                self.add_widget(w)

    def add_widget(self, widget: QWidget, weight: Optional[int] = None):
        temp_list = list(self._widgets)
        temp_list.append(widget)
        self._widgets = temp_list
        if weight is not None:
            self._layout.addWidget(widget, weight)
        else:
            self._layout.addWidget(widget)
    
    def add_spacer(self, spacer_item: QSpacerItem) -> 'BoxLayout':
        self._layout.addSpacerItem(spacer_item)
        return self
        
    def set_layout_to_widget(self, layout: QWidget) -> 'BoxLayout':
        the_layout = self.layout()
        if the_layout is not None:
            layout.setLayout(the_layout)
        return self
    
    def set_spacing(self, spacing: int) -> 'BoxLayout':
        self._layout.setSpacing(spacing)
        return self
    
    def set_uniform_content_margins(self, margin: int) -> 'BoxLayout':
        return self.set_content_margins(margin, margin, margin, margin)
    
    def set_content_margins(self, left: int, top: int, right: int, bottom: int) -> 'BoxLayout':
        self._layout.setContentsMargins(left, top, right, bottom)
        return self

    def clear_widgets(self):
        self._clear_widgets()
    
    def _clear_widgets(self):
        for i in reversed(range(self._layout.count())):
            layout_item = self._layout.takeAt(i)
            widget = layout_item.widget()
            if widget is not None:
                widget.deleteLater()
                widget = None
        self._widgets = []
                    
    def replace_all_widgets(self, widgets: List[RWidget | QWidget]):
        self._clear_widgets()
        self.add_widgets(widgets)
    
    def insert_widget(self, index: int, widget: RWidget):
        self._layout.insertWidget(index, widget)
     
    def remove_widget_at_index(self, index_to_remove: int):
        if self._layout.count() > index_to_remove:
            # takeAt() removes the QLayoutItem at the specified index
            # and returns it.
            item = self._layout.takeAt(index_to_remove)

            widget = item.widget()
            if widget is not None:
                # It's good practice to call deleteLater() to properly
                # destroy the widget and free its resources.
                widget.deleteLater()
                # You might also want to remove it from your internal list
                # if you're tracking widgets this way.
                if widget in self._widgets:
                    widget_list = list(self._widgets)
                    widget_list.remove(widget)
                    self._widgets = widget_list
    
    def swap_widgets(self, index_1: int, index_2: int):
        # Remove widgets
        item_1 = self._layout.takeAt(index_1)
        item_2 = self._layout.takeAt(index_2)

        # Insert widgets at swapped positions
        # Note: When an item is removed, subsequent indices shift.
        # It's safer to insert at the original indices after removal,
        # or adjust indices if inserting before a removed item.
        # In this case, since we're swapping two specific items,
        # inserting at their *original* positions (which are now effectively empty) works.
        self._layout.insertItem(index_1, item_2)
        self._layout.insertItem(index_2, item_1)

class HorizontalBoxLayout(BoxLayout):
    def __init__(self, widgets: Sequence[QWidget] = [], weights: List[Optional[int]] = []):
        super().__init__(QHBoxLayout(), widgets, weights)
        pass



class VerticalBoxLayout(BoxLayout):
    def __init__(self, widgets: Sequence[QWidget] = [], weights: List[Optional[int]] = []):
        super().__init__(QVBoxLayout(), widgets, weights)
        pass

class HorizontalLayoutWidget(RWidget):
    def __init__(self, widgets: Sequence[QWidget] = [], weights: list[int | None] = []):
        super().__init__()
        HorizontalBoxLayout(widgets=widgets, weights=weights).set_layout_to_widget(self)
        
class VerticalLayoutWidget(RWidget):
    def __init__(self, widgets: Sequence[QWidget] = [], weights: list[int | None] = []):
        super().__init__()
        VerticalBoxLayout(widgets=widgets, weights=weights).set_layout_to_widget(self)

class GridLayout(RWidget):
    def __init__(self, widgets: List[tuple[RWidget, tuple[int, int]]] = []):
        super().__init__()
        self._widgets: List[RWidget] = []
        self._layout = QGridLayout()
        self.setLayout(self._layout)
        self.add_widgets(widgets)
    
    def set_column_stretch(self, col: int, stretch: int):
        self._layout.setColumnStretch(col, stretch)

    def add_widgets(self, widgets: List[tuple[RWidget, tuple[int, int]]]):
        for w, p in widgets:
            self._widgets.append(w)
            self._layout.addWidget(w, p[0], p[1])
    
    def clear_widgets(self):
        self._clear_widgets()

    def _clear_widgets(self):
        for i in reversed(range(self._layout.count())):
            layout_item = self._layout.takeAt(i)
            widget = layout_item.widget()
            if widget is not None:
                widget.deleteLater()
                widget = None
        self._widgets = []
                    
    def replace_all_widgets(self, widgets: List[tuple[RWidget, tuple[int, int]]]):
        self._clear_widgets()
        self.add_widgets(widgets)
        
    def set_layout_to_widget(self, layout: RWidget) -> 'GridLayout':
        the_layout = self.layout()
        if the_layout is not None:
            layout.setLayout(the_layout)
        return self
    
    def set_content_margins(self, left: int, top: int, right: int, bottom: int) -> 'GridLayout':
        self._layout.setContentsMargins(left, top, right, bottom)
        return self

    def set_uniform_content_margins(self, margin: int) -> 'GridLayout':
        return self.set_content_margins(margin, margin, margin, margin)

    def set_vertical_spacing(self, spacing: int) -> 'GridLayout':
        self._layout.setVerticalSpacing(spacing)
        return self

    def set_horizontal_spacing(self, spacing: int) -> 'GridLayout':
        self._layout.setHorizontalSpacing(spacing)
        return self

    def set_no_constraints(self):
        self._layout.setSizeConstraint(QLayout.SetNoConstraint)
        return self