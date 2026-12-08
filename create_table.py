
import psycopg

connection = psycopg.connect(
    host="localhost",
    port=5432,
    dbname="task_management",
    user="taskuser",
    password="TaskPassword123!"
)

cursor = connection.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        id SERIAL PRIMARY KEY,
        title VARCHAR(200) NOT NULL,
        description TEXT,
        completed BOOLEAN DEFAULT FALSE
    );
""")

connection.commit()

cursor.close()
connection.close()

print("Tasks table created successfully!")
