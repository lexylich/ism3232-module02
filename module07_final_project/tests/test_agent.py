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


def test_offline_mode_files_a_reschedule_without_ai(tmp_path):
    bot = make_bot(tmp_path, KeywordModel())
    bot.respond("I want to move my session")
    bot.respond("It's booking B101")
    reply = bot.respond("Move it to session S201")
    assert "sent to staff" in reply
    assert len(waiting_requests(bot.tools.db_file)) == 1


def test_offline_mode_does_not_file_without_a_booking_id(tmp_path):
    bot = make_bot(tmp_path, KeywordModel())
    bot.respond("Please move my session to S201")
    assert waiting_requests(bot.tools.db_file) == []


def test_offline_weekly_try_and_check_in(tmp_path):
    bot = make_bot(tmp_path, KeywordModel())
    bot.respond("Can I try one thing this week?")
    reply = bot.respond("My booking is B101")
    assert reply.startswith("This week's try")
    bot.respond("It helped, thanks")
    assert len(waiting_requests(bot.tools.db_file)) == 1


def test_offline_advice_comes_from_the_database(tmp_path):
    bot = make_bot(tmp_path, KeywordModel())
    assert "academic advisor" in bot.respond("I hate my major, any advice?")
    assert "Test before you commit" in bot.respond("I'm scared of picking wrong")


def test_offline_bot_asks_another_question_after_the_client_answers(tmp_path):
    db_file = str(tmp_path / "chat.db")
    create_tables(db_file)
    bot = SupportChatbot("Sunny", "rules", StudioTools(db_file), KeywordModel())
    first = bot.respond("I hate my major, any advice?")
    assert "Question for you:" in first
    second = bot.respond("I liked my statistics class")
    assert second.endswith("?")
    assert "Question for you:" not in second


def test_offline_bot_follows_a_coding_answer_and_handles_thanks(tmp_path):
    db_file = str(tmp_path / "coding.db")
    create_tables(db_file)
    bot = SupportChatbot("Sunny", "rules", StudioTools(db_file), KeywordModel())
    bot.respond("I hate my major, any advice?")
    reply = bot.respond("I like coding")
    assert "from scratch" in reply
    reply = bot.respond("building new things")
    assert "small thing" in reply
    reply = bot.respond("okay thanks")
    assert "welcome" in reply.lower()


def test_offline_bot_suggests_three_ideas_when_the_client_is_unsure(tmp_path):
    db_file = str(tmp_path / "unsure.db")
    create_tables(db_file)
    bot = SupportChatbot("Sunny", "rules", StudioTools(db_file), KeywordModel())
    bot.respond("I hate my major, any advice?")
    bot.respond("I like coding")
    bot.respond("I like to build")
    reply = bot.respond("idk you tell me")
    assert "1." in reply
    assert "2." in reply
    assert "3." in reply
    assert reply.endswith("?")
    closing = bot.respond("the first one")
    assert "Write that down" in closing


def test_offline_bot_handles_a_major_and_a_session_id(tmp_path):
    db_file = str(tmp_path / "major.db")
    create_tables(db_file)
    bot = SupportChatbot("Sunny", "rules", StudioTools(db_file), KeywordModel())
    reply = bot.respond("my major is cybersecurity")
    assert "security analyst" in reply
    reply = bot.respond("security analyst")
    assert reply.endswith("?")
    assert "good choice" in bot.respond("S301")


def test_offline_bot_answers_a_behind_worry_without_sorting_it_as_a_like(tmp_path):
    db_file = str(tmp_path / "behind.db")
    create_tables(db_file)
    bot = SupportChatbot("Sunny", "rules", StudioTools(db_file), KeywordModel())
    bot.respond("I feel behind my friends")
    reply = bot.respond("people my age who have their own businesses")
    assert "own business" in reply
    assert "Liking people" not in reply
    assert "timeline" in reply


def test_offline_bot_gives_a_try_for_the_session_already_chosen(tmp_path):
    db_file = str(tmp_path / "try.db")
    create_tables(db_file)
    bot = SupportChatbot("Sunny", "rules", StudioTools(db_file), KeywordModel())
    bot.respond("S401")
    reply = bot.respond("try one thing this week")
    assert "S401" in reply
    assert "First message" in reply
    assert "booking ID" not in reply


def test_offline_bot_gives_a_try_even_with_no_id(tmp_path):
    db_file = str(tmp_path / "noid.db")
    create_tables(db_file)
    bot = SupportChatbot("Sunny", "rules", StudioTools(db_file), KeywordModel())
    reply = bot.respond("Can I try one thing this week?")
    assert "minutes" in reply
    assert "booking ID" not in reply


def test_offline_bot_sends_the_plan_when_the_client_says_they_booked(tmp_path):
    db_file = str(tmp_path / "booked.db")
    create_tables(db_file)
    bot = SupportChatbot("Sunny", "rules", StudioTools(db_file), KeywordModel())
    ask = bot.respond("I booked a session")
    assert "Which session" in ask
    plan = bot.respond("S201")
    assert "S201 is a good choice" in plan
    assert "Week 4:" in plan
    by_id = SupportChatbot("Sunny", "rules", StudioTools(db_file), KeywordModel())
    assert "Week 6:" in by_id.respond("I booked S401")
    by_name = SupportChatbot("Sunny", "rules", StudioTools(db_file), KeywordModel())
    assert "Focus" in by_name.respond("I just signed up for Focus")
