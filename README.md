# Weather Chatbot

Ask questions in the terminal about the data saved by the Weather Tracker.
Uses Ollama for the LLM.

## Setup
1. Run the Weather Tracker first, and keep its folder next to this one.
2. Install:

       python -m venv .venv
       source .venv/bin/activate     # Windows: .venv\Scripts\activate
       pip install -r requirements.txt

3. Copy `.env.example` to `.env` and paste your key from
   <https://ollama.com/settings/keys> after `OLLAMA_API_KEY=`.
   `.env` is ignored by Git.
4. Run `python chatbot.py`

## Use

    You: Which city had the most rain?
    You: And how warm was it there?
    You: /advice New York
    You: quit

## Cost
Ollama Cloud bills per token. The printed cost is an estimate from the prices in
`.env`; update them if you change model. It ignores cached-input discounts, and
failed requests that returned no token count are not included.
The whole weather data and chat history are sent with every question, so the
input tokens grow as you chat.

## Run locally for free (no key)
Install Ollama, run `ollama pull gpt-oss:20b` (needs about 16 GB of memory), and set
`OLLAMA_HOST=http://localhost:11434` in `.env`. Cost then shows $0.

## Files
`chatbot.py` chat loop and history, `llm.py` streaming and tokens, `advice.py`
Pydantic check, `weather.py` data loading, `decorators.py` from the Weather Tracker.

`git log --oneline` shows each step.
