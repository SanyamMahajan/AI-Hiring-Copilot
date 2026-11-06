import os

from dotenv import load_dotenv
from pymongo import MongoClient


# Load environment variables from .env
load_dotenv()


# Get MongoDB configuration
MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DATABASE = os.getenv("MONGODB_DATABASE")


# Check configuration
if not MONGODB_URI:
    raise ValueError("MONGODB_URI is not set in .env")

if not MONGODB_DATABASE:
    raise ValueError("MONGODB_DATABASE is not set in .env")


# Create MongoDB client
client = MongoClient(MONGODB_URI)


# Select database
db = client[MONGODB_DATABASE]


# Interview sessions collection
interview_sessions_collection = db["interview_sessions"]


def test_database_connection():

    try:
        client.admin.command("ping")

        print("MongoDB connected successfully!")

        return True

    except Exception as e:

        print("MongoDB connection failed:")
        print(e)

        return False