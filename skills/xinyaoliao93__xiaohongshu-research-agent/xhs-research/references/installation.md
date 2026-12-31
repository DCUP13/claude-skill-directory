# Installation

The skill package is an instruction layer. Its complete repository, locked Python
environment, Chrome extension, isolated browser profile, and human-authenticated session
remain runtime dependencies.

## Generic SKILL.md-compatible agents

1. Clone the complete repository to a stable local path.
2. Install the repository's locked Python dependencies.
3. Load the repository's `extension/` directory in Chrome.
4. Start the isolated research profile and complete login yourself.
5. Choose one agent-supported installation mode:
   - **copy:** copy `skills/xhs-research/` into the agent's skills directory;
   - **symlink:** create a symlink in the agent's skills directory to
     `skills/xhs-research/` in the repository;
   - **registration:** register the repository's `skills/xhs-research/` directory using
     the agent's skill configuration.
6. For any mode that loads the package outside its repository context, create
   `references/runtime.local.json` inside the installed package with exactly this schema:

```json
{"project_root":"<absolute-repository-root>"}
```

Replace the placeholder with the absolute path of the complete repository. Keep this
machine-local file untracked. Do not put browser state or credentials in it.

When loaded directly from the cloned repository, the agent can find the repository root
by walking upward from `skills/xhs-research/` until it finds `research_keyword.py`.

## Codex

Use the repository-provided installer to copy this package into the Codex skills
directory. The installer records the absolute repository root in
`references/runtime.local.json`; the installed skill reads that file at runtime. Re-run
the installer after moving the repository. Do not hand-copy cookies, tokens, profile
files, QR images, datasets, or logs into the Codex skill directory.

Keep the runtime-path file local and untracked. Registration must point at the skill
package, while execution remains in the full repository and uses its locked Python
interpreter.

## Privacy

Authentication, QR, CAPTCHA, SMS, and safety checks are human-only. Never manually copy,
paste, summarize, or transmit credentials, cookies, session tokens, or browser profiles.
Runtime-required transient access data is restricted to ignored local raw artifacts as
defined by the output contract. Keep research data in repository-local storage and
minimize personal data in reports.
