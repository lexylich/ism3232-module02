import re
import sqlite3
from contextlib import closing

TRY_PREFIX = "try:"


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
    if request["new_value"].startswith(TRY_PREFIX):
        return approve_try(db_file, request)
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


def approve_try(db_file, request):
    """Save an approved check in in the tries table. Return True if it was saved."""
    exercise = next_exercise(db_file, request["booking_id"])
    if exercise is None:
        return False
    result = request["new_value"][len(TRY_PREFIX) :]
    with closing(sqlite3.connect(db_file)) as connection, connection:
        connection.execute(
            "INSERT INTO tries (booking_id, exercise_id, result) VALUES (?, ?, ?)",
            (request["booking_id"], exercise["exercise_id"], result),
        )
        connection.execute(
            "UPDATE change_requests SET status = 'approved' WHERE number = ?",
            (request["number"],),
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


def all_bookings(db_file):
    """Return every booking."""
    return query_all(db_file, "SELECT * FROM bookings ORDER BY booking_id")


def status_report(db_file):
    """Count the bookings in each status."""
    sql = """SELECT status, COUNT(*) AS bookings FROM bookings
             GROUP BY status ORDER BY status"""
    return query_all(db_file, sql)


def session_ids(db_file):
    """Return every session ID, for a dropdown."""
    rows = query_all(db_file, "SELECT session_id FROM sessions ORDER BY session_id")
    return [row["session_id"] for row in rows]


def set_seats(db_file, session_id, seats):
    """Set the open seats for one session. Return True if that session changed."""
    if seats < 0:
        return False
    sql = "UPDATE sessions SET seats_open = ? WHERE session_id = ?"
    with closing(sqlite3.connect(db_file)) as connection, connection:
        cursor = connection.execute(sql, (seats, session_id))
    return cursor.rowcount == 1


def reset_database(db_file):
    """Drop every table and rebuild from schema.sql. change_requests goes first."""
    tables = [
        "change_requests",
        "tries",
        "bookings",
        "exercises",
        "sessions",
        "programs",
    ]
    with closing(sqlite3.connect(db_file)) as connection, connection:
        for table in tables:
            # Table names cannot use ? placeholders. These come from the fixed list.
            connection.execute(f"DROP TABLE IF EXISTS {table}")
    create_tables(db_file)


def find_exercises(db_file, stage):
    """Return every short exercise for a stage."""
    sql = """SELECT * FROM exercises
             WHERE kind = 'activity' AND stage = ? ORDER BY exercise_id"""
    return query_all(db_file, sql, (stage,))


def booking_stage(db_file, booking_id):
    """Return the stage of the program a booking is in, or None."""
    sql = """SELECT programs.stage FROM bookings
             JOIN sessions ON sessions.session_id = bookings.session_id
             JOIN programs ON programs.program_id = sessions.program_id
             WHERE bookings.booking_id = ?"""
    row = query_one(db_file, sql, (booking_id,))
    if row is None:
        return None
    return row["stage"]


def count_tries(db_file, booking_id):
    """Return how many check ins staff approved for a booking."""
    sql = "SELECT COUNT(*) AS total FROM tries WHERE booking_id = ?"
    return query_one(db_file, sql, (booking_id,))["total"]


def next_exercise(db_file, booking_id):
    """Pick this week's exercise for a booking. It moves on after each check in."""
    stage = booking_stage(db_file, booking_id)
    if stage is None:
        return None
    exercises = find_exercises(db_file, stage)
    if not exercises:
        return None
    return exercises[count_tries(db_file, booking_id) % len(exercises)]


def all_tries(db_file):
    """Return every approved check in."""
    return query_all(db_file, "SELECT * FROM tries ORDER BY number")


def find_advice(db_file, topic):
    """Return the advice rows for one topic."""
    sql = "SELECT * FROM advice WHERE topic = ? ORDER BY advice_id"
    return query_all(db_file, sql, (topic,))


def all_programs(db_file):
    """Return every program, in ID order."""
    return query_all(db_file, "SELECT * FROM programs ORDER BY program_id")


def open_sessions(db_file):
    """Return every session with its program name, soonest first."""
    sql = """SELECT sessions.session_id, programs.name AS program, sessions.coach,
                    sessions.start_time, programs.weeks, programs.price,
                    sessions.seats_open
             FROM sessions JOIN programs ON programs.program_id = sessions.program_id
             ORDER BY sessions.start_time"""
    return query_all(db_file, sql)


def all_advice(db_file):
    """Return every advice row."""
    return query_all(db_file, "SELECT * FROM advice ORDER BY advice_id")


def all_exercises(db_file):
    """Return every short activity."""
    sql = "SELECT * FROM exercises WHERE kind = 'activity' ORDER BY exercise_id"
    return query_all(db_file, sql)


def find_follow_up(db_file, topic):
    """Return the follow up question row for one advice topic, or None."""
    sql = "SELECT * FROM follow_ups WHERE topic = ?"
    return query_one(db_file, sql, (topic,))


def find_major(db_file, text):
    """Return the first major whose keywords appear in the text, or None."""
    lowered = text.lower()
    for row in query_all(db_file, "SELECT * FROM major_info ORDER BY rowid"):
        for pattern in row["keywords"].split("|"):
            if re.search(pattern, lowered):
                return row
    return None


def all_major_names(db_file):
    """Return the names of every major we have notes on."""
    rows = query_all(db_file, "SELECT name FROM major_info ORDER BY rowid")
    return [row["name"] for row in rows]


def find_plan(db_file, program_id):
    """Return the week by week plan for a program."""
    sql = "SELECT * FROM plan_weeks WHERE program_id = ? ORDER BY week"
    return query_all(db_file, sql, (program_id,))
