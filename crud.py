from sqlalchemy.orm import Session
from models import User, Employee
from auth import hash_password
from schemas import UserCreate
import pandas as pd

def create_user(db: Session, user: UserCreate):
    hashed_pw = hash_password(user.password)
    db_user = User(
        name = user.name,
        email = user.email,
        password = hashed_pw
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user_by_email(db : Session, email: str):
    return db.query(User).filter(User.email == email).first()

def get_all_employees(db: Session):
    return db.query(Employee).all()

def import_employee_from_excel(file, db:Session):
    try: 
        df = pd.read_excel(file)
        required_columns = {"EmployeeID", "Name", "Department", "Designation", "Salary"}
        
        if set(df.columns) != required_columns:
            raise ValueError(f"Excel must have columns: {required_columns}")
        
        added=0
        skipped=0
        duplicate=0
        
        for index, row in df.iterrows():
            if pd.isna(row["EmployeeID"]):
                skipped +=1
                continue
            
            employee_id = int(row["EmployeeID"])
            
            existing = db.query(Employee).filter(Employee.EmployeeID == employee_id).first()
            if existing:
                duplicate +=1
                continue
            
            name = str(row["Name"]) if not pd.isna(row["Name"]) else "Unknown"
            department  = str(row["Department"]) if not pd.isna(row["Department"]) else "Unknown"
            designation  = str(row["Designation"]) if not pd.isna(row["Designation"]) else "Unknown"
            salary = str(row["Salary"]) if not pd.isna(row["Salary"]) else "0.0"
            
            employee = Employee(
                EmployeeID = employee_id,
                Name = name,
                Department = department,
                Designation = designation,
                Salary=salary
            )
            db.add(employee)
            added+=1
            
        db.commit()
        
        return{
            "added":added,
            "skipped": skipped,
            "duplicate": duplicate
        }
    except Exception as e:
        raise ValueError(f"Import failed: {str(e)}")