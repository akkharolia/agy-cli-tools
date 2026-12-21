# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp>=1.10,<2"]
# ///
import json
import tempfile
from pathlib import Path

import anyio

import server
from server import parse

with tempfile.TemporaryDirectory() as d:
    brain = Path(d)
    for f in ("main/apple_1.jpg", "main/notes.md", "other/unrelated.jpg"):
        (brain / f).parent.mkdir(exist_ok=True)
        (brain / f).touch()
    ok = "\n".join(map(json.dumps, [
        {"event": "init", "conversation_id": "main"},
        {"event": "result", "result": {"conversation_id": "main", "response": "done\n"}},
    ]))
    assert parse("noise\n" + ok, brain) == ([str(brain / "main/apple_1.jpg")], "done")
    failed = json.dumps({"event": "result", "result": {"conversation_id": "", "error": "quota"}})
    assert parse(failed, brain) == ([], "quota")


async def check_login(tmp: Path, login_works: bool) -> int:
    """Run two parallel logins against a fake agy; return how many sign-ins it opened."""
    server.AGY = tmp / "agy"
    server.AGY.write_text(
        f'#!/bin/sh\ncd {tmp}\n[ "$2" = --status ] && {{ [ -e in ]; exit; }}\n'
        f'echo x >> opened\n{"touch in" if login_works else "exit 1"}\n'
    )
    server.AGY.chmod(0o755)
    async with anyio.create_task_group() as tg:
        tg.start_soon(server.ensure_login)
        if login_works:
            tg.start_soon(server.ensure_login)
    return len((tmp / "opened").read_text().split())


with tempfile.TemporaryDirectory() as d:
    assert anyio.run(check_login, Path(d), True) == 1
with tempfile.TemporaryDirectory() as d:
    try:
        anyio.run(check_login, Path(d), False)
    except* RuntimeError as e:
        assert "agy login" in str(e.exceptions[0])
    else:
        raise AssertionError("failed login must raise")
server.AGY = None
try:
    anyio.run(server.ensure_login)
except RuntimeError as e:
    assert "not installed" in str(e)
else:
    raise AssertionError("missing agy must raise")
print("ok")
