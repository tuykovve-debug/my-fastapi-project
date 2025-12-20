from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import databases
import sqlalchemy

DATABASE_URL = "sqlite:///./data/todo.db"

database = databases.Database(DATABASE_URL)
metadata = sqlalchemy.MetaData()

todos = sqlalchemy.Table(
    "todos",
    metadata,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True, index=True),
    sqlalchemy.Column("title", sqlalchemy.String, index=True),
    sqlalchemy.Column("description", sqlalchemy.String, nullable=True),
    sqlalchemy.Column("completed", sqlalchemy.Boolean, default=False),
)

engine = sqlalchemy.create_engine(DATABASE_URL)
metadata.create_all(engine)

app = FastAPI()

class Todo(BaseModel):
    id: int
    title: str
    description: str = None
    completed: bool = False

class TodoCreate(BaseModel):
    title: str
    description: str = None
    completed: bool = False

@app.on_event("startup")
async def startup():
    await database.connect()

@app.on_event("shutdown")
async def shutdown():
    await database.disconnect()

@app.post("/items", response_model=Todo)
async def create_todo(todo: TodoCreate):
    query = todos.insert().values(
        title=todo.title,
        description=todo.description,
        completed=todo.completed
    )
    last_id = await database.execute(query)
    return {**todo.dict(), "id": last_id}

@app.get("/items", response_model=List[Todo])
async def get_todos():
    query = todos.select()
    return await database.fetch_all(query)

@app.get("/items/{item_id}", response_model=Todo)
async def get_todo(item_id: int):
    query = todos.select().where(todos.c.id == item_id)
    todo = await database.fetch_one(query)
    if todo is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return todo

@app.put("/items/{item_id}", response_model=Todo)
async def update_todo(item_id: int, todo: TodoCreate):
    query = todos.update().where(todos.c.id == item_id).values(
        title=todo.title,
        description=todo.description,
        completed=todo.completed
    )
    await database.execute(query)
    return {**todo.dict(), "id": item_id}

@app.delete("/items/{item_id}")
async def delete_todo(item_id: int):
    query = todos.delete().where(todos.c.id == item_id)
    await database.execute(query)
    return {"detail": "Deleted"}