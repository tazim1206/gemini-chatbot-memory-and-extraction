# Gemini Chatbot with Memory and Data Extraction
 
A command-line chatbot built with Python and the Gemini Interactions API. It streams replies, remembers the conversation, tracks token usage, and saves facts about each user into a JSON file.
 
## Features
 
- **Streaming replies**: text appears piece by piece as the model writes it
- **Conversation memory**: chat history is kept in the program (stateless mode, `store=False`) and sent with every request
- **System instruction**: sent with every request to keep the bot's role and rules
- **Token tracking**: input, output, and total tokens are printed after each reply
- **Error handling**: wrong API key, wrong model name, and connection problems show a short message instead of crashing
- **Structured output**: `/save` extracts the user's name, age, institution, job, and hobbies as JSON
- **No guessing**: extraction keeps only facts the user actually wrote; anything else is saved as `null`
- **Per-user data**: each username gets its own JSON file
 
## Setup
 
1. Clone the repo and create a virtual environment:
 
```
python -m venv .venv
.venv\Scripts\activate
```
 
2. Install the dependencies:
 
```
pip install -r requirements.txt
```
 
3. Create a `.env` file (see `.env.example`) and add your Gemini API key:
 
```
GEMINI_API_KEY=your_key_here
```
 
4. Run:
 
```
python stateless.py
```
 
## Usage
 
Enter a username when asked, then chat.
 
| Command | What it does |
|---|---|
| `/show` | Prints everything you have said so far |
| `/save` | Extracts facts from your messages and saves them to your JSON file |
| `exit` | Quits the program |
 
Example:
 
```
username: rahim
You: my name is rahim and I am 20
Bot: Nice to meet you, Rahim! ...
You: /save
saved {'name': 'rahim', 'age': 20}
```
 
## Files
 
| File | Purpose |
|---|---|
| `main.py` | The chatbot |
| `requirements.txt` | Python dependencies |
| `.env.example` | Template for your API key file |
| `user_<username>.json` | Saved facts for each user (created automatically, not committed) |
 
## Limitations
 
- Usernames are not logins. Anyone who types a username can read and update that user's file.
- JSON files are fine for learning and small tests. A real product with many users needs a database.
- The model can still guess or make mistakes. The extraction step is checked by instructions, not by a guarantee, so review saved data before relying on it.
- Personal data is stored in plain text. Get permission before storing other people's information.
 
## What I learned
 
- Models do not remember anything by themselves. The program has to resend the history each time.
- Input tokens grow with every turn because the whole history is sent again.
- A model can sound confident while guessing. Verify its output with code instead of trusting it.