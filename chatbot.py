import os

import httpx
from dotenv import load_dotenv
from ollama import ResponseError
from pydantic import ValidationError

from advice import advice_prompt, get_advice
from llm import LLM, TransientError
from weather import build_context, load_weather


def main():
    load_dotenv()
    cities = load_weather(os.getenv("WEATHER_DATA_DIR", "../weather-tracker/output/data"))
    llm = LLM()
    history = [{"role": "system", "content":
                               "You are a helpful weather assistant. Always answer the user's exact question. "
                "For the current date or time, call get_current_datetime and reply with its result. "
                "For weather questions, use the saved past data below and do not call tools.\n"
                + build_context(cities)}]
    total_cost = 0.0
    print(f"Weather chatbot ({llm.model}). Ask a question, /advice <city>, or 'quit'.")

    while True:
        try:
            question = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if question.lower() in ("quit", "exit"):
            break
        if not question:
            continue

        city = None
        if question.split()[0] == "/advice":
            wanted = question[len("/advice"):].strip().lower()
            city = next((c for c in cities if c.lower() == wanted), None)
            if not city:
                print(f"Usage: /advice <city>. Cities: {', '.join(cities)}")
                continue
        elif question.startswith("/"):
            print("Unknown command. Try /advice <city>.")
            continue

        usage = {"input": 0, "output": 0}
        message = {"role": "user", "content": advice_prompt(city) if city else question}
        try:
            if city:
                advice = get_advice(llm, history + [message], usage)
                advice.city = city
                answer = advice.model_dump_json(indent=2)
                print(answer)
            else:
                print("Bot: ", end="", flush=True)
                answer = llm.chat(history + [message], usage, show=True)
            # Only successful turns go into memory.
            history += [message, {"role": "assistant", "content": answer}]
        except ValidationError:
            print("\nThe model did not return valid advice after 3 tries.")
        except (TransientError, ResponseError, httpx.TransportError, ConnectionError) as error:
            print(f"\nAPI error: {error}")

        cost = llm.cost(usage)
        total_cost += cost
        print(f"[tokens: {usage['input']} in, {usage['output']} out | "
              f"cost: ${cost:.6f} | session: ${total_cost:.6f}]")


if __name__ == "__main__":
    main()
