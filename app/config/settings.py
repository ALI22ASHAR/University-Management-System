from dotenv import load_dotenv
import os

load_dotenv()


class Settings:
    def __init__(self):
        self.app_name = os.getenv('APP_NAME')
        self.app_version = os.getenv('APP_VERSION')
        self.mongo_uri = os.getenv('MONGO_URI')
        self.database_name = os.getenv('DATABASE_NAME')
        self.jwt_secret_key = os.getenv('JWT_SECRET_KEY')
        self.jwt_algorithm = os.getenv('JWT_ALGORITHM')
        self.access_token_expire_minutes = int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES', '60'))

settings = Settings()
