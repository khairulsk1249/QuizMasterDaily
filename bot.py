import json
import os
from datetime import datetime, timezone
from pathlib import Path

import requests

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHANNEL = os.environ.get("TELEGRAM_CHANNEL", "@QuizMasterDaily")
BANK_FILE = Path("questions.json")
HISTORY_FILE = Path("quiz_history.json")
CHANNEL_PUBLIC_NAME = CHANNEL.lstrip("@")
API_BASE = f"https://api.telegram.org/bot{BOT_TOKEN}"


def telegram(method, payload):
    response = requests.post(f"{API_BASE}/{method}", json=payload, timeout=30)
    response.raise_for_status()
    data = response.json()
    if not data.get("ok"):
        raise RuntimeError(f"Telegram {method} failed: {data.get('description')}")
    return data["result"]


def load_questions():
    with BANK_FILE.open("r", encoding="utf-8") as file:
        questions = json.load(file)

    if len(questions) < 500:
        raise ValueError(f"Question bank needs 500 questions. Found {len(questions)}.")

    for index, question in enumerate(questions):
        required = ("category", "question", "options", "answer", "explanation")
        if not all(key in question for key in required):
            raise ValueError(f"Invalid question at index {index}")
        if not isinstance(question["options"], list) or len(question["options"]) != 4:
            raise ValueError(f"Question {index} needs exactly 4 options")
        if not isinstance(question["answer"], int) or not 0 <= question["answer"] < 4:
            raise ValueError(f"Invalid answer at index {index}")
        if not all(isinstance(option, str) and option.strip() for option in question["options"]):
            raise ValueError(f"Question {index} has an empty or invalid option")

    return questions


def load_history():
    if not HISTORY_FILE.exists():
        return []
    with HISTORY_FILE.open("r", encoding="utf-8") as file:
        history = json.load(file)
    if not isinstance(history, list):
        raise ValueError("quiz_history.json must contain a JSON list")
    return history


def next_question_index(history, question_count):
    """Continue from the last recorded index; migrate older history safely."""
    if not history:
        return 0
    last_index = history[-1].get("question_index")
    if isinstance(last_index, int) and last_index >= 0:
        return (last_index + 1) % question_count
    return len(history) % question_count


def message_url(message_id):
    return f"https://t.me/{CHANNEL_PUBLIC_NAME}/{message_id}"


def make_keyboard(previous_id=None, next_id=None):
    buttons = []
    if previous_id:
        buttons.append({"text": "⬅️ Previous Quiz", "url": message_url(previous_id)})
    if next_id:
        buttons.append({"text": "Next Quiz ➡️", "url": message_url(next_id)})
    if not buttons:
        return None
    return {"inline_keyboard": [buttons]}



def update_message_navigation(message_id, previous_id=None, next_id=None):
    keyboard = make_keyboard(
        previous_id=previous_id,
        next_id=next_id
    )

    try:
        telegram(
            "editMessageReplyMarkup",
            {
                "chat_id": CHANNEL,
                "message_id": message_id,
                "reply_markup": keyboard or {"inline_keyboard": []},
            },
        )
    except requests.exceptions.HTTPError as exc:
        try:
            details = exc.response.json().get(
                "description", exc.response.text
            )
        except Exception:
            details = str(exc)

        print(
            f"WARNING: Could not update navigation "
            f"for message {message_id}: {details}"
        )



def publish_quiz():
    questions = load_questions()
    history = load_history()

    question_index = next_question_index(history, len(questions))
    quiz = questions[question_index]
    quiz_number = len(history) + 1
    previous_id = history[-1]["message_id"] if history else None

    payload = {
        "chat_id": CHANNEL,
        "question": (
            f"🧠 QUIZMASTERDAILY\n"
            f"📚 Quiz #{quiz_number} · {quiz['category']}\n\n"
            f"{quiz['question']}"
        ),
        "options": quiz["options"],
        "type": "quiz",
        "correct_option_id": quiz["answer"],
        "explanation": quiz["explanation"],
        "is_anonymous": True,
    }

    previous_keyboard = make_keyboard(previous_id=previous_id)
    if previous_keyboard:
        payload["reply_markup"] = previous_keyboard

    result = telegram("sendPoll", payload)
    message_id = result["message_id"]

    # Add a Next Quiz link to the previous poll after the new poll is posted.
    if history:
        previous_entry = history[-1]
        update_message_navigation(
            previous_entry["message_id"],
            previous_id=previous_entry.get("previous_message_id"),
            next_id=message_id,
        )

    history.append(
        {
            "quiz_number": quiz_number,
            "message_id": message_id,
            "previous_message_id": previous_id,
            "question_index": question_index,
            "published_at": datetime.now(timezone.utc).isoformat(),
            "category": quiz["category"],
        }
    )

    with HISTORY_FILE.open("w", encoding="utf-8") as file:
        json.dump(history, file, ensure_ascii=False, indent=2)
        file.write("\n")

    print(f"Quiz #{quiz_number} published successfully.")
    print("Question index:", question_index)
    print("Category:", quiz["category"])
    print("Message ID:", message_id)
    print("Saved quiz history:", HISTORY_FILE)


if __name__ == "__main__":
    publish_quiz()
