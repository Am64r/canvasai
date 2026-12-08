import asyncio
import pathlib
import sys

from fastmcp import Client
from fastmcp.client.transports import StdioTransport

SERVER_SCRIPT = pathlib.Path(__file__).resolve().parent / "run-canvas-mcp.sh"


async def main() -> None:
    transport = StdioTransport(command=str(SERVER_SCRIPT), args=[])
    async with Client(transport) as client:
        tools = await client.list_tools()
        names = [t.name for t in tools]
        print(f"TOOLS: {len(names)}")
        interesting = [
            n
            for n in names
            if any(k in n for k in ("upcoming", "todo", "assignment", "file", "syllabus", "page"))
        ]
        print("INTERESTING:", ", ".join(sorted(interesting)))
        tool = sys.argv[1] if len(sys.argv) > 1 else "get_my_upcoming_assignments"
        import json

        args = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
        print(f"\nCALLING: {tool} {args}")
        result = await client.call_tool(tool, args)
        for block in result.content:
            text = getattr(block, "text", None)
            if text:
                print(text[:3000])


asyncio.run(main())
