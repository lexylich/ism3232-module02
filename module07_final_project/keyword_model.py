# keyword_model.py
# Author: Lexy Lichtenstein

import re

PROGRAMS = ["second look", "spark", "focus", "map", "launch"]
STAGES = ["exploring", "narrowing", "planning", "launching"]


class KeywordModel:
    """Makes decisions from simple keyword checks. Needs no AI service."""

    def decide(self, instructions, history, tools):
        """Pick a reply or a tool request based on the newest entry in history."""
        newest = history[-1]
        if newest["role"] == "tool":
            # A tool has already run, so show its result to the client.
            return {"text": newest["content"]}
        lowered = newest["content"].lower()
        if "aunt" in lowered or "my plans" in lowered:
            return {"tool": "get_family_line", "arguments": {}}
        if "request" in lowered:
            number = "".join(re.findall(r"\d+", lowered)[:1])
            return {"tool": "check_request", "arguments": {"number": number}}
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
        if "hello" in lowered:
            return {"text": "Hello! How can I help you today?"}
        return {
            "text": "I'm not sure how to help with that. I can look up programs, "
            "sessions, or a short exercise."
        }

    def find_stage(self, text):
        """Return the stage named in the text, or Exploring."""
        for stage in STAGES:
            if stage in text:
                return stage.title()
        if "major" in text:
            return "Narrowing"
        return "Exploring"
