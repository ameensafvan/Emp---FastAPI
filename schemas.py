from pydantic import BaseModel, EmailStr

#requestbody
class UserCreate(BaseModel):
    name : str
    email : EmailStr
    password : str
    
#responsebody

class UserOut(BaseModel):
    name : str
    email : EmailStr
    password : str

    class config:
        orm_model =True

class EmployeeCreate(BaseModel):
    EmployeeID: int
    Name: str
    Department: str
    Designation: str
    Salary: float

class EmployeeOut(BaseModel):
    EmployeeID: int
    Name: str
    Department: str
    Designation: str
    Salary: float
    
    class config:
        orm_model = True
