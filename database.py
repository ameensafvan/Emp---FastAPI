from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, Session

DATABASE_URL = "mysql+pymysql://root:Ameen%40123@localhost:3306/demo"
#used for connecting database
engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind = engine)

Base = declarative_base()


#dependancy fuction it is helping to us for database session for each req
def get_db():
    datab = SessionLocal()
    try:
        yield datab 
    finally:
        datab.close()