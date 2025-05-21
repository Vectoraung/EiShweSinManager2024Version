from .base_context import ContextMenu
import tkinter as tk

from other_widgets.sheet_for_second_frame import RecordsSheet
from forms.move_workpack_number_form import ChangeWorkpackNumberForm

from database.sqlite.crud_operations.workpack_crud import WorkpackCRUD
class WorkpackContextMenu(ContextMenu):
    def __init__(self, root, noti, middle_panel):
        super().__init__(root, noti, middle_panel)

        self.add_menu(label="open", command=self.fill_second_frame, single_select_show=True, multiple_select_show=False)
        self.add_menu(label="move workpack", command=self.open_move_workpack_form, single_select_show=True, multiple_select_show=False)
        self.add_menu(label="delete", command=self.delete_worpack, single_select_show=True, multiple_select_show=True)

    def delete_worpack(self):
        confirm = self.confirm_action("Are you sure to proceed?")
        if confirm:
            message = WorkpackCRUD.delete_workpack(self.selected)
            self.noti.show(message)

    def open_move_workpack_form(self):
        selected_id = self.selected[0]

        ChangeWorkpackNumberForm(self.root, selected_id, self.noti)

    def fill_second_frame(self):
        self.middle_panel.fill_second_frame(self.open_child_data)

    def open_child_data(self):
        data_list, _ = WorkpackCRUD.get_workpack_record(self.selected[0])
        frame = self.middle_panel.second_frame

        RecordsSheet(frame=frame, data_list=data_list, workpack_id=self.selected[0])