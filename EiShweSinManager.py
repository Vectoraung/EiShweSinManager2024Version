import tkinter as tk
from base.menu import MenuBar
from base.layout import Layout
from panels import LeftPanelContent, MiddlePanelContent, RightPanelContent, NotificationPanelContent
from database.sqlite.crud_operations import FactoryCRUD, EmployeeCRUD, DesignCRUD, WorkpackCRUD

from context_menus.factory_context_menu import FactoryContextMenu
from context_menus.employee_context_menu import EmployeeContextMenu
from context_menus.design_context_menu import DesignContextMenu
from context_menus.workpack_context_menu import WorkpackContextMenu

class EiShweSinManager:
    def __init__(self, root):
        self.root = root
        self.root.title("EI SHWE SIN MANAGER")
        self.root.geometry("800x600")
        
        self.layout = Layout(self.root)
        # Initialize content for each panel
        self.init_panels()

        self.menu = MenuBar(self.root, self.notification_panel)

        # Data store with different keys for each item
        self.data_store = {
            "Factory": {"data":FactoryCRUD.get_factory, "context_menu":FactoryContextMenu(self.root, self.notification_panel, self.middle_panel)},
            "Employee": {"data":EmployeeCRUD.get_employee, "context_menu":EmployeeContextMenu(self.root, self.notification_panel, self.middle_panel)},
            "Design": {"data":DesignCRUD.get_design, "context_menu":DesignContextMenu(self.root, self.notification_panel, self.middle_panel)},
            "Workpack": {"data":WorkpackCRUD.get_workpack, "context_menu":WorkpackContextMenu(self.root, self.notification_panel, self.middle_panel)},
        }

    def init_panels(self):
        # Initialize left, middle, and right panel contents with references to `self`
        self.notification_panel = NotificationPanelContent(self.layout.notification_box)
        self.left_panel = LeftPanelContent(self.layout.left_box, self)
        self.middle_panel = MiddlePanelContent(self.layout.middle_box, self.notification_panel)
        self.right_panel = RightPanelContent(self.layout.right_box)

    def update_middle_panel_content(self, item_key):
        item_data = self.data_store.get(item_key, {})
        data, _ = item_data.get("data", [])()
        context_menu = item_data.get("context_menu", None)

        tree = self.middle_panel.update_main_frame(data_list=data,
                                            content_name=item_key,
                                            context_menu=context_menu,
                                            )
        
        self.right_panel.update_search_frame(content_name=item_key,
                                             data_list=data,
                                             tree=tree
                                             )

# Run the application
if __name__ == "__main__":
    root = tk.Tk()
    app = EiShweSinManager(root)
    root.mainloop()
