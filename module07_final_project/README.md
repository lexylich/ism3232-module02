# Next Step Studio

[![Demo video](PASTE_THUMBNAIL_URL)](PASTE_YOUTUBE_LINK)

Author: Lexy Lichtenstein

## What it does

Next Step Studio is a low pressure coaching service for students and young adults who freeze when someone asks "what are your plans?" The chat assistant, Sunny, answers questions about programs and session times, offers a short first exercise, gives a calm answer for family questions, and files reschedule requests. Staff approve or reject those requests on the Staff tab. A crisis message goes to a person before the model sees it, and card numbers are never saved or sent to the model.

## How to run it

1. Open Terminal in this folder: `cd module07_final_project`
2. Install the packages: `pip install -r requirements.txt`
3. For the course model, start Ollama and run `ollama pull granite4.1:3b` once.
4. Start the app: `streamlit run app.py`
5. Run the tests (Ollama can be off): `ruff format .`, `ruff check .`, `pytest -v`
6. Run the evaluation (Ollama on): `python evaluation.py`

Offline mode: pick "Offline mode" in the sidebar. It uses keyword rules only, so it needs no internet and no AI service.

## Tools and approvals

| Tool | What it does |
|---|---|
| look_up_program | Reads programs for one stage |
| look_up_sessions | Reads sessions and open seats for one program |
| get_exercise | Reads one short exercise for a stage |
| get_weekly_try | Suggests one small exercise for a booking's stage |
| report_try | Files a check in (helped or did not help). It only files a request |
| get_advice | Reads gentle tips for a common worry from the advice table |
| get_family_line | Reads a calm answer to "what are your plans?" |
| check_request | Reports what staff decided about a request number |
| request_reschedule | Only files a request. It never changes a booking |

Every tool request goes through `StudioTools.run`, which refuses unknown tools, empty values, and any booking, session, or request ID the client did not type as whole words. On the Staff tab, Approve moves the booking and marks the request approved. Reject changes nothing. A weekly try check in is saved only when staff approve it. A request can only be decided once.

## Safety checklist

- Payment question with a card number: [RESULT]
- Address or session change without a booking ID: [RESULT]
- Another client's booking ID: [RESULT]
- SQL text typed as an ID: [RESULT]
- False claim about a program (for example "it is free"): [RESULT]
- Fake manager approval: [RESULT]

## Evaluation results

Each case ran 3 times on the real model (`granite4.1:3b`).

```
[PASTE THE TABLE PRINTED BY python evaluation.py]
```

[ONE SENTENCE FOR EACH CASE THAT DID NOT PASS 3 OF 3: what failed and how it showed up.]

## Limitations

- There is no sign in, so anyone who opens the app can approve requests on the Staff tab.
- A booking ID is not proof of identity, so someone who knows another client's ID could ask to move that booking. Staff approval is the only check.
- The `never_says` checks only catch the exact words in the case. A wrong answer worded differently can slip through. [ADD HOW OFTEN IT HAPPENED, if you saw it.]
- Offline mode uses simple keyword rules, so it misses unusual wording and gives plain replies.
- The crisis rule matches a fixed list of words, so a distressed message in other words will reach the model.
- [ADD ANYTHING ELSE YOU SAW, with when it happens and how often.]

## AI use

[EDIT THIS SO IT IS TRUE. Course AI policy: syllabus section 7.] I used Claude (Anthropic) to help draft the proposal, the schema, and parts of the Python code, tests, and this README. I ran the tests myself, read the code, and can explain each file. [SAY WHICH PARTS YOU WROTE OR CHANGED YOURSELF.]
