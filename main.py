import shutil

from fastapi import FastAPI, File, UploadFile
from fastapi import Depends
from sqlalchemy.orm import Session
from db import SessionLocal, engine
from models import Base, Todo, User
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os

from utility import create_access_token, get_current_user, hash_password, verify_password
from helper import *
from pypdf import PdfReader

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


Base.metadata.create_all(bind=engine)

class TodoCreate(BaseModel):
    task: str

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# @app.get("/")
# def get_todo(db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
#     return db.query(Todo).all()

# @app.post("/todos")
# def add_todo(task:TodoCreate, db : Session = Depends(get_db), current_user: str = Depends(get_current_user)):
#     new_todo = Todo(task=task.task)
#     db.add(new_todo)
#     db.commit()
#     return {"message": f"Todo '{task.task}' added successfully!"}

# @app.delete("/todos/{todo_id}")
# def delete_task(todo_id:int, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
#      todo = db.query(Todo).filter(Todo.id == todo_id).first()
#      if not todo:
#          return {"message": f"Todo with id {todo_id} not found"}
#      db.delete(todo)
#      db.commit()
#      return {"message": f"Todo with id {todo_id} deleted"}

# @app.put("/todos/{todo_id}")
# def update_todo(todo_id: int, task: str, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
#     todo = db.query(Todo).filter(Todo.id == todo_id).first()
#     if not todo:
#         return {"message": f"Todo with id {todo_id} not found"}
#     todo.task = task
#     db.commit()
#     return {"message": f"Todo with id {todo_id} updated"}


# @app.post("/signup")
# def signup(name: str, email: str, password: str, db: Session = Depends(get_db)):
#     hashed_password = hash_password(password)
#     new_user = User(name=name, email=email, password=hashed_password)
#     db.add(new_user)
#     db.commit()
#     return {"message": f"User '{name}' created successfully!"}

# @app.post("/login")
# def login(name: str, password: str, db: Session = Depends(get_db)):
#     user = db.query(User).filter(User.name == name).first()
#     if not user or not verify_password(password, user.password):
#         return {"message": "Invalid username or password"}
#     access_token = create_access_token(data={"sub": user.name})
#     return {"access_token": access_token, "token_type": "bearer"}



@app.post("/upload-pdf")
def upload_pdf(file: UploadFile = File(...)):
    os.makedirs("uploads", exist_ok=True)
    with open(f"uploads/{file.filename}", "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    reader = PdfReader(f"uploads/{file.filename}")
    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""
    chunks = chunk_data(text)
    print(chunks)
    embeddings = embedd(chunks)
    print(embeddings)

    add_collection(chunks, embeddings)

    return {"file_upload" : "successfull"}



@app.get("/user-query")
def user_query(query: str):

    if query.strip() == "":
        return {"response" : "empty string"}
    
    embeddings = embedd(query)
    data = search_collection(embeddings)
    print("data: ", data)

    answer = generate_answer(data, query)

    return {"answer" : answer}