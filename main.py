from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
from models import EmployeeModel
from pydantic import BaseModel
import pandas as pd

#it will help to create tables    
Base.metadata.create_all(bind=engine)

#pydantic models we created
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

#dependancy fuction it is helping to us for database session for each req
def get_db():
    datab = SessionLocal()
    try:
        yield datab 
    finally:
        datab.close()
        
"""
here we are checking file extension,
reading the file 
cleaning the file with help of pandas lib
"""
@app.post("/upload")
async def upload_file(file : UploadFile = File(...), datab: Session = Depends(get_db)):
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
            employee_id = row["EmployeeID"]
            name = row["Name"]
            department = row["Department"]
            designation = row["Designation"]
            salary = row["Salary"]
            
        #checking Employee is already exstiting or not
            existing_emp = datab.query(EmployeeModel)
            existing_emp = existing_emp.filter(EmployeeModel.EmployeeID == employee_id)
            existing_emp = existing_emp.first()
        
            if existing_emp:
                continue
        
            emp = EmployeeModel(
                EmployeeID = employee_id,
                Name = name,
                Department = department,
                Designation = designation,
                Salary = salary
            )
            datab.add(emp) # here we are adding to the database
        
        datab.commit()# here we are saveing
        return {"message":"Records saved successfully!"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload file {str(e)}")


@app.get("/employee")
def get_empployee(datab: Session = Depends(get_db)):
    employees= datab.query(EmployeeModel).all()  #retriving data using query 
    return employees

