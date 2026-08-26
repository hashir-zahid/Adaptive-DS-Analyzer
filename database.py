import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

# Replace this with your actual MongoDB Atlas connection string
MONGO_URL = os.getenv("MONGO_URL") or os.getenv("MONGODB_URI", "mongodb://localhost:27017")

client = MongoClient(MONGO_URL)

# Database and Collections setup
db = client["adaptive_ds_analyzer"]
projects_collection = db["projects"]
versions_collection = db["versions"]

def get_mongo_db():
    return db