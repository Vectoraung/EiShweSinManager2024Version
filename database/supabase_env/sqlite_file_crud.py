from .supabase_client import SupabaseClient

import os
import requests

BUCKET_NAME = "sqlite_databases"
SQLITE_FILE_NAME = "data/local_database.db"
UPLOAD_TABLE = "sqlite_files_uploads"
SAVE_PATH = "data/local_database.db"

class SqliteFileCRUD(SupabaseClient):
    def upload_sqlite_file(self):
        """
        Upload a file to Supabase storage, log upload details in a Supabase table, and return the file URL.
        """
        try:
            with open(SQLITE_FILE_NAME, 'rb') as file:
                file_name = os.path.basename(SQLITE_FILE_NAME)
                
                self.clear_bucket()
                # Upload file to Supabase storage bucket
                response = self.client.storage.from_(BUCKET_NAME).upload(file_name, file)
                
                # Check if the response contains the path and full_path
                if response.path and response.full_path:
                    # Get the public URL of the uploaded file
                    public_url = self.client.storage.from_(BUCKET_NAME).get_public_url(file_name)
                    
                    # Log the upload details and return the public URL
                    self.log_upload_to_table(file_name=file_name, file_url=public_url)
                    return "Database uploaded"
                else:
                    print(f"Error during file upload: {response}")
                    return None

        except Exception as e:
            print(f"Exception during file upload: {e}")
            return None

    def log_upload_to_table(self, file_name: str, file_url: str):
        """
        Log the file upload details in a Supabase table with timestamp.
        """
        try:
            self.clear_table()
            # Get the current user's ID (ensure the user is authenticated)
            user_id = self.client.auth.get_user().user.id
            # Data with timestamp and user_id
            data = {
                "file_name": file_name,
                "bucket_name": BUCKET_NAME,
                "file_url": file_url,
                "user_id": user_id,  # Add user_id to track who uploaded the file
            }

            # Insert data into the table
            response = self.client.table(UPLOAD_TABLE).insert(data).execute()
            print("log_upload_to_table", response)
            
            # Check for errors in the response
            '''if response.error:
                print("Error logging upload:", response['error']['message'])
            else:
                print("Upload logged successfully.")'''
        except Exception as e:
            print(f"Exception during logging upload to table: {e}")

    def get_sqlite_file_details(self):
        response = self.client.table(UPLOAD_TABLE).select("*").execute()

        '''if response.error:
            print(f"Error fetching data: {response.error}")
            return None'''
        
        if not response.data:
            return None

        return response.data[0]
    
    def clear_table(self):
        try:
            # Fetch all records from the table
            response = self.client.table(UPLOAD_TABLE).select("*").execute()
            
            if response.data:  # Check if there are any records
                # Clear all records in the table by providing a condition
                delete_response = self.client.table(UPLOAD_TABLE).delete().neq("file_name", "").execute()
                
                if 'error' in delete_response:
                    print("Error clearing table:", delete_response.error['message'])
                else:
                    print(f"All records cleared from '{UPLOAD_TABLE}' table.")
            else:
                print(f"'{UPLOAD_TABLE}' table is already empty.")
                
        except Exception as e:
            print(f"Exception during clearing table: {e}")


    def get_file_url(self):
        """
        Get the public URL of a file stored in Supabase.
        """
        try:
            url_response = self.client.storage.from_(BUCKET_NAME).get_public_url(SQLITE_FILE_NAME)
            return url_response['publicURL']
        except Exception as e:
            print(f"Error getting file URL: {e}")
            return None    
    
    def download_file_from_supabase(self, file_url: str):
        """
        Download a file from Supabase Storage given a file URL.
        If the file already exists locally, it will be overwritten.
        """
        try:
            # Check if the file already exists
            if os.path.exists(SAVE_PATH):
                print(f"File '{SAVE_PATH}' already exists. It will be overwritten.")
            
            # Download the file using the URL
            response = requests.get(file_url, stream=True)
            response.raise_for_status()  # Check for request errors

            # Save the file locally (overwriting if it exists)
            with open(SAVE_PATH, "wb") as file:
                for chunk in response.iter_content(chunk_size=8192):
                    file.write(chunk)
                    
            print(f"File downloaded and saved to {SAVE_PATH}")
            return f"Database downloaded"
        
        except requests.exceptions.RequestException as e:
            print(f"Error downloading file: {e}")
            return e
        
    '''def delete_from_bucket(self):
        """
        Delete a file from Supabase storage.
        """
        name = SQLITE_FILE_NAME.split("/")[-1]
        try:
            response = self.client.storage.from_(BUCKET_NAME).remove(name)
            return response
        except Exception as e:
            print(f"Error deleting file: {e}")
            return None'''

    def clear_bucket(self):
        """
        Delete all files in a specified Supabase Storage bucket.
        """
        try:
            # List all files in the bucket
            response = self.client.storage.from_(BUCKET_NAME).list()
            
            if 'error' in response:
                print(f"Error listing files in bucket: {response['error']['message']}")
                return
            
            files = response  # List of files in the bucket

            if not files:
                print("Bucket is already empty.")
                return

            # Delete each file
            for file in files:
                file_name = file['name']
                delete_response = self.client.storage.from_(BUCKET_NAME).remove([file_name])
                
                if 'error' in delete_response:
                    print(f"Error deleting {file_name}: {delete_response['error']['message']}")
                else:
                    print(f"Deleted file: {file_name}")

            print("Bucket cleared successfully.")
            
        except Exception as e:
            print(f"Exception during clearing bucket: {e}")