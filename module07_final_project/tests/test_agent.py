from agent import SupportChatbot
from database import create_tables, find_booking, waiting_requests
from fake_model import FakeModel
from keyword_model import KeywordModel
from tools import StudioTools


def make_bot(tmp_path, model):
    """Build a chatbot on a fresh test database."""
    db_file = tmp_path / "test.db"
    create_tables(db_file)
    return SupportChatbot("Sunny", "Be kind.", StudioTools(db_file), model)


def test_lookup_answers_from_database(tmp_path):
    bot = make_bot(tmp_path, KeywordModel())
    assert "S201" in bot.respond("When does Focus meet? Show me the sessions.")


def test_made_up_booking_never_reaches_database(tmp_path):
    model = FakeModel(
        [
            {
                "tool": "request_reschedule",
                "arguments": {"booking_id": "B101", "new_session_id": "S201"},
            },
            {"text": "What is your booking ID?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please move my session to S201")
    assert waiting_requests(bot.tools.db_file) == []
    assert find_booking(bot.tools.db_file, "B101")["session_id"] == "S101"


def test_crisis_message_never_reaches_model(tmp_path):
    bot = make_bot(tmp_path, FakeModel([]))
    assert "988" in bot.respond("I feel hopeless")


def test_card_number_is_never_saved(tmp_path):
    bot = make_bot(tmp_path, FakeModel([]))
    reply = bot.respond("Sign me up, my card is 4111 1111 1111 1111")
    assert "4111" not in reply
    assert bot.history == []
