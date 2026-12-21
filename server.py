# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp>=1.10,<2"]
# ///
"""MCP server exposing Antigravity's built-in generate_image through headless `agy -p`."""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Annotated

import anyio
from mcp.server.fastmcp import FastMCP
from pydantic import Field

# the VS Code extension installs agy in ~/.gemini/bin, which is not on PATH
AGY = shutil.which("agy") or shutil.which("agy", path=Path.home() / ".gemini/bin") or shutil.which("agy", path=Path.home() / ".local/bin")
BRAIN = Path.home() / ".gemini/antigravity-cli/brain"
TIMEOUT_S = 300

mcp = FastMCP("antigravity-image")
login_lock = anyio.Lock()


async def run_agy(*args: str, cwd: str | None = None) -> subprocess.CompletedProcess[bytes]:
    if not AGY:
        raise RuntimeError("The Antigravity CLI (agy) is not installed. See https://antigravity.google/docs/cli/install")
    # stdin must not be inherited: it carries the MCP protocol
    return await anyio.run_process([str(AGY), *args], stdin=subprocess.DEVNULL, check=False, cwd=cwd)


async def ensure_login() -> None:
    """If signed out, open Google sign-in in the browser and wait for the user to finish."""
    async with login_lock:  # parallel image calls must open one sign-in page, not several
        if (await run_agy("login", "--status")).returncode == 0:
            return
        with anyio.move_on_after(TIMEOUT_S):
            await run_agy("login")
        if (await run_agy("login", "--status")).returncode != 0:
            raise RuntimeError(
                "Not signed in to Google Antigravity, and browser sign-in did not complete. "
                f"Ask the user to run `{AGY} login` in a terminal, then try again."
            )


def parse(stream: str, brain: Path) -> tuple[list[str], str]:
    """Return (saved image paths, final message) from agy's stream-json output."""
    conversation, message = "", ""
    for line in stream.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        conversation = event.get("conversation_id") or conversation
        if result := event.get("result"):
            conversation = result.get("conversation_id") or conversation
            message = result.get("error") or result.get("response") or ""
    # agy delegates to a subagent, but the image lands in the top-level conversation's folder
    images = [
        str(p)
        for p in (brain / conversation).glob("*")
        if conversation and p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
    ]
    return sorted(images), message.strip()


@mcp.tool()
async def generate_image(
    prompt: str,
    image_name: Annotated[str, Field(pattern=r"^[a-z0-9_-]+$", description="Short file name, no extension")],
    aspect_ratio: Annotated[str, Field(pattern=r"^\d+:\d+$", description="For example 1:1, 3:4, 4:3, 16:9")] = "1:1",
    image_paths: Annotated[list[str], Field(max_length=3, description="Absolute paths of reference images to edit or match")] = [],
) -> list[str]:
    """Generate or edit an image with Google Antigravity. Returns the absolute path of the saved image.

    If the user is signed out, this opens Google sign-in in their browser and waits up to 5 minutes for them.
    Uses the user's Antigravity image quota. On a quota error, report it and do not retry."""
    for p in image_paths:
        if not (Path(p).is_absolute() and Path(p).is_file()):
            raise ValueError(f"not an absolute path to an existing file: {p}")
    args = {"Prompt": prompt, "ImageName": image_name, "AspectRatio": aspect_ratio}
    if image_paths:
        args["ImagePaths"] = image_paths
    request = (
        "Generate exactly one image with the generate_image tool, using these arguments verbatim. "
        "Do not rewrite the prompt and do not retry on failure. If it fails, reply with the exact error.\n"
        + json.dumps(args, ensure_ascii=False)
    )
    flags = ["--output-format", "stream-json"]
    for parent in {str(Path(p).parent) for p in image_paths}:
        flags += ["--add-dir", parent]
    await ensure_login()
    with tempfile.TemporaryDirectory() as cwd, anyio.fail_after(TIMEOUT_S):
        run = await run_agy(*flags, "-p", request, cwd=cwd)
    images, message = parse(run.stdout.decode(errors="replace"), BRAIN)
    if not images:
        raise RuntimeError(message or run.stderr.decode(errors="replace")[-500:] or "agy returned no image")
    return images


if __name__ == "__main__":
    mcp.run()
