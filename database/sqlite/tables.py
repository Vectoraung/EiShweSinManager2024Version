CREATE_TABLE_QUERIES = [
    '''
        CREATE TABLE IF NOT EXISTS employee (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            created_date DATETIME NOT NULL,
            factory_id INTEGER,
                       
            FOREIGN KEY (factory_id) REFERENCES factory (id)
        )
    ''',
    '''
        CREATE TABLE IF NOT EXISTS factory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            created_date DATETIME NOT NULL
        )
    ''',
    '''
        CREATE TABLE IF NOT EXISTS design (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            created_date DATETIME NOT NULL
        )
    ''',
    '''
        CREATE TABLE IF NOT EXISTS attribute (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            created_date DATETIME NOT NULL,
            design_id INTEGER,
                    
            FOREIGN KEY (design_id) REFERENCES design (id)
        )
    ''',
    '''
        CREATE TABLE IF NOT EXISTS workpack (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pack_number INTEGER NOT NULL,
            design_id INTEGER,
            design_name TEXT NOT NULL,
            factory_id INTEGER,
            factory_name TEXT NOT NULL,
            day INTEGER NOT NULL,
            month INTEGER NOT NULL,
            year INTEGER NOT NULL,
            created_date DATETIME NOT NULL,
                    
            FOREIGN KEY (design_id) REFERENCES design (id)
            FOREIGN KEY (factory_id) REFERENCES factory (id)
        )
    ''',
    '''
        CREATE TABLE IF NOT EXISTS workpack_record (
            id INTEGER PRIMARY KEY,
            workpack_id INTEGER,
            employee_id INTEGER,
            employee_name TEXT NOT NULL,
            design_attribute_id INTEGER,
            design_attribute_name TEXT NOT NULL,
            design_attribute_price INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            created_date DATETIME NOT NULL,
                       
            FOREIGN KEY (workpack_id) REFERENCES workpack (id)
            FOREIGN KEY (employee_id) REFERENCES employee (id)
            FOREIGN KEY (design_attribute_id) REFERENCES attribute (id)
        )
    '''
]