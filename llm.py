from openai import AsyncOpenAI
from config import settings

default_headers = {
    "X-OpenRouter-Title": settings.openrouter_app_title,
}
if settings.openrouter_http_referer:
    default_headers["HTTP-Referer"] = settings.openrouter_http_referer

client = AsyncOpenAI(
    api_key=settings.openrouter_api_key,
    base_url=settings.openrouter_base_url,
    default_headers=default_headers,
)


async def ask_llm(messages: list[dict[str, str]]) -> str:
    response = await client.chat.completions.create(
        model=settings.openrouter_model,
        messages=messages,
        temperature=0.7,
    )

    content = response.choices[0].message.content
    return (content or "").strip()