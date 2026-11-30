import sqlite3
from contextlib import closing


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    with closing(sqlite3.connect(db_file)) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(sql, values).fetchall()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows:
        return rows[0]
    return None


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the last row ID."""
    with closing(sqlite3.connect(db_file)) as connection:
        cursor = connection.execute(sql, values)
        connection.commit()
        return cursor.lastrowid


def create_tables(db_file):
    """Create the tables and sample rows from schema.sql."""
    with open("schema.sql") as file:
        script = file.read()
    with closing(sqlite3.connect(db_file)) as connection:
        connection.executescript(script)


def find_programs(db_file, stage):
    """Return the programs for one stage."""
    sql = "SELECT * FROM programs WHERE stage = ? ORDER BY program_id"
    return query_all(db_file, sql, (stage,))


def find_program(db_file, program_id):
    """Look up one program by its exact ID."""
    sql = "SELECT * FROM programs WHERE program_id = ?"
    return query_one(db_file, sql, (program_id,))


def find_sessions(db_file, program_id):
    """Return the sessions for one program."""
    sql = "SELECT * FROM sessions WHERE program_id = ? ORDER BY start_time"
    return query_all(db_file, sql, (program_id,))


def find_session(db_file, session_id):
    """Look up one session by its exact ID."""
    sql = "SELECT * FROM sessions WHERE session_id = ?"
    return query_one(db_file, sql, (session_id,))


def find_exercise(db_file, stage):
    """Return one short exercise for a stage, or None."""
    sql = """SELECT * FROM exercises
             WHERE kind = 'activity' AND stage = ? ORDER BY exercise_id"""
    return query_one(db_file, sql, (stage,))


def find_family_line(db_file):
    """Return one calm answer to the question about plans."""
    sql = "SELECT * FROM exercises WHERE kind = 'line' ORDER BY exercise_id"
    return query_one(db_file, sql)


def find_booking(db_file, booking_id):
    """Look up one booking by its exact ID."""
    sql = "SELECT * FROM bookings WHERE booking_id = ?"
    return query_one(db_file, sql, (booking_id,))


def add_change_request(db_file, booking_id, new_value):
    """File a reschedule request and return its number."""
    sql = "INSERT INTO change_requests (booking_id, new_value) VALUES (?, ?)"
    return change(db_file, sql, (booking_id, new_value))


def find_request(db_file, number):
    """Look up one change request."""
    sql = "SELECT * FROM change_requests WHERE number = ?"
    return query_one(db_file, sql, (number,))


def waiting_requests(db_file):
    """Return the requests staff have not decided yet."""
    sql = "SELECT * FROM change_requests WHERE status = 'waiting' ORDER BY number"
    return query_all(db_file, sql)


def approve_request(db_file, number):
    """Apply a waiting request. Return True if it was approved."""
    request = find_request(db_file, number)
    if request is None or request["status"] != "waiting":
        return False
    with closing(sqlite3.connect(db_file)) as connection, connection:
        connection.execute(
            "UPDATE bookings SET session_id = ? WHERE booking_id = ?",
            (request["new_value"], request["booking_id"]),
        )
        connection.execute(
            "UPDATE change_requests SET status = 'approved' WHERE number = ?",
            (number,),
        )
    return True


def reject_request(db_file, number):
    """Reject a waiting request. Return True if it was rejected."""
    request = find_request(db_file, number)
    if request is None or request["status"] != "waiting":
        return False
    sql = "UPDATE change_requests SET status = 'rejected' WHERE number = ?"
    change(db_file, sql, (number,))
    return True
