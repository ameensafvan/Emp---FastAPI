from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
from models import User, Employee
from auth import hash_password, decode_access_token
from jose import JWTError
from schemas import UserCreate
import pandas as pd


Base.metadata.create_all(bind=engine)

app = FastAPI()

# Dependency: DB session for every request
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()




def get_current_user(token : str, db: Session=Depends(get_db)):
    try:
        payload = decode_access_token(token)  
        email = payload.get("sub")            
        
        if email is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        user = db.query(User).filter(User.email == email).first()

        if user is None:
            raise HTTPException(status_code=401, detail="User not found")
        return user  

    except JWTError:
        raise HTTPException(status_code=401, detail="Token decoding error")
    
#Register User
@app.post("/register")
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_pw = hash_password(user.password)
    new_user = User(
        name=user.name,
        email=user.email,
        password=hashed_pw
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User registered successfully", "user_id": new_user.id}

#getting users by email
@app.get("/user/{email}")
def get_user(email: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

#getting all employees detailss
@app.get("/employees")
def get_employees(db: Session = Depends(get_db)):
    return db.query(Employee).all()

#for upload excel files
@app.post("/upload-employees")
async def upload_employees(file: UploadFile = File(...), db: Session = Depends(get_db)):
    try:
        df = pd.read_excel(file.file)
        required_columns = {"EmployeeID", "Name", "Department", "Designation", "Salary"}

        if set(df.columns) != required_columns:
            raise HTTPException(status_code=400, detail=f"Excel must have columns: {required_columns}")

        added = 0
        skipped = 0
        duplicate = 0

        for _, row in df.iterrows():
            if pd.isna(row["EmployeeID"]):
                skipped += 1
                continue

            employee_id = int(row["EmployeeID"])
            exists = db.query(Employee).filter(Employee.EmployeeID == employee_id).first()
            if exists:
                duplicate += 1
                continue

            employee = Employee(
                EmployeeID=employee_id,
                Name=str(row["Name"]) if not pd.isna(row["Name"]) else "Unknown",
                Department=str(row["Department"]) if not pd.isna(row["Department"]) else "Unknown",
                Designation=str(row["Designation"]) if not pd.isna(row["Designation"]) else "Unknown",
                Salary=str(row["Salary"]) if not pd.isna(row["Salary"]) else "0.0"
            )
            db.add(employee)
            added += 1

        db.commit()
        return {
            "message": "Recorded Succesfully",
            "added": added,
            "skipped": skipped,
            "duplicate": duplicate
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Import failed: {str(e)}")
