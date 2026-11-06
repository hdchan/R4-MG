from PySide6.QtCore import QPoint, Qt
from PySide6.QtWidgets import QMenu

from R4UI import RTabWidget, RWidget


class EditableTabWidgetViewControllerDelegate:
    @property
    def dtw_tab_count(self) -> int:
        raise NotImplementedError

    def dtw_view_controller_for_index(self, index: int) -> RWidget:
        raise NotImplementedError

    def dtw_tab_name_for_index(self, index: int) -> str:
        raise NotImplementedError

    def dtw_tab_at_index_tapped(self, index: int):
        return

    def dtw_tab_add_tapped(self):
        return

    def dtw_tab_context_menu(self, index: int) -> QMenu | None:
        return


class EditableTabWidgetViewController(RTabWidget):
    def __init__(self):
        super().__init__()
        self._selected_tab = -1
        self.delegate: EditableTabWidgetViewControllerDelegate | None = None

        self._setup_view()

    def _setup_view(self):
        tab_bar = self._tab_widget.tabBar()
        if tab_bar is not None:
            tab_bar.setContextMenuPolicy(
                Qt.ContextMenuPolicy.CustomContextMenu)
            # TODO: right clicking clicks tab, even if not switched to
            tab_bar.customContextMenuRequested.connect(self._show_context_menu)
            # 2025-10-29 21:51:29,570 - CRITICAL - Uncaught exception, application will terminate.
            # AttributeError: Slot 'RTabWidget::' not found.
            tab_bar.tabBarClicked.connect(self._tab_clicked)

    def reload(self):
        self._sync_ui()

    @property
    def selected_tab_index(self) -> int:
        return self._tab_widget.currentIndex()

    # def set_selected_tab_index(self, index: int):
    #     self._tab_widget

    def _tab_clicked(self, index: int):
        if index >= self._tab_widget.count() - 1:
            self.delegate.dtw_tab_add_tapped()
        # self.delegate.dtw_tab_at_index_tapped(index)
        self._selected_tab = index

    def _show_context_menu(self, a0: QPoint):
        tab_bar = self._tab_widget.tabBar()
        tab_index = -1
        if tab_bar is not None:
            tab_index = tab_bar.tabAt(a0)
            context_menu = self.delegate.dtw_tab_context_menu(tab_index)
            if context_menu:
                context_menu.exec_menu(self._tab_widget.mapToGlobal(a0))

    def _clear_tabs(self):
        while self._tab_widget.count() > 0:
            # properly clear tabs to remove references from observation tower
            widget_to_delete = self._tab_widget.widget(
                0)  # Get the widget of the first tab
            self._tab_widget.removeTab(0)  # Remove the tab
            if widget_to_delete is not None:
                widget_to_delete.deleteLater()  # Schedule deletion of the widget

    def _sync_ui(self):
        self._clear_tabs()
        for i in range(self.delegate.dtw_tab_count):
            view_controller = self.delegate.dtw_view_controller_for_index(i)
            tab_name = self.delegate.dtw_tab_name_for_index(i)
            # request vc from delegate at index
            self._tab_widget.addTab(view_controller, tab_name)

        self._tab_widget.addTab(RWidget(), "+")

        if self._selected_tab >= self.delegate.dtw_tab_count:
            self._tab_widget.setCurrentIndex(self._selected_tab - 1)
        else:
            self._tab_widget.setCurrentIndex(self._selected_tab)
