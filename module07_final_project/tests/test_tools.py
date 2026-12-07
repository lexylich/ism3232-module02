from database import all_tries, create_tables, find_booking, waiting_requests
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


def test_weekly_try_needs_typed_booking_id(tmp_path):
    tools = make_tools(tmp_path)
    args = {"booking_id": "B101"}
    assert "not given" in tools.run("get_weekly_try", args, said("Give me a try"))
    reply = tools.run("get_weekly_try", args, said("I am B101, what should I try?"))
    assert reply.startswith("This week's try")


def test_report_try_files_a_request_and_saves_nothing(tmp_path):
    tools = make_tools(tmp_path)
    args = {"booking_id": "B101", "result": "helped"}
    tools.run("report_try", args, said("Booking B101, it helped"))
    assert len(waiting_requests(tools.db_file)) == 1
    assert all_tries(tools.db_file) == []


def test_report_try_refuses_an_invented_result(tmp_path):
    tools = make_tools(tmp_path)
    args = {"booking_id": "B101", "result": "life changing"}
    tools.run("report_try", args, said("Booking B101"))
    assert waiting_requests(tools.db_file) == []


def test_advice_reads_tips_for_a_topic(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("get_advice", {"topic": "Major"}, [])
    assert "academic advisor" in reply


def test_advice_refuses_an_unknown_topic(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("get_advice", {"topic": "lottery"}, [])
    assert reply.startswith("The topic must be one of")


def test_get_advice_ends_with_a_question_for_the_client(tmp_path):
    db_file = str(tmp_path / "advice.db")
    create_tables(db_file)
    reply = StudioTools(db_file).get_advice("major")
    assert "Question for you:" in reply


def test_session_plan_lists_every_week(tmp_path):
    db_file = str(tmp_path / "plan.db")
    create_tables(db_file)
    reply = StudioTools(db_file).get_session_plan("s401")
    assert "good choice" in reply
    assert "Week 6:" in reply
    assert "No session" in StudioTools(db_file).get_session_plan("S999")


def test_session_plan_says_when_a_session_is_full(tmp_path):
    db_file = str(tmp_path / "full.db")
    create_tables(db_file)
    assert "full" in StudioTools(db_file).get_session_plan("S102")


def test_major_info_finds_the_major_and_its_jobs(tmp_path):
    db_file = str(tmp_path / "major.db")
    create_tables(db_file)
    tools = StudioTools(db_file)
    reply = tools.get_major_info(
        "my major is business analytics and information system"
    )
    assert "business analyst" in reply
    assert "no notes" in tools.get_major_info("underwater basket weaving").lower()
