import pytest
from fastmcp import Client
from repolens.tools import mcp


@pytest.mark.asyncio
async def test_tool_registration():

    async with Client(mcp) as client:

        tools = await client.list_tools()

        names = [tool.name for tool in tools]

        expected = [
            "get_project_structure",
            "read_file",
            "search_code",
            "find_todos",
            "analyze_dependencies",
            "get_git_history",
            "get_git_diff",
            "scan_code",
            "save_report"
        ]

        for name in expected:
            assert name in names


@pytest.mark.asyncio
async def test_project_structure():

    async with Client(mcp) as client:

        result = await client.call_tool(
            "get_project_structure",
            {"folder": "sample_repo"}
        )

        output = result.content[0].text

        assert "app.py" in output
        assert "utils.py" in output
        assert ".git" not in output


@pytest.mark.asyncio
async def test_read_file():

    async with Client(mcp) as client:

        result = await client.call_tool(
            "read_file",
            {"file": "sample_repo/utils.py"}
        )

        output = result.content[0].text

        assert "def add" in output



@pytest.mark.asyncio
async def test_unauthorized_path():

    async with Client(mcp) as client:

        result = await client.call_tool(
            "read_file",
            {"file": "sample_repo/../pyproject.toml"}
        )

        output = result.content[0].text

        assert "Access outside repository is denied" in output



@pytest.mark.asyncio
async def test_sensitive_file():

    async with Client(mcp) as client:

        result = await client.call_tool(
            "read_file",
            {"file": "sample_repo/.env"}
        )

        output = result.content[0].text

        assert "Sensitive file access denied" in output


@pytest.mark.asyncio
async def test_find_todos():

    async with Client(mcp) as client:

        result = await client.call_tool(
            "find_todos",
            {"folder": "sample_repo"}
        )

        output = result.content[0].text

        assert "TODO" in output
        assert "FIXME" in output


@pytest.mark.asyncio
async def test_dependencies():

    async with Client(mcp) as client:

        result = await client.call_tool(
            "analyze_dependencies",
            {"folder": "sample_repo"}
        )

        output = result.content[0].text

        assert "fastapi" in output
        assert "requests" in output


@pytest.mark.asyncio
async def test_scan_code():

    async with Client(mcp) as client:

        result = await client.call_tool(
            "scan_code",
            {"folder": "sample_repo"}
        )

        output = result.content[0].text

        assert "Unsafe expression evaluation" in output
        assert "Potential command injection" in output



@pytest.mark.asyncio
async def test_invalid_report_filename():

    async with Client(mcp) as client:

        result = await client.call_tool(
            "save_report",
            {
                "content": "Testing report security",
                "filename": "../test.md"
            }
        )

        output = result.content[0].text

        assert "Invalid Markdown filename" in output