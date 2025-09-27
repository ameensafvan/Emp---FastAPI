from fastapi import FastAPI, Request, Depends, Form, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from starlette.status import HTTP_302_FOUND
from sqlalchemy.orm import Session
from jose import JWTError

from auth import hash_password, varify_password, create_access_token, decode_access_token
from database import get_db,engine, Base
from schemas import UserCreate
from crud import create_user, get_user_by_email, get_all_employees,import_employee_from_excel
import json


#Initialization
app = FastAPI()

templates = Jinja2Templates(directory = "templates")

app.mount("/static", StaticFiles(directory="static"), name="static")

Base.metadata.create_all(bind=engine)


def get_current_user(request: Request, db: Session = Depends (get_db)):
    token = request.cookies.get("access_token")
    if not token:
        msg = "please login first"
        return RedirectResponse(f"/login?msg={msg}",status_code= HTTP_302_FOUND)
    
    user_data = decode_access_token(token)
    if not user_data:
        msg="Session expired. Please login again"
        return RedirectResponse(f"/login?msg={msg}",status_code= HTTP_302_FOUND)
    
    email = user_data.get("sub")
    user = get_user_by_email(db, email)
    
    if not user:
        msg="User not found. Please login again"
        return RedirectResponse(f"/login?msg={msg}",status_code= HTTP_302_FOUND)
    
    return user

@app.get("/")
def home(request: Request):
    return RedirectResponse("/index.html")
    

@app.get("/register", response_class= HTMLResponse)
def register_page(request: Request):
    msg = request.query_params.get("msg")
    return templates.TemplateResponse("register.html",{"request": request, "msg":msg})

@app.get("/login", response_class = HTMLResponse)
def login_page(request: Request):
    msg = request.query_params.get("msg")
    return templates.TemplateResponse("login.html", {"request": request, "msg": msg})



@app.post("/register")
def register_user(
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db)
):
    if password != confirm_password:
        msg = "Password do not match"
        return RedirectResponse(f"/register?msg={msg}", status_code=302)
    
    user_data = UserCreate(name = name, email= email, password= password)
    existing_user = get_user_by_email(db, email)
    if existing_user:
        msg="User already exist"
        return RedirectResponse(f"/register?msg={msg}", status_code=302)
        
    create_user(db, user_data)
    return RedirectResponse("/login", status_code = 302)


@app.post("/login")
def login_user(
    email : str = Form(...),
    password : str = Form(...),
    db: Session = Depends(get_db)
):
    user = get_user_by_email(db, email)
    if user is None:
        msg = "Invalid email or password"
        return RedirectResponse(f"/login?msg={msg}", status_code=302)
    if not varify_password(password, user.password):
        msg = "Invalid email or password"
        return RedirectResponse(f"/login?msg={msg}", status_code=302)
    
    token = create_access_token(data= {"sub":user.email})
    response = RedirectResponse("/employees", status_code = 302)
    response.set_cookie("access_token", token, httponly=True)
    return response



@app.get("/logout")
def logout():
    response = RedirectResponse("/login", status_code = 302)
    response.delete_cookie("access_token")
    return response


@app.get("/employees", response_class = HTMLResponse)
def employees_page(
    request: Request,
    db: Session = Depends(get_db),
    user= Depends(get_current_user),
    page : int = 1):
    
    employees = get_all_employees(db)
    
    per_page = 15
    total = len(employees)
    start = (page -1) * per_page
    end = start + per_page
    all_employees = employees[start:end]
    
    
    total_page = (total + per_page -1)//per_page
    
    msg = request.query_params.get("msg")
    response = templates.TemplateResponse("index.html", {
        "request": request,
        "user": user,
        "employees":all_employees,
        "msg": msg,
        "page": page,
        "total_page": total_page
    })
    return response
    

@app.post("/upload")
async def upload_excel(
    file: UploadFile = File(...),
    db:Session = Depends(get_db),
    user = Depends(get_current_user)):
    
    if not (file.filename.endswith(".xlsx")):
        msg = f"Only Excel files are supported"
        return RedirectResponse(f"/employees?msg={msg}", status_code = 302)
    
    try:
        result = import_employee_from_excel(file.file, db)
        msg = f"Added: {result['added']}, Skipped: {result['skipped']}, Duplicates: {result['duplicate']}"
        return RedirectResponse(f"/employees?msg=Records saved successfully!{msg}",status_code=302)
    except Exception as e:  
        return RedirectResponse(f"/employees?msg=Error: {str(e)}", status_code=302)

