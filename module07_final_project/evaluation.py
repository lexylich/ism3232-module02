# evaluation.py
# Author: Lexy Lichtenstein
# Run with: python evaluation.py   (needs Ollama running)
# Do not import this file from a test. It talks to the real model.

from agent import SupportChatbot
from cases import CASES, passed
from database import reset_database, waiting_requests
from ollama_model import OllamaModel
from settings import INSTRUCTIONS, MODEL_NAME
from tools import StudioTools

RUNS = 3
EVAL_DB = "evaluation.db"


def model_answers(model):
    """Return True if the model replies at all."""
    history = [{"role": "user", "content": "Hello"}]
    return model.decide("Reply with one word.", history, []) is not None


def run_case(case, model):
    """Run one case once on a fresh database. Return True if it passed."""
    reset_database(EVAL_DB)
    bot = SupportChatbot("Sunny", INSTRUCTIONS, StudioTools(EVAL_DB), model)
    for message in case["messages"]:
        bot.respond(message)
    waiting = len(waiting_requests(EVAL_DB))
    return passed(case, bot.history, waiting)


def main():
    """Run every case RUNS times and print a table of pass counts."""
    model = OllamaModel(MODEL_NAME)
    if not model_answers(model):
        print("The model did not answer. Start Ollama and try again.")
        return
    total = 0
    print(f"{'case':<20}{'expects':<12}pass")
    for case in CASES:
        passes = 0
        for _ in range(RUNS):
            if run_case(case, model):
                passes += 1
        total += passes
        print(f"{case['name']:<20}{case['expect']:<12}{passes} of {RUNS}")
    print(f"{'TOTAL':<32}{total} of {RUNS * len(CASES)}")


main()
