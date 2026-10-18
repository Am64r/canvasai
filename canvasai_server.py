import asyncio
import sys

from assignment_tools import register_assignment_reader_tools
from book_tools import register_book_tools
from canvas_mcp.core.config import get_config, validate_config
from canvas_mcp.core.logging import log_error, log_info
from canvas_mcp.core.tool_policy import apply_tool_policy, resolve_tool_policy
from canvas_mcp.server import create_server, register_all_tools


def main() -> None:
    if not validate_config():
        log_error("Please check your canvas-mcp/.env file configuration")
        sys.exit(1)
    config = get_config()
    mcp = create_server()
    register_all_tools(mcp, role="student")
    policy = resolve_tool_policy(config.allowed_write_tools, "stdio")
    removed = asyncio.run(apply_tool_policy(mcp, policy))
    if removed:
        log_info(f"Tool policy removed: {', '.join(removed)}")
    register_assignment_reader_tools(mcp)
    register_book_tools(mcp)
    mcp.run()


if __name__ == "__main__":
    main()
