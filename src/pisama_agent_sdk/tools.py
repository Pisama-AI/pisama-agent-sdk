"""Custom tools for Claude Agent SDK integration. Thin forwarder.

The real implementation lives in :mod:`pisama.agents.tools`. Usage:

    from claude_agent_sdk import ClaudeAgentOptions, SdkMcpTool, create_sdk_mcp_server
    from pisama_agent_sdk import create_check_tool

    server = create_sdk_mcp_server("pisama", tools=[SdkMcpTool(**create_check_tool())])
    options = ClaudeAgentOptions(
        mcp_servers={"pisama": server},
        allowed_tools=["mcp__pisama__pisama_check"],
    )
"""

from pisama.agents.tools import (
    PISAMA_CHECK_DESCRIPTION,
    PISAMA_CHECK_TOOL_SCHEMA,
    create_check_tool,
    pisama_check_handler,
)

__all__ = [
    "PISAMA_CHECK_TOOL_SCHEMA",
    "PISAMA_CHECK_DESCRIPTION",
    "pisama_check_handler",
    "create_check_tool",
]
