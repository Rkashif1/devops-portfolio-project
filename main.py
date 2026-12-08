import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import psycopg

app = FastAPI(title="DevOps Task Management API")


# Connect to PostgreSQL
def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "task_management"),
        user=os.getenv("DB_USER", "taskuser"),
        password=os.getenv("DB_PASSWORD", "")
    )


# Define the structure of a task
class Task(BaseModel):
    title: str
    description: str = ""
    completed: bool = False


# CREATE a task
@app.post("/tasks")
def create_task(task: Task):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO tasks (title, description, completed)
        VALUES (%s, %s, %s)
        RETURNING id, title, description, completed
        """,
        (task.title, task.description, task.completed)
    )

    new_task = cursor.fetchone()

    connection.commit()
    cursor.close()
    connection.close()

    return {
        "id": new_task[0],
        "title": new_task[1],
        "description": new_task[2],
        "completed": new_task[3]
    }


# READ all tasks
@app.get("/tasks")
def get_tasks():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT id, title, description, completed FROM tasks ORDER BY id"
    )

    rows = cursor.fetchall()

    cursor.close()
    connection.close()

    return [
        {
            "id": row[0],
            "title": row[1],
            "description": row[2],
            "completed": row[3]
        }
        for row in rows
    ]


# READ one task
@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT id, title, description, completed FROM tasks WHERE id = %s",
        (task_id,)
    )

    row = cursor.fetchone()

    cursor.close()
    connection.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return {
        "id": row[0],
        "title": row[1],
        "description": row[2],
        "completed": row[3]
    }


# UPDATE a task
@app.put("/tasks/{task_id}")
def update_task(task_id: int, updated_task: Task):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE tasks
        SET title = %s, description = %s, completed = %s
        WHERE id = %s
        RETURNING id, title, description, completed
        """,
        (
            updated_task.title,
            updated_task.description,
            updated_task.completed,
            task_id
        )
    )

    row = cursor.fetchone()

    connection.commit()
    cursor.close()
    connection.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return {
        "id": row[0],
        "title": row[1],
        "description": row[2],
        "completed": row[3]
    }


# DELETE a task
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM tasks WHERE id = %s RETURNING id",
        (task_id,)
    )

    deleted = cursor.fetchone()

    connection.commit()
    cursor.close()
    connection.close()

    if deleted is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return {"message": "Task deleted successfully"}
