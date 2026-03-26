# database/mongo.py
from pymongo import MongoClient

def get_mongo_db(db_name="ai_parser"):
    MONGO_URI = "mongodb://localhost:27017"
    client = MongoClient(MONGO_URI)
    return client[db_name]
