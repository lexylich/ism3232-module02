# keyword_model.py
# Author: Lexy Lichtenstein

import re

PROGRAMS = ["second look", "spark", "focus", "map", "launch"]
TOPIC_WORDS = {
    "major": r"\bmajor\b",
    "behind": r"\bbehind\b|\bfriends\b",
    "family": r"\bparents?\b|\bfamily\b|\bpressur",
    "fear": r"afraid|scared|\bfear|\bwrong\b",
    "interests": r"no interests|nothing interests|don't know what i like|do not know what i like",
    "money": r"\bmoney\b|\bsalary\b|\bpay\b",
    "motivation": r"motivat|\bstuck\b",
    "options": r"too many|can't choose|cannot choose",
}
NEXT_QUESTIONS = {
    "major": "Does that part involve working with people, numbers, or ideas?",
    "behind": "If you took their timeline away, what is one thing you would still want this year?",
    "family": "What do you think they are most worried about?",
    "fear": "What is the smallest test you could run on it this month?",
    "interests": "What did you enjoy most about it: learning, making, or helping?",
    "money": "Which field have you wondered about that you could ask someone about?",
    "motivation": "Could you do ten minutes of it tomorrow? When exactly?",
    "options": "Which two make you feel the most excited, not just the most sensible?",
}
ADVICE_MARKERS = {
    "major": "Separate the subject",
    "behind": "Comparison hides",
    "family": "Prepare one calm line",
    "fear": "Test before you commit",
    "interests": "Follow small sparks",
    "money": "Separate must haves",
    "motivation": "Make it tiny",
    "options": "Pick two, not ten",
}
CATEGORY_WORDS = {
    "coding": r"\bcod(e|ing|er)\b|program|software|computer|\btech\b|\bdata\b|cyber|website|\bapps?\b|develop",
    "people": r"\bpeople\b|\bteam\b|teach|\bhelping\b|talking|friends|community",
    "numbers": r"\bmath\b|numbers|statistic|finance|account|spreadsheet|economics",
    "creative": r"writing|design|\bart\b|music|creative|drawing|video|photo",
    "hands on": r"outside|outdoor|hands|cooking|\bfix|sports?\b|gym|basketball",
}
CATEGORY_REPLY = {
    "coding": "Coding is a real skill, and it is great that you enjoy it. ",
    "people": "Liking people is a real strength that shows up in a lot of work. ",
    "numbers": "Being comfortable with numbers is useful almost everywhere. ",
    "creative": "Creative work is a real strength, and it travels well. ",
    "hands on": "Liking hands on, active work tells us something real. ",
}
CATEGORY_QUESTIONS = {
    "coding": "Do you enjoy building something new from scratch, or the puzzle of figuring out why something is broken?",
    "people": "Do you like helping one person at a time, or organizing and leading a group?",
    "numbers": "Do you like finding the pattern in the numbers, or using them to decide what to do next?",
    "creative": "Do you like making something from nothing, or improving something that already exists?",
    "hands on": "Do you like being outdoors and moving around, or making something with your hands?",
}
PICK_QUESTION = "Which one feels the most doable this week?"
SUGGESTIONS = {
    "coding": [
        "Build something tiny in ten minutes, like a to do list or a quiz.",
        "Fix one small bug or improve one small thing in a project you already made.",
        "Find one person who works as a developer and read how they got started.",
    ],
    "people": [
        "Ask one friend what they are working toward and listen for ten minutes.",
        "Offer to help someone with something small this week.",
        "Ask someone who works with people what a normal day looks like.",
    ],
    "numbers": [
        "Pick something you track, like spending or sleep, and find one pattern in it.",
        "Look up one job that uses numbers and read what the day to day looks like.",
        "Explain one number from your own life to a friend.",
    ],
    "creative": [
        "Make one small thing for ten minutes, with no goal other than to enjoy it.",
        "Improve one thing you already made, even a little.",
        "Find one person who does creative work and see how they started.",
    ],
    "hands on": [
        "Spend one hour on something active or hands on that you have been curious about.",
        "Ask someone who works that way what the job is really like.",
        "Write down which part of that kind of day gives you energy.",
    ],
    None: [
        "Spend ten minutes on something you enjoyed this week.",
        "Ask one person what they do for work and what a normal day looks like.",
        "Write down three things you enjoyed today, even small ones.",
    ],
}
MAJOR_QUESTION = "Which of those jobs sounds the most interesting to you, and why?"
LIKES_TOPICS = (None, "major", "interests")
DEFAULT_REFLECTION = {
    "major": "Thank you for telling me that.",
    "interests": "Thank you for telling me that.",
    "behind": "It makes sense to notice that. You only see the end result of their story, not the small steps behind it.",
    "family": "That sounds like a lot to carry, and it is okay to feel that way.",
    "fear": "That is a real worry, and a lot of people feel it.",
    "money": "That is a fair thing to think about, and you are allowed to care about it.",
    "motivation": "Thanks for being honest about that. It happens to almost everyone.",
    "options": "Having a lot of options can feel heavy even though it is a good problem to have.",
}
REFLECTIONS = {
    "behind": [
        (
            r"business|company|startup|own boss|entrepreneur",
            "Wanting your own business is a real goal, and it clearly matters to you. People who run businesses usually started with something small that you cannot see from the outside.",
        ),
        (
            r"job|internship|career|money|rich",
            "Wanting a clear path and a good job makes sense. A lot of people who look settled are still figuring it out.",
        ),
    ],
    "family": [
        (
            r"doctor|lawyer|engineer|safe|stable",
            "It sounds like they want you to be safe and stable, which is usually care showing up as pressure.",
        ),
    ],
    "fear": [
        (
            r"career|major|job",
            "Worrying about picking the wrong career means you are taking it seriously. Almost no choice is permanent.",
        ),
    ],
}
CLOSING_TOWARD = (
    "What is one small thing you could do this week toward that, even for ten minutes?"
)
SKILLS_QUESTION = "Which of those skills do you already have, and which would you like to learn first?"
GOAL_QUESTION = "What do you most hope to get out of these"
BOOKED = (
    r"\b(booked|signed up|sign up|joined|registered|enrolled|reserved|made a booking)\b"
)
SESSION_ID = r"\bs\d{3}\b"
MAJOR_STATEMENT = (
    r"major(ing)? (is|in)\b|my major:|majoring in|\bi study\b|studying|"
    r"degree (is|in)\b|\bi'm an? .{0,30}major\b|\bi am an? .{0,30}major\b"
)
EASIER_QUESTION = (
    "Let's make it smaller. What is one thing you did this week that you did not dread?"
)
CLOSING_QUESTION = "That is a useful clue about what you like. What is one small thing you could do this week to try it, even for ten minutes?"
STAGES = ["exploring", "narrowing", "planning", "launching"]


