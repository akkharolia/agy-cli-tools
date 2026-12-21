# Antigravity tools for Claude Code

Create and edit images in Claude Code with your Google Antigravity account, and look things up in Google's official Gemini API docs.

You ask in plain words. No Gemini API key is needed.

> Make a 16:9 banner for our bakery website, warm morning light, using this logo

## What you get

| | What it does | Needs a login? |
|---|---|---|
| `generate-image` skill | Teaches Claude to write a good prompt, use your reference images, check the result and save it in your project | |
| `generate_image` tool | Creates or edits an image | Google account with Antigravity |
| `gemini_search_docs` and `gemini_get_doc` tools | Search and read the Gemini API docs, from Google's public server | No |

## Read Google's terms before you use this

Images are made by Google Antigravity on your own account, so Google's terms apply to you. Read these first, and do not use the image tool if you do not agree to them:

- [Google Antigravity Additional Terms of Service](https://antigravity.google/terms)
- [Google Terms of Service](https://policies.google.com/terms)
- [Google Privacy Policy](https://policies.google.com/privacy)

The main points of the Antigravity terms, as of December 2026. This is a summary, not legal advice, and Google's own text is what counts:

- **Allowed:** running the unmodified Antigravity program through its supported interfaces, including "using the Antigravity CLI in headless mode" and "calling it as a tool or subagent from another harness". This plugin works that way.
- **Not allowed:** using your Antigravity login tokens in other software, modifying or bypassing Antigravity, or using it as "a raw model proxy". Do not change this plugin to do any of these.
- **Your data:** Google staff and contractors may view and use your interactions, so do not send private or confidential images.
- **Your responsibility:** you answer for what the AI agent does on your account.
- **If you break the terms:** Google may suspend your Antigravity access. Google decides how the terms are enforced, so there is no guarantee that your account will not be affected.

## Before you install

You need:

- [Claude Code](https://code.claude.com/docs)
- [uv](https://docs.astral.sh/uv/getting-started/installation/), which runs the image tool
- The [Antigravity CLI](https://antigravity.google/docs/cli/install) (`agy`). If you use the Antigravity extension for VS Code, you may already have it in `~/.gemini/bin`, and the plugin finds it there.

## Install

In Claude Code, run:

```
/plugin marketplace add YOUR_GITHUB_USERNAME/antigravity-tools
/plugin install antigravity-tools@antigravity-tools
```

Then restart Claude Code.

## Use it

Ask for an image:

> Draw a flat illustration of a delivery scooter, blue and white, square

**Use your own images.** Drag up to 3 images into the prompt, or paste them, and say what each one is for:

> Use the first image as the logo and match the style of the second

PNG and JPG work best. If your terminal does not accept dropped files, type the file's full path.

**Ask about the Gemini API:**

> Check the Gemini docs: how does context caching work?

### Signing in

If you are signed out, your browser opens Google's sign-in page the first time you ask for an image. Claude waits up to 5 minutes, then carries on.

On a machine with no browser, such as a server over SSH, run `agy login --no-browser` in a terminal first.

If the terminal says `agy: command not found`, use `~/.gemini/bin/agy` instead of `agy`.

## If something goes wrong

| Problem | What to do |
|---|---|
| "Quota exhausted" | You have used up your Antigravity image quota. The message usually says when it resets. |
| "agy is not installed" | Install the [Antigravity CLI](https://antigravity.google/docs/cli/install), then restart Claude Code. |
| Sign-in did not finish | Run `agy login` in a terminal, then ask again. |
| `antigravity-image` does not connect | Check that `uv --version` works. The first start downloads a few Python packages, so on a slow connection restart Claude Code and try again. |
| The logo looks slightly wrong | Image models redraw logos. Ask Claude to generate the background only and place your real logo on top. |

## How it works, and your account

The image tool starts the official, unmodified `agy` program on your computer in its [headless mode](https://antigravity.google/docs/cli/headless) and asks it for one image. It never reads or copies your Google login.

- Your prompt and reference images are sent to Google, under [Google's terms](#read-googles-terms-before-you-use-this).
- `agy` is given access to the folder that holds each reference image, not just the image. Keep reference images out of folders with private files.

This is an unofficial project. It is not made or endorsed by Google or Anthropic.

## Development

```
uv run --script test_server.py    # tests, no Google account or quota used
claude plugin validate .          # checks the plugin files
claude --plugin-dir .             # try it without installing
```

Tested on Linux only. Raise `version` in `.claude-plugin/plugin.json` with every release, or people who installed it will not get the update.

## License

[MIT](LICENSE). This covers the code in this repository only. Antigravity, the Gemini docs and Google's services stay under Google's terms.
