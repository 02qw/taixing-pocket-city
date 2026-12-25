"""Call the local Blender MCP server (mcp-for-blender) from the command line.

This is our own MCP client: it starts the stdio MCP server `mcp-for-blender`,
performs the MCP handshake, then calls one tool on the Blender connection.

Usage:
  python scripts/blender/mcp_call.py --tool get_scene_info
  python scripts/blender/mcp_call.py --code-file scripts/blender/build_city.py
  python scripts/blender/mcp_call.py --code "import bpy; print(len(bpy.data.objects))"
  python scripts/blender/mcp_call.py --list-tools
"""
import argparse, asyncio, json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOG_DIR = ROOT / "scripts" / "blender" / "mcp_logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)


def text_of(result):
    """Best-effort readable rendering of an MCP CallToolResult."""
    parts = []
    for item in getattr(result, "content", []) or []:
        t = getattr(item, "text", None)
        if t is not None:
            parts.append(t)
    if not parts:
        parts.append(str(result))
    return "\n".join(parts)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tool", default=None)
    ap.add_argument("--code", default=None)
    ap.add_argument("--code-file", default=None)
    ap.add_argument("--out-file", default=None)
    ap.add_argument("--list-tools", action="store_true")
    ap.add_argument("--raw", action="store_true")
    args = ap.parse_args()

    try:
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
    except Exception as e:
        print("MCP Python client is not installed:", e)
        sys.exit(2)

    exe = shutil.which("mcp-for-blender")
    if not exe:
        print("mcp-for-blender executable not found on PATH")
        sys.exit(2)

    params = StdioServerParameters(command=exe, args=[], env=None)
    errlog = open(LOG_DIR / "mcp_server.log", "a", encoding="utf-8")
    async with stdio_client(params, errlog=errlog) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            if args.list_tools:
                for t in tools.tools:
                    print(f"- {t.name}")
                return
            names = {t.name for t in tools.tools}
            if args.code_file or args.code is not None:
                code = Path(args.code_file).read_text(encoding="utf-8") if args.code_file else args.code
                tool_name = "execute_blender_code"
                arguments = {"code": code}
            else:
                tool_name = args.tool or "get_scene_info"
                arguments = {}
            if tool_name not in names:
                print(f"tool not found: {tool_name}; available: {sorted(names)}")
                sys.exit(2)
            result = await session.call_tool(tool_name, arguments)
            out = text_of(result)
            if args.out_file:
                Path(args.out_file).write_text(out, encoding="utf-8")
            print(out[:12000])
            if len(out) > 12000:
                print(f"\n... [truncated, total {len(out)} chars] ...")


if __name__ == "__main__":
    asyncio.run(main())
