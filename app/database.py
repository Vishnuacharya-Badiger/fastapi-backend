from sqlalchemy import create_engine 
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import sessionmaker
from .config import settings


SQLALCHEMY_DATABASE_URL = f'postgresql://{settings.database_username}:{settings.database_password}@{settings.database_hostname}:{settings.database_port}/{settings.database_name}'

engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autocommit = False, autoflush= False, bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


#_______________________THE CODE BELOW IS NOT NECESSARY WE USE SQLALCHEMY TO DO IT INSTEAD__________________
# setting up a connection to our db we do it in a try block cause connections can fail and we always put 
# vunrable code that could fail in a try block.
#####

# import psycopg2
# from psycopg2.extras import RealDictCursor
# import time

#####
# while True:
#     try:
#         conn = psycopg2.connect(host = 'localhost', database = 'fastapi', user = 'postgres', 
#                             password = 'password123', cursor_factory=RealDictCursor)
#         cursor = conn.cursor()
#         print("Database connected sucessfully!")
#         break
#     except Exception as error:
#         print("Connection to database failed.")
#         print("Error: ", error)
#         time.sleep(2)