class KeywordModel:
    """Makes decisions from simple keyword checks. Needs no AI service."""

    def decide(self, instructions, history, tools):
        """Pick a reply or a tool request based on the newest entry in history."""
        newest = history[-1]
        if newest["role"] == "tool":
            # A tool has already run, so show its result to the client.
            return {"text": newest["content"]}
        lowered = newest["content"].lower().replace("\u2019", "'")
        polite = self.polite_reply(lowered)
        if polite:
            return {"text": polite}
        if not self.has_own_request(lowered):
            answered = self.follow_up_answer(history, lowered)
            if answered:
                return {"text": answered}
        if "aunt" in lowered or "my plans" in lowered:
            return {"tool": "get_family_line", "arguments": {}}
        intent = self.find_intent(lowered)
        if intent is None and re.search(r"\bb\d{3}\b", lowered):
            intent = self.earlier_intent(history) or "reschedule"
        if intent == "report":
            return self.report(history)
        if intent == "weekly":
            return self.weekly(history)
        if intent == "reschedule":
            return self.reschedule(history)
        if "request" in lowered:
            number = "".join(re.findall(r"\d+", lowered)[:1])
            return {"tool": "check_request", "arguments": {"number": number}}
        if re.search(BOOKED, lowered) and not re.search(r"\bb\d{3}\b", lowered):
            return self.booked(history, lowered)
        if re.search(SESSION_ID, lowered) and not re.search(r"\bb\d{3}\b", lowered):
            session_id = re.search(SESSION_ID, lowered).group()
            return {"tool": "get_session_plan", "arguments": {"session_id": session_id}}
        if re.search(MAJOR_STATEMENT, lowered):
            return {"tool": "get_major_info", "arguments": {"major": lowered}}
        if "session" in lowered or "meet" in lowered:
            for name in PROGRAMS:
                if re.search(rf"\b{name}\b", lowered):
                    arguments = {"program_id": name}
                    return {"tool": "look_up_sessions", "arguments": arguments}
        if "exercise" in lowered or "try" in lowered:
            arguments = {"stage": self.find_stage(lowered)}
            return {"tool": "get_exercise", "arguments": arguments}
        if "offer" in lowered or "program" in lowered:
            arguments = {"stage": self.find_stage(lowered)}
            return {"tool": "look_up_program", "arguments": arguments}
        topic = self.find_topic(lowered)
        if topic:
            return {"tool": "get_advice", "arguments": {"topic": topic}}
        if "advice" in lowered or "tips" in lowered:
            return {
                "text": "I can share tips on: " + ", ".join(TOPIC_WORDS) + ". "
                "Which one is closest to what you are feeling?"
            }
        if re.match(r"(hello|hi|hey)\b", lowered):
            return {"text": "Hello! How can I help you today?"}
        return {
            "text": "I'm not sure I followed that. You can tell me what is on your "
            "mind, like your major, your family, or feeling behind, or ask about "
            "programs, sessions, or something to try this week."
        }

    def find_stage(self, text):
        """Return the stage named in the text, or Exploring."""
        for stage in STAGES:
            if stage in text:
                return stage.title()
        if "major" in text:
            return "Narrowing"
        return "Exploring"

    def reschedule(self, history):
        """File a reschedule if the client typed both IDs. Otherwise ask for one."""
        said = " ".join(m["content"] for m in history if m["role"] == "user").lower()
        bookings = re.findall(r"\bb\d{3}\b", said)
        sessions = re.findall(r"\bs\d{3}\b", said)
        if not bookings:
            return {"text": "Which booking should I move? Booking IDs look like B101."}
        if not sessions:
            return {
                "text": "Which session should it move to? Session IDs look like S201."
            }
        arguments = {
            "booking_id": bookings[-1].upper(),
            "new_session_id": sessions[-1].upper(),
        }
        return {"tool": "request_reschedule", "arguments": arguments}

    def find_intent(self, text):
        """Return report, weekly, or reschedule if the text asks for one, else None."""
        text = text.replace("\u2019", "'")
        if re.search(r"\bhelped\b|did not help|didn't help|did nothing", text):
            return "report"
        if "this week" in text or "one thing" in text:
            return "weekly"
        if re.search(r"\b(move|reschedule)\b", text):
            return "reschedule"
        return None

    def earlier_intent(self, history):
        """Return the intent of the client's most recent earlier message, if any."""
        for entry in reversed(history[:-1]):
            if entry["role"] == "user":
                intent = self.find_intent(entry["content"].lower())
                if intent:
                    return intent
        return None

    def find_booking(self, history):
        """Return the newest booking ID the client typed, or None."""
        said = " ".join(m["content"] for m in history if m["role"] == "user").lower()
        found = re.findall(r"\bb\d{3}\b", said)
        if not found:
            return None
        return found[-1].upper()

    def booked(self, history, lowered):
        """The client says they booked: send the plan for their session, or ask which."""
        said = " ".join(m["content"] for m in history if m["role"] == "user").lower()
        sessions = re.findall(SESSION_ID, lowered) or re.findall(SESSION_ID, said)
        if sessions:
            return {
                "tool": "get_session_plan",
                "arguments": {"session_id": sessions[-1]},
            }
        for name in PROGRAMS:
            if re.search(rf"\b{name}\b", lowered):
                return {"tool": "get_session_plan", "arguments": {"session_id": name}}
        return {
            "text": "That is great! Which session did you pick? You can find the "
            "IDs on the Sessions tab, like S201."
        }

    def weekly(self, history):
        """Ask for the booking ID, or ask the tool for this week's exercise."""
        booking = self.find_booking(history)
        if booking is None:
            said = " ".join(m["content"] for m in history if m["role"] == "user")
            sessions = re.findall(SESSION_ID, said.lower())
            if sessions:
                # The client already chose a session, so use its stage
                arguments = {"stage": sessions[-1].upper()}
                return {"tool": "get_exercise", "arguments": arguments}
            # No ID yet, so pick a stage from what the client has said. Never ask again.
            arguments = {"stage": self.find_stage(said.lower())}
            return {"tool": "get_exercise", "arguments": arguments}
        return {"tool": "get_weekly_try", "arguments": {"booking_id": booking}}

    def report(self, history):
        """Ask for the booking ID, or send a check in about the weekly try."""
        booking = self.find_booking(history)
        if booking is None:
            return {"text": "What is your booking ID? Booking IDs look like B101."}
        said = history[-1]["content"].lower().replace("\u2019", "'")
        result = "helped"
        if re.search(r"did not help|didn't help|did nothing", said):
            result = "did not help"
        arguments = {"booking_id": booking, "result": result}
        return {"tool": "report_try", "arguments": arguments}

    def find_topic(self, text):
        """Return the advice topic the text is about, or None."""
        text = text.replace("\u2019", "'")
        for topic, pattern in TOPIC_WORDS.items():
            if re.search(pattern, text):
                return topic
        return None

    def polite_reply(self, text):
        """Answer thanks, okay, and goodbye. Return None if the text is something else."""
        words = re.findall(r"[a-z']+", text)
        if not words or len(words) > 6:
            return None
        said = " ".join(words)
        if re.match(
            r"(ok|okay|k|thanks?|thank you|thx|ty|got it|cool|great|nice|awesome|perfect|sounds good|makes sense|love that|that helps|helpful)\b",
            said,
        ):
            return (
                "You're welcome! Take your time with it. Whenever you want to keep "
                "going, tell me what is on your mind, or say 'try one thing this week'."
            )
        if re.match(r"(bye|goodbye|see you|talk later|gtg)\b", said):
            return (
                "Take care! Come back any time, even if all you have is a small update."
            )
        return None

    def has_own_request(self, text):
        """Return True if the text clearly asks for a tool, not an answer to a question."""
        if self.find_intent(text):
            return True
        if re.search(SESSION_ID, text) or re.search(MAJOR_STATEMENT, text):
            return True
        if re.search(BOOKED, text):
            return True
        return bool(
            re.search(
                r"\bsessions?\b|\brequest\b|\boffers?\b|\bprograms? (do|are|is)\b", text
            )
        )

    def current_topic(self, history):
        """Return the advice topic of the newest advice the bot gave, or None."""
        for entry in reversed(history):
            if entry["role"] != "assistant" and entry["role"] != "tool":
                continue
            for topic, marker in ADVICE_MARKERS.items():
                if marker in entry["content"]:
                    return topic
        return None

    def find_category(self, text):
        """Return what the client says they like, if it is one we know, else None."""
        for category, pattern in CATEGORY_WORDS.items():
            if re.search(pattern, text):
                return category
        return None

    def follow_up_answer(self, history, lowered):
        """Reply to an answer to our last question and ask the next one, or return None."""
        if len(history) < 2 or history[-2]["role"] != "assistant":
            return None
        previous = history[-2]["content"]
        topic = self.current_topic(history[:-1])
        new_topic = self.find_topic(lowered)
        if new_topic and topic and new_topic != topic:
            # The client moved on to a different worry, so answer that one
            return None
        not_sure = re.search(
            r"\bidk\b|not sure|don't know|do not know|no idea|nothing", lowered
        )
        if "Question for you:" in previous:
            if not_sure:
                return "That is completely okay.\n\n" + EASIER_QUESTION
            if MAJOR_QUESTION in previous:
                return (
                    "Good pick. A quick way to learn more is to find three job postings "
                    "with that title and write down the skills that show up again and again."
                    "\n\n" + SKILLS_QUESTION
                )
            if GOAL_QUESTION in previous:
                return (
                    "That is a clear goal. Keep it where you can see it, and check it "
                    "again at the end of each week.\n\nWhich week do you think will be "
                    "the hardest for you?"
                )
            if topic in LIKES_TOPICS:
                # Only these topics ask what the client likes, so only they sort it
                category = self.find_category(lowered)
                if category:
                    return (
                        CATEGORY_REPLY[category].strip()
                        + "\n\n"
                        + CATEGORY_QUESTIONS[category]
                    )
            if topic:
                return self.reflect(topic, lowered) + "\n\n" + NEXT_QUESTIONS[topic]
            return None
        asked = list(CATEGORY_QUESTIONS.values()) + list(NEXT_QUESTIONS.values())
        asked.append(EASIER_QUESTION)
        if previous.endswith(SKILLS_QUESTION):
            if not_sure:
                return (
                    "That is okay. Most people are unsure at first.\n\n"
                    + CLOSING_TOWARD
                )
            return "Good, that gives you a place to start.\n\n" + CLOSING_TOWARD
        if previous.endswith("the hardest for you?"):
            return (
                "That is useful to know. Plan one small thing to make that week "
                "easier, like asking a friend to check in with you.\n\n"
                "Do you want one small thing to try before it starts? Say 'try one "
                "thing this week' and I will give you one."
            )
        if any(previous.endswith(question) for question in asked):
            if topic not in LIKES_TOPICS:
                if not_sure:
                    return "That is okay too.\n\n" + CLOSING_TOWARD
                return "Thank you, that helps me understand.\n\n" + CLOSING_TOWARD
            if not_sure:
                return (
                    "That is okay too. Even noticing that you are unsure is a start.\n\n"
                    + CLOSING_QUESTION
                )
            if re.search(r"scratch|build|new|creat|make|making|from nothing", lowered):
                return "You like making new things.\n\n" + CLOSING_QUESTION
            if re.search(r"fix|debug|broken|puzzle|figur|solv|improv|pattern", lowered):
                return "You like solving problems.\n\n" + CLOSING_QUESTION
            return "Good to know.\n\n" + CLOSING_QUESTION
        if previous.endswith((CLOSING_QUESTION, CLOSING_TOWARD)) and not_sure:
            return self.suggest_three(history)
        if previous.endswith((CLOSING_QUESTION, CLOSING_TOWARD, PICK_QUESTION)):
            return (
                "Good. Write that down and put a time next to it. When you have "
                "tried it, come back and tell me how it went. If you want a ready "
                "made idea too, say 'try one thing this week'."
            )
        return None

    def reflect(self, topic, text):
        """Say back what the client told us, in a way that fits the topic."""
        for pattern, reply in REFLECTIONS.get(topic, []):
            if re.search(pattern, text):
                return reply
        return DEFAULT_REFLECTION[topic]

    def suggest_three(self, history):
        """Offer three small things to try, matched to what the client said they like."""
        said = " ".join(m["content"] for m in history if m["role"] == "user").lower()
        ideas = SUGGESTIONS[self.find_category(said)]
        numbered = "\n\n".join(f"{n}. {idea}" for n, idea in enumerate(ideas, 1))
        return (
            "That is okay, here are three small ideas.\n\n"
            + numbered
            + "\n\n"
            + PICK_QUESTION
        )
