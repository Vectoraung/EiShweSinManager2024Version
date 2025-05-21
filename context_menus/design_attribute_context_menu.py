from .base_context import ContextMenu

from database.sqlite.crud_operations.design_crud import DesignCRUD

from forms.add_or_edit_design_attribute_form import NewDesignAttributeForm

class DesignAttributeContextMenu(ContextMenu):
    def __init__(self, root, noti, middle_panel):
        super().__init__(root, noti, middle_panel)

        self.add_menu(label="edit", command=self.edit_attribute, single_select_show=True, multiple_select_show=False)
        self.add_menu(label="delete", command=self.delete_attribute, single_select_show=True, multiple_select_show=True)
        self.add_menu(label="copy attribute name", command=self.copy_to_clipboard_name, single_select_show=True, multiple_select_show=False)

    def delete_attribute(self):
        confirm = self.confirm_action("Are you sure to delete?")
        if confirm:
            message = DesignCRUD.delete_attribute(self.selected)
            self.noti.show(message)

    def edit_attribute(self):
        NewDesignAttributeForm(root=self.root, noti=self.noti, prefilled={"id": self.selected[0], "name": self.selected_item_data['name'], "price": self.selected_item_data['price']} )