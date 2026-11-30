from database import (
    add_change_request,
    approve_request,
    create_tables,
    find_booking,
    find_request,
    reject_request,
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
    assert find_booking(db_file, "B101")["client"] == "Sam Rivera"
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
