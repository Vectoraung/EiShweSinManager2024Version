class ShowColumns:
    def __init__(self):
        self.columns = {
            "Employee": ["emp_number","name", "factory_name", "created_date"],
            "Factory": ["name", "created_date"],
            "Design": ["name", "created_date"],
            "Workpack": ["pack_number", "design_name", "factory_name", "day", "month", "year", "created_date"],
            "DesignAttribute": ["name", "price", "created_date"],
        }

        self.main_columns = {
            "Employee": ["name"],
            "Factory": ["name"],
            "Design": ["name"],
            "Workpack": ["pack_number"],
        }

    @staticmethod
    def get_show_columns(content_name):
        return ShowColumns().columns[content_name]
    
    @staticmethod
    def get_main_columns(content_name):
        return ShowColumns().main_columns[content_name]