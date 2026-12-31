# Vector Craft desktop

Use an image-capable assistant to generate a PNG, then use Vector Craft's MCP tools to place it and add editable elements. Art Skill runs in your assistant. Vector Craft supplies the editor. Its browser version cannot serve as the desktop MCP connection.

## Connect the open window

1. Install [Vector Craft desktop and its CLI](https://github.com/storytold/vectorcraft/releases) and install Art Skill in your assistant. On macOS the CLI may be a separate download. Check `vectorcraft-cli --help` or use its absolute path.
2. In **Edit → Preferences → AI Integrations**, enable **Let AI agents use this window** and **Allow Agent Control**. Some builds expose the switch in the ArtCraft Launcher instead. Choose a dedicated project folder for agent files, shared with your assistant. Keep the window open.
3. Register one server in the assistant. In Codex, run the following in a terminal.

```sh
codex mcp add vectorcraft -- vectorcraft-cli mcp
codex mcp list
```

For a per-user Windows installation without the CLI on PATH, use PowerShell instead.

```powershell
$cli = "$env:LOCALAPPDATA\Programs\ArtCraft\VectorCraft\vectorcraft-cli.exe"
if (Test-Path -LiteralPath $cli) { codex mcp add vectorcraft -- $cli mcp }
codex mcp list
```

For Claude Code, use `claude mcp add vectorcraft -- vectorcraft-cli mcp`. For a client that accepts an MCP JSON configuration, merge this entry into its existing servers.

```json
{"mcpServers":{"vectorcraft":{"command":"vectorcraft-cli","args":["mcp"]}}}
```

Restart the assistant and ask it to check the connection mode and allowed folders using `agent_folders`. Verify the window is reachable before asking for a visible edit. An MCP listing alone cannot confirm this. A plain server can fall back to a headless process with your account's file access if window control is unavailable.

## Keep work inside one folder

For a headless session, register this alternative **instead** of the open-window command. Replace both paths with the same existing absolute project folder. Explicit roots force headless operation. Open the saved document manually.

```sh
codex mcp add vectorcraft -- vectorcraft-cli mcp --automation-read-root "/path/to/project" --automation-write-root "/path/to/project"
```

## Try a poster

Paste this into Codex chat or change the prefix to `/art-skill` for Claude Code or Cursor.

```text
$art-skill make a square poster of a sunset bay in pink-phosphor. Leave the top clear. Generate one PNG with no lettering. Review it, then place it in a new Vector Craft document. Add NIGHT WATCH as editable type on its own layer. Save a new .vectorcraft file and a PNG proof in the shared project folder.
```

For the assistant, confirm the image tool and MCP tools separately. Check the output folder before generation. Use a fresh document matching the actual PNG dimensions and the editor's `file.place` command with the reviewed path. Embed the image where supported, preserve aspect ratio, and verify the placed bounds, type, document and proof. Report each saved path and any failed step. Avoid overwriting open work. Placing a bitmap preserves pixels. Tracing is a separate, approximate operation.

If the image tool is missing, save the brief and plan. If only the connection is missing, keep the PNG and choose **File → Place** in the desktop editor. If access is denied, move a copy into the shared folder or choose an approved project folder.

Setup checked against the [upstream MCP reference](https://github.com/storytold/vectorcraft/blob/main/docs/mcp.md), [placement protocol](https://github.com/storytold/vectorcraft/blob/main/docs/control-protocol.md) and [Codex registration guide](https://craft.wiki/apps/connect-ai/codex-chatgpt/) on 14 December 2026. Live generation and placement depend on the installed host and editor build.
