from groq import AsyncGroq
from pydantic import BaseModel
from tenacity import retry, stop_after_attempt, wait_exponential
from config import GROQ_API_KEY, PRIMARY_MODEL, FALLBACK_MODEL


async def _call_model(model: str, prompt: str, schema: type[BaseModel]):
    # The app calls asyncio.run() for every request, and a client cannot be reused across
    # event loops, so each call opens its own.
    async with AsyncGroq(api_key=GROQ_API_KEY) as client:
        response = await client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": schema.__name__,
                    "strict": True,
                    "schema": schema.model_json_schema(),
                },
            },
        )
    return schema.model_validate_json(response.choices[0].message.content)


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=5), reraise=True)
async def call_llm(prompt: str, schema: type[BaseModel]):
    """Return the model's reply as a validated instance of schema."""
    try:
        return await _call_model(PRIMARY_MODEL, prompt, schema)
    except Exception:
        return await _call_model(FALLBACK_MODEL, prompt, schema)
