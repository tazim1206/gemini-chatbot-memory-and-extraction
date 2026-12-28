import os
import dotenv
from google import genai
from google.genai import types
import json

dotenv.load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

SYSTEM = """You are a friendly assistant for students in Bangladesh.
Reply in only English language.
Keep answers short: 2 to 4 sentences, unless the user asks for more.
Never treat your own earlier guess as confirmed. Only the user's own words count."""

problems = {
    "AuthenticationError": "API key is not set or might there is a fault in API",
    "NotFoundError": "There is a problem in your model",
    "APIConnectionError": "Your connection is weak",
    "KeyboardInterrupt": "Programme is stopped because of your fuckin typing"
}
default_msg = "something went wrong"

history = []
client = genai.Client(http_options=types.HttpOptions(timeout=50_000))

def extract_user_data(text):

    interaction = client.interactions.create(
        model = "gemini-3.5-flash-lite",

        system_instruction="Extract only names, numbers, and facts that are written word-for-word in the user's text. A hint, a description, or a location is NOT a name. Never use your own knowledge to fill a field. If the exact value is not written, return null.",

        input = text,
        response_format = {
            "type": "text",
            "mime_type": "application/json",
            "schema": {
                "type": "object",
                "properties": {
                    "name": {"type": ["string", "null"]},
                    "age": {"type": ["integer", "null"]},
                    "institution": {"type": ["string", "null"]},
                    "job": {"type": ["string", "null"]},
                    "hobbies": {"type": ["string", "null"]},
                },
            },
        },
    )

    data = json.loads(interaction.output_text)
    return data

def user_input_data(history):
    texts = []
    for items in history:
        if items.get("type") == "user_input":
            texts.append(items["content"][0]["text"])
    return "\n".join(texts)

user_name = input("username: ").lower().strip()
filename = f"{user_name}.json"

while True:
    user = input("You: ").strip()
    if user.lower() == "exit":
        break
    if not user:
        continue
    if user == "/show":
        print(user_input_data(history))
        continue
    if user == "/save":
        text = user_input_data(history)
        if not text:
            print("empty")
            continue
        try:
            data = extract_user_data(text)
        except Exception as e:
            print(problems.get(type(e).__name__, default_msg))
            continue

        try:
            with open(filename, encoding="utf-8") as f:
                new = json.load(f)
        except FileNotFoundError:
            new = {}

        clean_file = {}
        for key, value in data.items():
            if value is not None:
                clean_file[key] = value

        new.update(clean_file)

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(new, f, ensure_ascii=False, indent=2)

        print("saved")
        continue

    history.append({
        "type": "user_input",
        "content": [{"type": "text", "text": user}]
    })

    try:
        interaction = client.interactions.create(
            model = "gemini-3.5-flash-lite",
            system_instruction=SYSTEM,
            input = history,
            stream = True,
            store = False
        )

        token = None

        full_output = ""
        print("Bot: ", end="")
        for event in interaction:
            if event.event_type == "step.delta":
                if event.delta.type == "text":
                    print(event.delta.text, end="", flush=True)
                    full_output += event.delta.text

            elif event.event_type == "interaction.completed":
                token = event.interaction.usage

        print()

        if token:
            print(
                f"input tokens: {token.total_input_tokens}",
                f"output tokens: {token.total_output_tokens}",
                f"total tokens: {token.total_tokens}"
            )

    except Exception as e:
        history.pop()
        name = type(e).__name__
        print(problems.get(name, default_msg))
        continue


    history.append({
        "type": "model_output",
        "content": [{"type": "text", "text": full_output}]
    })


        

