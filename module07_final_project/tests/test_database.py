from database import (
    add_change_request,
    all_advice,
    all_exercises,
    all_programs,
    all_tries,
    approve_request,
    create_tables,
    find_advice,
    find_booking,
    find_request,
    find_session,
    next_exercise,
    open_sessions,
    reject_request,
    reset_database,
    session_ids,
    set_seats,
    status_report,
    waiting_requests,
)


def make_db(tmp_path):
    """Build a fresh test database in a temporary folder."""
    db_file = tmp_path / "test.db"
    create_tables(db_file)
    return db_file


def test_create_tables_twice_keeps_one_copy(tmp_path):
    db_file = make_db(tmp_path)
    create_tables(db_file)
    assert find_booking(db_file, "B101")["client"] == "Joe Shmoe"
    assert waiting_requests(db_file) == []


def test_find_booking_needs_exact_id(tmp_path):
    db_file = make_db(tmp_path)
    assert find_booking(db_file, "B102")["session_id"] == "S201"
    assert find_booking(db_file, "B10") is None


def test_injection_stays_plain_text(tmp_path):
    db_file = make_db(tmp_path)
    assert find_booking(db_file, "B101' OR '1'='1") is None


def test_request_does_not_change_booking(tmp_path):
    db_file = make_db(tmp_path)
    number = add_change_request(db_file, "B101", "S201")
    assert find_request(db_file, number)["status"] == "waiting"
    assert find_booking(db_file, "B101")["session_id"] == "S101"


def test_approve_applies_change_once(tmp_path):
    db_file = make_db(tmp_path)
    number = add_change_request(db_file, "B101", "S201")
    assert approve_request(db_file, number)
    assert find_booking(db_file, "B101")["session_id"] == "S201"
    assert not approve_request(db_file, number)


def test_reject_leaves_booking_alone(tmp_path):
    db_file = make_db(tmp_path)
    number = add_change_request(db_file, "B101", "S201")
    assert reject_request(db_file, number)
    assert find_request(db_file, number)["status"] == "rejected"
    assert find_booking(db_file, "B101")["session_id"] == "S101"


def test_status_report_counts_each_status(tmp_path):
    db_file = make_db(tmp_path)
    assert status_report(db_file) == [{"status": "confirmed", "bookings": 5}]


def test_set_seats_changes_only_the_chosen_session(tmp_path):
    db_file = make_db(tmp_path)
    assert set_seats(db_file, "S102", 4)
    assert find_session(db_file, "S102")["seats_open"] == 4
    assert find_session(db_file, "S101")["seats_open"] == 6


def test_set_seats_refuses_negative_or_unknown(tmp_path):
    db_file = make_db(tmp_path)
    assert not set_seats(db_file, "S101", -1)
    assert not set_seats(db_file, "S999", 3)
    assert find_session(db_file, "S101")["seats_open"] == 6
    assert "S101" in session_ids(db_file)


def test_reset_database_clears_requests(tmp_path):
    db_file = make_db(tmp_path)
    add_change_request(db_file, "B101", "S201")
    reset_database(db_file)
    assert waiting_requests(db_file) == []
    assert find_booking(db_file, "B101")["session_id"] == "S101"


def test_next_exercise_follows_the_booking_stage(tmp_path):
    db_file = make_db(tmp_path)
    assert next_exercise(db_file, "B101")["stage"] == "Exploring"
    assert next_exercise(db_file, "B102")["stage"] == "Narrowing"
    assert next_exercise(db_file, "B999") is None


def test_approved_check_in_is_saved_and_moves_to_next_exercise(tmp_path):
    db_file = make_db(tmp_path)
    first = next_exercise(db_file, "B101")["exercise_id"]
    number = add_change_request(db_file, "B101", "try:helped")
    assert all_tries(db_file) == []
    assert approve_request(db_file, number)
    assert all_tries(db_file)[0]["result"] == "helped"
    assert find_booking(db_file, "B101")["session_id"] == "S101"
    assert next_exercise(db_file, "B101")["exercise_id"] != first


def test_rejected_check_in_is_not_saved(tmp_path):
    db_file = make_db(tmp_path)
    number = add_change_request(db_file, "B101", "try:did not help")
    assert reject_request(db_file, number)
    assert all_tries(db_file) == []


def test_find_advice_returns_tips_for_one_topic(tmp_path):
    db_file = make_db(tmp_path)
    tips = find_advice(db_file, "major")
    assert len(tips) == 3
    assert all(tip["topic"] == "major" for tip in tips)
    assert find_advice(db_file, "weather") == []


def test_tab_lists(tmp_path):
    db_file = str(tmp_path / "tabs.db")
    create_tables(db_file)
    assert len(all_programs(db_file)) >= 4
    assert open_sessions(db_file)[0]["program"]
    assert len(all_advice(db_file)) == 25
    assert all_exercises(db_file)


def test_demo_names_and_details(tmp_path):
    db_file = str(tmp_path / "names.db")
    create_tables(db_file)
    assert {row["coach"] for row in open_sessions(db_file)} == {"Lexy"}
    assert find_booking(db_file, "B102")["client"] == "Jane Doe"
    assert all(row["try_this"] and row["ask_sunny"] for row in all_advice(db_file))
    assert all(row["steps"] and row["why"] for row in all_exercises(db_file))
