import os
from uuid import UUID, uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Temporary in-memory storage
todos: list[dict] = []


class TodoItem(BaseModel):
    id: UUID = Field(default_factory=uuid4, alias="_id")
    content: str

    model_config = {"populate_by_name": True}


class TodoItemCreate(BaseModel):
    content: str


@app.post("/todos", response_model=TodoItem)
async def create_todo(item: TodoItemCreate):
    new_todo = TodoItem(content=item.content)
    todo_dict = new_todo.model_dump(by_alias=True)
    todos.append(todo_dict)
    return new_todo


@app.get("/todos", response_model=list[TodoItem])
async def read_todos():
    return todos


@app.delete("/todos/{todo_id}")
async def delete_todo(todo_id: UUID):
    for i, todo in enumerate(todos):
        if todo["_id"] == todo_id:
            del todos[i]
            return {"message": "Todo deleted successfully"}

    raise HTTPException(status_code=404, detail="Todo not found")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)