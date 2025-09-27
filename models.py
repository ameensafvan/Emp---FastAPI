from sqlalchemy import Column, Integer, String, Float
from database import Base

#employee models
class EmployeeModel(Base):
    __tablename__ = "employees"
    
    EmployeeID = Column(Integer, primary_key = True, index = True)
    Name = Column(String(100))
    Department = Column(String(100))
    Designation = Column(String(100))
    Salary = Column(Float)