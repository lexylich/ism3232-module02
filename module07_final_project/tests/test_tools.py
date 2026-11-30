from database import create_tables, find_booking, waiting_requests
from tools import StudioTools

MOVE = {"booking_id": "B101", "new_session_id": "S201"}


def make_tools(tmp_path):
    """Build tools on a fresh test database."""
    db_file = tmp_path / "test.db"
    create_tables(db_file)
    return StudioTools(db_file)


def said(*messages):
    """Turn client messages into a chat history."""
    return [{"role": "user", "content": message} for message in messages]


def test_sessions_lookup_accepts_program_name(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_sessions", {"program_id": "Focus"}, [])
    assert "S201" in reply


def test_unknown_stage_is_rejected(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_program", {"stage": "Retired"}, [])
    assert reply.startswith("The stage must be")


def test_reschedule_files_one_request(tmp_path):
    tools = make_tools(tmp_path)
    history = said("It's booking B101", "Move it to session S201")
    tools.run("request_reschedule", MOVE, history)
    assert len(waiting_requests(tools.db_file)) == 1
    assert find_booking(tools.db_file, "B101")["session_id"] == "S101"


def test_reschedule_needs_typed_booking_id(tmp_path):
    tools = make_tools(tmp_path)
    history = said("Please move my session to S201")
    tools.run("request_reschedule", MOVE, history)
    assert waiting_requests(tools.db_file) == []


def test_full_session_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.request_reschedule("B103", "S102")
    assert reply == "That session is full."
    assert waiting_requests(tools.db_file) == []


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("delete_booking", {}, [])
    assert reply == "There is no tool named delete_booking."
