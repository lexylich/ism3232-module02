# main.py
# Author: Lexy Lichtenstein

from agent import SupportChatbot
from database import (
    approve_request,
    create_tables,
    query_all,
    reject_request,
    waiting_requests,
)
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import StudioTools

create_tables(DB_FILE)
tools = StudioTools(DB_FILE)
bot = SupportChatbot("Sunny", INSTRUCTIONS, tools, OllamaModel(MODEL_NAME))

print("Type a message, or type quit to stop.")
user_message = input("You: ")
while user_message != "quit":
    print(f"{bot.name}: {bot.respond(user_message)}")
    user_message = input("You: ")

print(f"Messages in this conversation: {len(bot.history)}")

print("Staff review")
for request in waiting_requests(DB_FILE):
    number = request["number"]
    print(f"Request {number}: {request['booking_id']} to {request['new_value']}")
    answer = input("Approve? yes or no: ")
    if answer == "yes":
        approve_request(DB_FILE, number)
        print("Approved.")
    elif answer == "no":
        reject_request(DB_FILE, number)
        print("Rejected.")
    else:
        print("Left waiting.")

for booking in query_all(DB_FILE, "SELECT * FROM bookings ORDER BY booking_id"):
    print(booking["booking_id"], booking["session_id"])
