"""SQL part: everything that talks to MySQL."""
import mysql.connector

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "students",
}
TABLE = "names"  # change this if your table has another name

DatabaseError = mysql.connector.Error


def _run(query, params=(), fetch=False):
    """Open a connection, run one query and close the connection."""
    connection = mysql.connector.connect(**DB_CONFIG)
    try:
        cursor = connection.cursor()
        cursor.execute(query, params)
        if fetch:
            return cursor.fetchall()
        connection.commit()
    finally:
        connection.close()


def get_students(search=""):
    """Return all students, or only those matching an ID or part of a name."""
    query = f"SELECT id, name, age, score FROM {TABLE}"
    params = ()
    if search.isdecimal():
        query += " WHERE id = %s"
        params = (int(search),)
    elif search:
        query += " WHERE name LIKE %s"
        params = (f"%{search}%",)
    return _run(query + " ORDER BY id", params, fetch=True)


def add_student(name, age, score):
    # The new ID is the biggest ID + 1, so it works with or without AUTO_INCREMENT
    query = (f"INSERT INTO {TABLE} (id, name, age, score) "
             f"SELECT COALESCE(MAX(id), 0) + 1, %s, %s, %s FROM {TABLE}")
    _run(query, (name, age, score))


def update_student(student_id, name, age, score):
    query = f"UPDATE {TABLE} SET name = %s, age = %s, score = %s WHERE id = %s"
    _run(query, (name, age, score, student_id))


def delete_student(student_id):
    _run(f"DELETE FROM {TABLE} WHERE id = %s", (student_id,))
