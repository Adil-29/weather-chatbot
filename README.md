# Weather Chatbot

A terminal chatbot that answers questions about the data saved by my
Weather Tracker project. It uses Ollama with the `llama3.2` model.

## Setup
1. Run the Weather Tracker first to create the JSON files.
2. Install Ollama from https://ollama.com/download, then run:

       ollama pull llama3.2

3. Create the Python environment:

       conda create -n weatherbot python=3.12 -y
       conda activate weatherbot
       pip install -r requirements.txt

4. Copy `.env.example` to `.env` and set:

       OLLAMA_HOST=http://localhost:11434
       OLLAMA_MODEL=llama3.2
       WEATHER_DATA_DIR=C:/path/to/weather-tracker/output/data

## Run

    python chatbot.py

## Example questions

    Which city had the most rain?
    /advice London
    quit

## Features
- Remembers chat history
- Streams the answer as it is generated
- `/advice <city>` returns JSON checked with Pydantic
- Shows tokens used and cost ($0 for a local model)
- Retries temporary API errors

## Using Ollama Cloud instead
Set `OLLAMA_HOST=https://ollama.com`, choose a cloud model, and add
`OLLAMA_API_KEY` and token prices to `.env`. This needs usage credits.
Never commit `.env`.

## Limitations
Answers use past weather, not forecasts, and a small model can make mistakes.S