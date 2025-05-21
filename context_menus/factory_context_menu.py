from .base_context import ContextMenu


from database.sqlite.crud_operations.factory_crud import FactoryCRUD
from database.sqlite.crud_operations.workpack_crud import WorkpackCRUD

class FactoryContextMenu(ContextMenu):
    def __init__(self, root, noti, middle_panel):
        super().__init__(root, noti, middle_panel)

        self.add_menu(label="delete", command=self.delete_factory, single_select_show=True, multiple_select_show=True)
        self.add_menu(label="copy factory name", command=self.copy_to_clipboard_name, single_select_show=True, multiple_select_show=False)

    def delete_factory(self):
        confirm = self.confirm_action("Are you sure to delete? This will delete all employees under this factory.")
        if confirm:
            message = FactoryCRUD.delete_factory(self.selected)
            self.noti.show(message)

            self.delete_related_workpack()

    def delete_related_workpack(self):
        related_workpacks, _ = WorkpackCRUD.get_workpack_by_factory_id(self.selected)

        if related_workpacks:
            confirm = self.confirm_action("There are workpacks created with this factory. Do you want to delete them as well?")
            if confirm:
                message = WorkpackCRUD.delete_workpack(ids=[workpack['id'] for workpack in related_workpacks])
                self.noti.show(message)
            else:
                for workpack in related_workpacks:
                    workpack['factory_name'] = f"{workpack['factory_name']} (deleted)"

                WorkpackCRUD.update_factory_name(workpacks=related_workpacks)