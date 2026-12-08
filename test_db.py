
import psycopg

try:
    connection = psycopg.connect(
        host="localhost",
        port=5432,
        dbname="task_management",
        user="taskuser",
        password="TaskPassword123!"
    )

    print("Successfully connected to PostgreSQL!")

    connection.close()

except Exception as error:
    print("Database connection failed:")
    print(error)
