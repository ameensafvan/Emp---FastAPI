from sqlalchemy import Column, Integer, String, Float
from database import Base



#user model
class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, index=True)
    email = Column(String(100))
    password = Column(String(200))

#employee models
class EmployeeModel(Base):
    __tablename__ = "employees"
    
    EmployeeID = Column(Integer, primary_key = True, index = True)
    Name = Column(String(100))
    Department = Column(String(100))
    Designation = Column(String(100))
    Salary = Column(Float)