import os
from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi

def setup_mongodb():
    try:
        # Connect to MongoDB Atlas
        uri = os.environ["MONGODB_URI"]

        client = MongoClient(uri, server_api=ServerApi('1'))

        db = client["sqlite_databases"]
        
        client.admin.command('ping')
        db = client["sqlite_databases"]
        print("Pinged your deployment. You successfully connected to MongoDB!")

        return db
    
    except Exception as e:
        print(f"Connection failed: {e}")  

        return None  