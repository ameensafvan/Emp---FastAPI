from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, Form
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
from models import EmployeeModel
from pydantic import BaseModel
import pandas as pd
from datetime import timedelta
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import text

from auth import create_access_token, decode_access_token,current_user,pwd_context, ACCESS_TOKEN_EXP_MIN
from database import get_db
from models import UserModel


#it will help to create tables    
Base.metadata.create_all(bind=engine)

#pydantic models we created
class UserCreate(BaseModel):
    username : str
    email: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str
    
class Employee(BaseModel):
    EmployeeId : int
    Name : str
    Department : str
    Designation : str
    Salary : float
    
    class Config:
        orm_mode = True

#here we are initilize app
app = FastAPI()




@app.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    
    if db.query(UserModel).filter(UserModel.username == user.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")
    
    hashed_password = pwd_context.hash(user.password)
    
    # new_user = UserModel(username=user.username, email=user.email, password=hashed_password)
    # db.add(new_user)
    # db.commit()
    # return {"msg": "User registered successfully"}
    try:
        db.execute (text("CALL RegisterUser(:uname, :uemail, :upass)"), {
            "uname": user.username,
            "uemail": user.email,
            "upass": hashed_password
        })
        db.commit()
        return {"msg": "User registered successfully (via stored procedure)"}
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Registration failed: {str(e)}")


@app.post("/login")
def login(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(UserModel).filter(UserModel.username == username).first()
    if not user or not pwd_context.verify(password, user.password):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}


        
"""
here we are checking file extension,
reading the file 
cleaning the file with help of pandas lib
"""
@app.post("/upload")
async def upload_file(file : UploadFile = File(...), datab: Session = Depends(get_db),user=Depends(current_user)):
    #checking file extension
    uploaded_filename = file.filename
    if uploaded_filename != "employees.xlsx":
        raise HTTPException(status_code=400, detail="file name must be employees.xlsx")
    
    
    try:
        #it is reading excel data
        df = pd.read_excel(file.file)
        
        #checking excel header and table header are same or not
        req_col = ["EmployeeID", "Name", "Department", "Designation", "Salary"]
        excel_col = list(df.columns)
        if excel_col != req_col:
            raise  HTTPException (status_code=400, detail=f"uploading Excel must be these columns {req_col}")
        
        #remove rows any missing values
        df = df.dropna()
        
        for _,row in df.iterrows():
            datab.execute(
                text("CALL InsertEmployee(:emp_id, :name, :dept, :desig, :salary)"),
                {
                    "emp_id": int(row["EmployeeID"]),
                    "name": row["Name"],
                    "dept": row["Department"],
                    "desig": row["Designation"],
                    "salary": float(row["Salary"])
                }
            )
            
        # #checking Employee is already exstiting or not
        #     existing_emp = datab.query(EmployeeModel)
        #     existing_emp = existing_emp.filter(EmployeeModel.EmployeeID == employee_id)
        #     existing_emp = existing_emp.first()
        
        #     if existing_emp:
        #         continue
        
        #     emp = EmployeeModel(
        #         EmployeeID = employee_id,
        #         Name = name,
        #         Department = department,
        #         Designation = designation,
        #         Salary = salary
        #     )
        #     datab.add(emp) # here we are adding to the database
        
        datab.commit()# here we are saveing
        return {"message":"Records saved successfully!"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload file {str(e)}")


@app.get("/employee")
def get_employee(datab: Session = Depends(get_db),user=Depends(current_user)):
    # employees= datab.query(EmployeeModel).all()  #retriving data using query 
    # return employees
    
    result = datab.execute(text("CALL get_all_employees()"))
    employees = result.fetchall()

    return [
        {
            "EmployeeID": row[0],
            "Name": row[1],
            "Department": row[2],
            "Designation": row[3],
            "Salary": row[4]
        }
        for row in employees
    ]


