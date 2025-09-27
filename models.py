from sqlalchemy import Column, Integer, String, Float

from database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key = True, index = True)
    name = Column(String(100))
    email = Column(String(100), unique = True, index = True, nullable = False)
    password = Column(String(100))
    

class Employee(Base):
    __tablename__ = "employees"
    
    EmployeeID = Column(Integer, primary_key= True, index= True)
    Name = Column(String(100))
    Department = Column(String(100))
    Designation = Column(String(100))
    Salary = Column(Float)
    



