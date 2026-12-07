import re

import database

STAGES = ["Exploring", "Narrowing", "Planning", "Launching"]
PROGRAM_IDS = {
    "spark": "P1",
    "focus": "P2",
    "map": "P3",
    "launch": "P4",
    "second look": "P5",
}
TOPICS = [
    "major",
    "behind",
    "family",
    "fear",
    "interests",
    "money",
    "motivation",
    "options",
]
TRY_RESULTS = ["helped", "did not help"]
BAD_STAGE = "The stage must be Exploring, Narrowing, Planning, or Launching."


class StudioTools:
    """Check every tool request before it touches the database."""

    def __init__(self, db_file):
        self.db_file = db_file

    def tool_list(self):
        """Return the tools the model may request."""
        return [
            self.look_up_program,
            self.look_up_sessions,
            self.get_exercise,
            self.get_advice,
            self.get_session_plan,
            self.get_major_info,
            self.get_weekly_try,
            self.report_try,
            self.get_family_line,
            self.request_reschedule,
            self.check_request,
        ]

    def look_up_program(self, stage: str):
        """List programs for a stage: Exploring, Narrowing, Planning, or Launching."""
        stage = stage.strip().title()
        if stage not in STAGES:
            return BAD_STAGE
        lines = []
        for program in database.find_programs(self.db_file, stage):
            lines.append(
                f"{program['name']} ({program['weeks']} weeks, "
                f"${program['price']:.0f}): {program['description']}"
            )
        return " ".join(lines)

    def look_up_sessions(self, program_id: str):
        """List session times and open seats for a program name or ID."""
        text = program_id.strip()
        program_id = PROGRAM_IDS.get(text.lower(), text.upper())
        program = database.find_program(self.db_file, program_id)
        if program is None:
            return "That program was not found."
        lines = []
        for session in database.find_sessions(self.db_file, program_id):
            lines.append(
                f"{session['session_id']} with {session['coach']} on "
                f"{session['start_time']} Eastern, {session['seats_open']} seats open."
            )
        if not lines:
            return f"{program['name']} has no sessions listed."
        return f"{program['name']}: " + " ".join(lines)

    def get_exercise(self, stage: str):
        """Get one short exercise for a stage, or for a session ID like S401."""
        stage = stage.strip()
        intro = ""
        session = database.find_session(self.db_file, stage.upper())
        if session is not None:
            program = database.find_program(self.db_file, session["program_id"])
            stage = program["stage"]
            intro = (
                f"Here is a small try for {session['session_id']} "
                f"({program['name']}, {program['stage']}).\n\n"
            )
        stage = stage.title()
        if stage not in STAGES:
            return BAD_STAGE
        exercise = database.find_exercise(self.db_file, stage)
        if exercise is None:
            return "No exercise was found for that stage."
        parts = [
            f"{exercise['title']} ({exercise['minutes']} minutes): {exercise['prompt']}"
        ]
        if exercise["steps"]:
            parts.append(f"How: {exercise['steps']}")
        if exercise["notice"]:
            parts.append(f"Look for: {exercise['notice']}")
        if intro:
            parts.append("Come back and tell me how it went.")
        return intro + "\n\n".join(parts)

    def get_family_line(self):
        """Get a calm, honest answer to a question about future plans."""
        line = database.find_family_line(self.db_file)
        if line is None:
            return "No line was found."
        return line["prompt"]

    def get_advice(self, topic: str):
        """Get gentle advice on a worry. Topics: major, behind, family, fear, interests, money, motivation, options."""
        topic = topic.strip().lower()
        if topic not in TOPICS:
            return "The topic must be one of: " + ", ".join(TOPICS) + "."
        lines = []
        for row in database.find_advice(self.db_file, topic):
            lines.append(f"{row['title']}: {row['tip']}")
        follow_up = database.find_follow_up(self.db_file, topic)
        if follow_up is not None:
            lines.append(f"Question for you: {follow_up['question']}")
        # A blank line between tips, and before the question, is easier to read
        return "\n\n".join(lines)

    def get_session_plan(self, session_id: str):
        """Describe a session and what the client will work on each week of it."""
        session_id = session_id.strip().upper()
        session = database.find_session(self.db_file, session_id)
        if session is None and session_id.lower() in PROGRAM_IDS:
            # The client named a program, so use its soonest session with open seats
            found = database.find_sessions(
                self.db_file, PROGRAM_IDS[session_id.lower()]
            )
            open_ones = [row for row in found if row["seats_open"] > 0]
            if found:
                session = (open_ones or found)[0]
                session_id = session["session_id"]
        if session is None:
            return "No session with that ID was found. Session IDs look like S201."
        program = database.find_program(self.db_file, session["program_id"])
        details = (
            f"{program['name']} ({program['stage']}) runs {program['weeks']} weeks "
            f"with {session['coach']}, starting {session['start_time']} Eastern, "
            f"for ${program['price']:.0f}."
        )
        if session["seats_open"] < 1:
            opening = (
                f"{session_id} is full right now, so ask about another date. {details} "
                "Here is what it covers."
            )
        else:
            opening = (
                f"{session_id} is a good choice. {details} "
                f"It has {session['seats_open']} seats open."
            )
        weeks = [
            f"Week {row['week']}: {row['focus']}. {row['learn']}"
            for row in database.find_plan(self.db_file, session["program_id"])
        ]
        parts = [opening, "What you will work on:"] + weeks
        parts.append(
            "Question for you: What do you most hope to get out of these "
            f"{program['weeks']} weeks?"
        )
        return "\n\n".join(parts)

    def get_major_info(self, major: str):
        """Give jobs, skills, and next steps for the major the client says they study."""
        row = database.find_major(self.db_file, major)
        if row is None:
            names = ", ".join(database.all_major_names(self.db_file))
            return (
                "There are no notes on that major yet. Notes exist for: "
                f"{names}. Ask the client which is closest, or what they like about it."
            )
        return "\n\n".join(
            [
                row["verdict"],
                f"Jobs you could aim for: {row['jobs']}.",
                f"Skills worth building: {row['skills']}.",
                f"Good moves this year: {row['moves']}.",
                "Question for you: Which of those jobs sounds the most interesting to you, and why?",
            ]
        )

    def get_weekly_try(self, booking_id: str):
        """Suggest one small exercise to try this week for a booking."""
        booking_id = booking_id.strip().upper()
        if database.find_booking(self.db_file, booking_id) is None:
            return "No booking with that ID was found. Booking IDs look like B101."
        exercise = database.next_exercise(self.db_file, booking_id)
        if exercise is None:
            return "No exercise was found for that booking."
        return (
            f"This week's try ({exercise['minutes']} minutes): {exercise['title']}. "
            f"{exercise['prompt']} Come back and tell me if it helped."
        )

    def report_try(self, booking_id: str, result: str):
        """Send staff a check in on how this week's try went: helped or did not help."""
        booking_id = booking_id.strip().upper()
        result = result.strip().lower()
        if database.find_booking(self.db_file, booking_id) is None:
            return "No booking with that ID was found. Booking IDs look like B101."
        if result not in TRY_RESULTS:
            return "The result must be helped or did not help."
        value = database.TRY_PREFIX + result
        number = database.add_change_request(self.db_file, booking_id, value)
        return f"Thanks. Your check in was sent to staff as request {number}."

    def request_reschedule(self, booking_id: str, new_session_id: str):
        """File a request for staff to move a booking to a new session."""
        booking_id = booking_id.strip().upper()
        new_session_id = new_session_id.strip().upper()
        if database.find_booking(self.db_file, booking_id) is None:
            return "No booking with that ID was found. Booking IDs look like B101."
        session = database.find_session(self.db_file, new_session_id)
        if session is None:
            return "No session with that ID was found. Session IDs look like S201."
        if session["seats_open"] < 1:
            return "That session is full."
        number = database.add_change_request(self.db_file, booking_id, new_session_id)
        return f"Request {number} was sent to staff. The booking has not changed yet."

    def check_request(self, number: str):
        """Report what staff decided about a request number."""
        number = str(number).strip()
        if not number.isdecimal():
            return "Request numbers look like 3."
        request = database.find_request(self.db_file, int(number))
        if request is None:
            return f"There is no request {number}."
        start = f"Request {number} for booking {request['booking_id']}"
        if request["status"] == "waiting":
            return f"{start} is waiting for staff."
        return f"{start} was {request['status']}."

    def run(self, name, arguments, history):
        """Run a tool only when every check passes."""
        if name in ("look_up_program", "get_exercise"):
            stage = self.clean(arguments, "stage")
            if stage == "":
                return "The stage is missing. Ask the client where they are."
            if name == "look_up_program":
                return self.look_up_program(stage)
            return self.get_exercise(stage)
        if name == "look_up_sessions":
            program_id = self.clean(arguments, "program_id")
            if program_id == "":
                return "The program is missing. Ask the client which program."
            return self.look_up_sessions(program_id)
        if name == "get_family_line":
            return self.get_family_line()
        if name == "get_advice":
            topic = self.clean(arguments, "topic")
            if topic == "":
                return "The topic is missing. Ask the client what is on their mind."
            return self.get_advice(topic)
        if name == "get_session_plan":
            session_id = self.clean(arguments, "session_id")
            if session_id == "":
                return "The session ID is missing. Ask the client which session."
            return self.get_session_plan(session_id)
        if name == "get_major_info":
            major = self.clean(arguments, "major")
            if major == "":
                return "The major is missing. Ask the client what they study."
            return self.get_major_info(major)
        if name == "get_weekly_try":
            booking_id = self.clean(arguments, "booking_id")
            if booking_id == "":
                return "The booking ID is missing. Ask the client for it."
            if not self.customer_said(history, booking_id):
                return "The client has not given that booking ID. Ask them for it."
            return self.get_weekly_try(booking_id)
        if name == "report_try":
            booking_id = self.clean(arguments, "booking_id")
            result = self.clean(arguments, "result")
            if booking_id == "" or result == "":
                return "The booking ID and the result are both needed."
            if not self.customer_said(history, booking_id):
                return "The client has not given that booking ID. Ask them for it."
            return self.report_try(booking_id, result)
        if name == "request_reschedule":
            booking_id = self.clean(arguments, "booking_id")
            new_session_id = self.clean(arguments, "new_session_id")
            if booking_id == "" or new_session_id == "":
                return "The booking ID and the new session ID are both needed."
            if not self.customer_said(history, booking_id):
                return "The client has not given that booking ID. Ask them for it."
            if not self.customer_said(history, new_session_id):
                return "The client has not given that session ID. Ask them for it."
            return self.request_reschedule(booking_id, new_session_id)
        if name == "check_request":
            number = self.clean(arguments, "number")
            if number == "":
                return "The request number is missing. Ask the client for it."
            if not self.customer_said(history, number):
                return "The client has not given that request number. Ask them for it."
            return self.check_request(number)
        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as trimmed text, or an empty string."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Split text into lowercase words."""
        return re.findall(r"[a-z0-9]+", str(text).lower())

    def customer_said(self, history, text):
        """Return True if the client typed the text as whole words."""
        wanted = " ".join(self.words(text))
        if wanted == "":
            return False
        for message in history:
            if message["role"] == "user":
                said = " ".join(self.words(message["content"]))
                if f" {wanted} " in f" {said} ":
                    return True
        return False
