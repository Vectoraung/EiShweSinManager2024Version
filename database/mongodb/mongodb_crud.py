import gridfs
from .mongodb import setup_mongodb
from bson import ObjectId

import os

SQLITE_FILE_NAME = "local_database.db"
SQLITE_FILE_PATH = "data/"
MAX_DB_SIZE = 512 * 1024 * 1024  # 512 MB in bytes
ALLOWED_SIZE = MAX_DB_SIZE // 3  # 1/3 of 512 MB

class MongoDBCRUD:
    '''def __init__(self):
        db = setup_mongodb()
        self.fs = None

        if db is not None:
            self.fs = gridfs.GridFS(db)'''

    def setup_mongodb(self):
        db = setup_mongodb()
        self.fs = None

        if db is not None:
            self.fs = gridfs.GridFS(db)

        if self.fs is None:
            return False
        else: return True

    def upload_file(self, file_name):
        if self.fs is None:
            return "Database is not connected"

        try:
            # Ensure there's enough space before uploading the file
            self.manage_storage()

            # Check if the file already exists in the database by the same name
            base_filename = file_name if file_name is not None else SQLITE_FILE_NAME
            filename = base_filename
            counter = 1

            # Check for files with the same name
            while self.fs.find_one({"filename": filename}):
                # If file with the same name exists, increment the counter and update filename
                filename = f"{base_filename[:-3]}({counter}){base_filename[-3:]}"  # Handle filenames like 'name.db'
                counter += 1

            # Upload the file with the new unique filename
            with open(SQLITE_FILE_PATH + SQLITE_FILE_NAME, "rb") as file:
                self.fs.put(file, filename=filename)

            return f"File uploaded successfully as {filename}"

        except Exception as e:
            return f"Error during upload: {str(e)}"

    def get_file_details(self):
        if self.fs is None:
            return False, "Failed to connect to database."
        
        files = []

        try:
            
            for file in self.fs.find():
                files.append({
                    "filename": file.filename,
                    "id": file._id,
                    "size": self.convert_bytes(file.length),
                    "uploadDate": file.uploadDate
                })

            files.sort(key=lambda x: x['uploadDate'], reverse=True)

            return files, "success"
        except Exception as e:
            return False, "Failed to get file details."

    def download_file(self, id):
        if self.fs is None:
            return "Failed to connnect to database"

        # Retrieve the file by name or ID
        file_data = self.fs.find_one({"_id": ObjectId(id)})

        if file_data is None:
            return "File not found on mongoDB"
        
        file_path = SQLITE_FILE_PATH + SQLITE_FILE_NAME
        self.create_path(file_path)
        
        # Save the file locally
        with open(file_path, "wb") as file:
            file.write(file_data.read())

        return "File downloaded successfully"

    def delete_file(self, id):
        if self.fs is None:
            return "Database is not connected"

        file_data = self.fs.find_one({"_id": ObjectId(id)})

        # Find the file and delete it
        if file_data is None:
            return "File not found on mongoDB"
        
        self.fs.delete(file_data._id)
        print("File deleted")

    def manage_storage(self):
        if self.fs is None:
            return "Database is not connected"

        # Calculate the current total size of all files
        total_size = sum(file.length for file in self.fs.find())

        # If the total size exceeds the allowed limit (1/3 of 512 MB), delete oldest files
        if total_size > ALLOWED_SIZE:
            print("Database size exceeded, managing storage...")
            
            # Sort the files by uploadDate (earliest first) and delete files until space is freed
            for file in self.fs.find().sort("uploadDate", 1):  # Sorting by uploadDate in ascending order
                if total_size <= ALLOWED_SIZE:
                    break
                self.fs.delete(file._id)
                total_size -= file.length
                print(f"Deleted file: {file.filename} (ID: {file._id})")

        print("Storage management completed")

    def convert_bytes(self, bytes):
        if bytes < 1024:
            return f"{bytes} bytes"
        elif bytes < 1024**2:
            return f"{bytes/1024:.2f} KB"
        else:
            return f"{bytes/1024**2:.2f} MB"
        
    def create_path(self, path):
        """
        Creates the directories based on the provided path if they don't exist.
        """
        directory_path = os.path.dirname(path)
        if not os.path.exists(directory_path):
            os.makedirs(directory_path)