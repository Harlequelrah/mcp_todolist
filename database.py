from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from pydantic_settings import  BaseSettings,SettingsConfigDict

from pydantic import Secret
class Settings(BaseException):
    database_name:str
    database_username:str
    database_password:Secret
    database_server:str
    database_connector:str

    @property
    def database_url(self)->str:
        return f"{self.database_connector}://{self.database_username}:{self.database_password}@{self.database_server}/{self.database_name}"

