---
name: otis-requests
description: >
  Read one agent's request map in production: what its users ask for, each type's share, trend and outcomes, and what changed. Also show what our agent can do, each type's severity class and who decides, the weakest type from the weekly readout, and the coverage map's gaps. Also take a saturated type, the map around a feature, or a progress summary. Say Otis cannot serve a what-if or a prediction of what users will ask yet. Judge floors are otis-judge's, triage otis-triage's, benchmark runs otis-benchmark's and eval suites otis-review-evals'.
  Triggers on: "show the request map", "what changed in our request map", "what our agent can do", "severity classes", "rank request types", "who decides", "weakest request type", "a saturated request type", "explore the request map", "a request-map what-if", "a progress summary from the request map", "predict what users will ask", "where are my coverage gaps", "which request types have no test cases", "what is this judge missing", "coverage map", /otis-requests
---

Call the Otis MCP tool `getOtisWorkflow` with `name: "requests"`, then follow the instructions it returns. They are the current version of this workflow. Fetch them each time; do not work from an earlier copy.

## If the Otis tools are missing

`getOtisWorkflow` comes from the Otis MCP server. Look for it among that server's tools, including any tools your agent loads on demand, before you decide it is missing.

If it is missing, do not attempt the workflow without it. Tell the user the Otis MCP server is not connected, give them the step for their agent, and ask them to sign in and try again:

- Claude Code: in Claude, add a custom connector under Customize > Connectors with the URL `https://app.runotis.com/mcp`, then restart Claude Code signed in with the same Claude account. Signed in with an API key: `claude mcp add --transport http otis https://app.runotis.com/mcp`, then `/mcp` to sign in
- Codex: `codex mcp add otis --url https://app.runotis.com/mcp`
- Cursor: open `cursor://anysphere.cursor-deeplink/mcp/install?name=otis&config=eyJ1cmwiOiJodHRwczovL2FwcC5ydW5vdGlzLmNvbS9tY3AifQ==`, or add `{"mcpServers": {"otis": {"url": "https://app.runotis.com/mcp"}}}` to `.cursor/mcp.json`
- VS Code: `code --add-mcp '{"name":"otis","type":"http","url":"https://app.runotis.com/mcp"}'`
- Gemini CLI: `gemini mcp add --transport http otis https://app.runotis.com/mcp`, then `/mcp auth otis` to sign in
- Any other agent: add `https://app.runotis.com/mcp` as a remote MCP server

If the server is already added, it may only need the user to sign in.

More detail: https://www.runotis.com/docs/integrations/mcp-server
