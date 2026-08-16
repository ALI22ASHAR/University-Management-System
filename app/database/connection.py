from pymongo import MongoClient

from app.config.settings import settings


client = MongoClient(settings.mongo_uri)

db = client[settings.database_name]

db.marks.create_index(
    [
        ("student_id", 1),
        ("assessment_id", 1)
    ],
    unique=True
)