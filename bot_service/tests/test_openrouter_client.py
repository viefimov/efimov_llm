import pytest
import respx
from httpx import Response

from app.services.openrouter_client import call_openrouter


@pytest.mark.asyncio
@respx.mock
async def test_call_openrouter_returns_content() -> None:
    route = respx.post("https://openrouter.ai/api/v1/chat/completions").mock(
        return_value=Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": "LLM response text",
                        }
                    }
                ]
            },
        )
    )

    result = await call_openrouter("Test prompt")

    assert route.called is True
    assert result == "LLM response text"
