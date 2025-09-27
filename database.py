from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

#define and create database connection
SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:Ameen%40123@localhost/emdb"

engine = create_engine(SQLALCHEMY_DATABASE_URL)

#session 
SessionLocal = sessionmaker(autocommit = False, autoflush = False, bind = engine)

#used for models
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()