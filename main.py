import os
import dotenv
from google import genai
from google.genai import types

dotenv.load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
SYSTEM = ""

problems = {
    "AuthenticationError": "API key is not set or might there is a fault in API",
    "NotFoundError": "There is a problem in your model",
    "APIConnectionError": "Your connection is weak",
    "KeyboardInterrupt": "Programme is stopped because of your fuckin typing"
}
default_msg = "something went wrong"

history = []
client = genai.Client(http_options=types.HttpOptions(timeout=50_000))

while True:
    user = input("You: ").strip()
    if user.lower() == "exit":
        break
    if not user:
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
                f"input token: ",token.total_input_tokens,
                f"output token: ",token.total_output_tokens,
                f"total tokens: ",token.total_tokens
            )

    except Exception as e:
        history.pop()
        name = type(e).__name__
        print(problems.get(name, default_msg))


    history.append({
        "type": "model_output",
        "content": [{"type": "text", "text": full_output}]
    })


        

