class FilterVariables:
    def __init__(self):
        self.variables = {
            "Employee": ["factory_name"],
            "Factory": [],
            "Design": [],
            "Workpack": ["factory_name", "design_name", "month", "year"],
        }

    @staticmethod
    def get_filter_variables(content_name):
        return FilterVariables().variables[content_name]