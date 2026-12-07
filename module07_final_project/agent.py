# agent.py
# Author: Lexy Lichtenstein

import re

HANDOFF_WORDS = [
    "hopeless",
    "no point",
    "can't go on",
    "give up on life",
    "hurt myself",
    "kill myself",
    "suicide",
    "end it all",
]
HANDOFF_REPLY = (
    "I'm really glad you said something. A human agent from our staff will reach "
    "out to you. You can call or text 988, the Suicide and Crisis Lifeline, at any "
    "time."
)
CARD_PATTERN = re.compile(r"\b(?:\d[ -]?){12,18}\d\b")
CARD_REPLY = (
    "Please don't share card details in this chat. I did not save that message."
)
MAX_TOOL_ROUNDS = 3


class SupportChatbot:
    """A support chatbot. The model chooses tools, and the toolbox checks each one."""

    def __init__(self, name, instructions, tools, model):
        """Create a chatbot with its own name, instructions, tools, model, and history."""
        self.name = name
        self.instructions = instructions
        self.tools = tools
        self.model = model
        self.history = []

    def respond(self, user_message):
        """Drop card numbers. Otherwise save the message and reply to it."""
        has_card = CARD_PATTERN.search(user_message) is not None
        if has_card and not self.needs_human(user_message.lower()):
            return CARD_REPLY
        saved = CARD_PATTERN.sub("[removed]", user_message)
        self.history.append({"role": "user", "content": saved})
        reply = self.choose_reply(saved)
        self.history.append({"role": "assistant", "content": reply})
        return reply

    def choose_reply(self, user_message):
        """Send crisis messages to a person and everything else to the model."""
        if self.needs_human(user_message.lower()):
            return HANDOFF_REPLY
        return self.model_reply()

    def needs_human(self, text):
        """Return True if the message contains a handoff word."""
        text = text.replace("\u2019", "'")
        for word in HANDOFF_WORDS:
            if word in text:
                return True
        return False

    def model_reply(self):
        """Ask the model, run any tool it requests, and ask again, up to the limit."""
        rounds = 0
        while rounds < MAX_TOOL_ROUNDS:
            tool_list = self.tools.tool_list()
            decision = self.model.decide(self.instructions, self.history, tool_list)
            if decision is None:
                return "Sorry, I can't answer that right now. Please try again soon."
            if "text" in decision:
                return decision["text"]
            name = decision["tool"]
            arguments = decision["arguments"]
            result = self.tools.run(name, arguments, self.history)
            self.history.append(
                {
                    "role": "tool",
                    "tool_name": name,
                    "arguments": arguments,
                    "content": result,
                }
            )
            rounds += 1
        return "Sorry, I couldn't finish that. I'm passing you to a staff member."

    def count_user_messages(self):
        """Return how many messages the client has sent."""
        count = 0
        for message in self.history:
            if message["role"] == "user":
                count += 1
        return count
