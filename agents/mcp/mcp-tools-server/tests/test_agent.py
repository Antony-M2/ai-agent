import pytest
from fastmcp import Client

from mcp_tools_server.agent import build, run


def test_build():
    assert build().name == "real-world-tools"


async def test_lists_tools_resources_prompts():
    async with Client(build()) as client:
        tools = {t.name for t in await client.list_tools()}
        assert {"get_weather_for_place", "search_wikipedia", "convert_currency", "check_vulnerabilities"} <= tools
        assert "agents://catalog" in {str(r.uri) for r in await client.list_resources()}
        assert "research_brief" in {p.name for p in await client.list_prompts()}
        prompt = await client.get_prompt("research_brief", {"topic": "MCP"})
        assert "MCP" in prompt.messages[0].content.text


@pytest.mark.live
def test_selftest_live():
    result = run()
    assert result["catalog_agents"] == 50
    assert result["sample_convert_currency"]
