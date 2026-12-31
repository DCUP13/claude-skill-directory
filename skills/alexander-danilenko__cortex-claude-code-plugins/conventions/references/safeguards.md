# Safeguards

Read this when you set up the gates in a project, when a gate fails and you are not sure how to respond, or when a change needs a new dependency or a new package.

## Install the gates

A project is protected when these three files exist. When one is missing, offer to install it from this skill's `assets/` before doing other work; do not install silently into a repository that has its own lint or CI setup.

| Asset | Install as | Then |
| --- | --- | --- |
| `assets/golangci.yml` | `.golangci.yml` | replace `example.com/shop` with the module path; list the domain packages and adapters in depguard |
| `assets/Makefile` | `Makefile` | nothing; merge the targets by hand when a Makefile exists |
| `assets/ci.yml` | `.github/workflows/ci.yml` | make the `check` job required on the default branch |

The tools run through `go run <module>@latest`, so nothing is installed by hand and nothing needs upgrading. The first run after a release compiles the tool and takes a few minutes; later runs use the build cache. A new linter release can report a finding in code that did not change: fix it like any other finding.

## What `make check` stops

| Gate | Stops |
| --- | --- |
| `tidy` | a `go.mod` that lists a module the code does not use, or misses one it does |
| `lint` | ignored errors, unchecked type assertions, unclosed response bodies and rows, requests without a context, a `switch` that misses a constant, unformatted code |
| `lint` | **the import rule**: a domain package importing I/O or an adapter |
| `lint` | **the dependency allowlist**: an import of a module nobody approved |
| `lint` | structure with no use: an interface with one implementation behind it, an interface over five methods, an unused parameter, an overlong function |
| `test` | data races (`-race`) and tests that pass only in one order (`-shuffle`) |
| `vuln` | a dependency with a known vulnerability on a path the program can reach |
| `deadcode` | functions nothing calls |

No gate can tell whether the behavior is the one that was asked for. Only a test can, which is why every behavior change comes with one.

## When a gate fails

Fix the code. The gate is the specification; a change that makes the gate quieter instead of the code better removes the protection for every later change.

- **A lint finding**: change the code so the finding goes away. When the linter is wrong for this one line, stop and ask before adding `//nolint:<linter> // reason: ...`.
- **A failing test**: find out whether the code or the test is wrong. Changing the test is correct only when the required behavior changed; say so and show the old and new assertion.
- **A golden file mismatch**: show the diff and the reason before running `-update`.
- **A race**: fix the shared access. Do not remove `-race`, add a sleep, or mark the test skipped.
- **Dead code**: delete it. Code kept for later is not kept by anyone.
- **The allowlist or the import rule**: see the next section.

## Stop and ask

These changes alter what the project is, not just what it does, so a person decides. In an unattended run, do everything else, leave these undone, and list them in the report.

- A new module in `go.mod`, or a new line in the depguard allowlist. Say what it is for and what the standard library would cost instead.
- A new package under `internal/`, or moving code between packages.
- Any edit to `.golangci.yml`, the `Makefile` gates, or the CI workflow.
- A `//nolint`, a `t.Skip`, a deleted test, or a regenerated golden file.
- A change to an exported API, a wire format, a schema or a database migration.
- New concurrency: a goroutine, a channel, a mutex.
- `unsafe`, `reflect`, cgo, or a `//go:` directive.

A project that runs agents unattended can make the first three mechanical with a deny rule in `.claude/settings.json`:

```json
{
  "permissions": {
    "deny": [
      "Edit(.golangci.yml)",
      "Edit(Makefile)",
      "Edit(.github/workflows/**)"
    ]
  }
}
```

## Earn every abstraction

Each of these needs a reason that exists in the code today. Write the reason in the doc comment; when you cannot name one, write the direct version.

| Adding | Justified when | Otherwise |
| --- | --- | --- |
| An interface | it crosses an I/O boundary, or two implementations exist now | use the concrete type |
| A package | it holds a concept with its own rules, or an external system | a file in the existing package |
| A generic type or func | the same body exists for three types | write it for the one type |
| An option or a setting | a caller passes two different values today | a constant |
| A helper | it is called from three places, or it names a step that is hard to read inline | inline the lines |
| A goroutine | the work is I/O-bound and measured to be too slow in sequence, or the task is a server | a loop |

When concurrency is justified, keep it reviewable by someone who does not write Go daily:

- Start goroutines through `errgroup.Group` (or `sync.WaitGroup.Go`), with a context, so every goroutine has an owner that waits for it and a way to stop.
- Never start one with a bare `go` whose end nothing waits for.
- Share by passing values into the goroutine and returning results; a mutex guards the smallest struct that needs it and sits beside the fields it guards.
- Set a timeout on every outbound call: `http.Client{Timeout: ...}`, `context.WithTimeout` around a query. The zero value waits forever.
