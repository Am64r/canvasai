import json
import subprocess
import sys


def main() -> None:
    cmd = sys.argv[1].split(" ") if False else None
    sep = sys.argv.index("--")
    server_cmd = sys.argv[1:sep]
    tool_args = json.loads(sys.argv[sep + 1])
    tool = sys.argv[sep + 2] if len(sys.argv) > sep + 2 else "get_transcript"
    proc = subprocess.Popen(
        server_cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    def send(obj):
        proc.stdin.write(json.dumps(obj) + "\n")
        proc.stdin.flush()

    def read():
        line = proc.stdout.readline()
        return json.loads(line) if line else None

    send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "probe", "version": "1.0"}}})
    print("INIT:", json.dumps(read())[:400])
    send({"jsonrpc": "2.0", "method": "notifications/initialized"})
    send({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": tool, "arguments": tool_args}})
    result = read()
    print("RESULT:", json.dumps(result)[:2500])
    proc.kill()


main()
