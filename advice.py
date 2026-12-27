import json

from pydantic import BaseModel, StrictBool, ValidationError

from decorators import retry


class Advice(BaseModel):
    city: str
    summary: str
    carry_umbrella: StrictBool


@retry(times=3, delay=1, exceptions=(ValidationError,))
def get_advice(llm, messages, usage):
    """Ask for JSON and validate it. Cloud models don't enforce schemas, so we check."""
    schema = Advice.model_json_schema()
    text = llm.chat(messages, usage, schema=None if llm.is_cloud else schema)
    # Ignore code fences or extra words around the JSON object.
    text = text[text.find("{"):text.rfind("}") + 1]
    return Advice.model_validate_json(text)


def advice_prompt(city):
    return (f"Give umbrella advice for {city}, based only on the recent data (it is not a forecast; "
            f"say so in the summary). Reply with only a JSON object matching this schema: "
            f"{json.dumps(Advice.model_json_schema())}")
