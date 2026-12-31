/** tdr-block.js — a record rendered in an organization's format: the words and layout come from the format, a gap is named. */
import { afterAll, describe, expect, test } from "bun:test";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";

// eslint-disable-next-line @typescript-eslint/no-var-requires
const { loadFormat, renderRecord, render, MISSING } = require("../scripts/tdr-block.js");
const SCRIPT = join(import.meta.dir, "..", "scripts", "tdr-block.js");
const TMP = mkdtempSync(join(tmpdir(), "tdr-block-"));
afterAll(() => rmSync(TMP, { recursive: true, force: true }));

const FMT = join(TMP, "fmt"); mkdirSync(FMT);
const FORMAT = {
  name: "Acme", template: "t.md", output: "exports/board",
  status: { Open: "LIVE", Planned: "NEXT", "In Progress": "DATED", Resolved: "PAID", "Won't Fix": "LOST" }, statusDated: { Open: "DATED" },
  precedence: ["LOST", "LIVE", "NEXT", "DATED", "PAID"], drivers: { Strategy: "S", Architecture: "A", Talent: "T", Process: "P" },
  risks: { "Operational Risk": "Ops", "Security Risk": "Sec" },
  fields: [{ key: "squad", ask: "the squad" }, { key: "found-in", values: { Design: "D", Implementation: "I" } }],
};
writeFileSync(join(FMT, "format.json"), JSON.stringify(FORMAT));
writeFileSync(join(FMT, "t.md"), "## {{title}}\n\n| {{status}} | {{driver}} | {{squad}} | {{initiative}} | {{found-in}} | {{date}} |\n\n### What\n\n{{description}}\n\n### Impact\n\n{{#risks}}\n#### {{type}}\n\n{{text}}\n\n{{/risks}}\n### Fix\n\n{{solutions}}\n\nBy {{target-date}}\n\nEnd\n");

type O = { status?: string; target?: string; keys?: string[]; impact?: string; comps?: string };
const rec = (o: O = {}) => ["---", `status: ${o.status ?? "Open"}`, ...(o.target ? [`target-date: ${o.target}`] : []), "date: 2026-05-13", "driver: Process",
  ...(o.keys ?? ["squad: Orders | Core", "found-in: Design"]), `affected-components: ${o.comps ?? "[Hub API]"}`, "---", "", "# TDR-001: The cache has one node", "", "## Status", "", `\`${o.status ?? "Open"}\``, "",
  "**Initiative**: Order Desk (architecture v1.2.0)", "**Driver**: Process — weak practice", "", "## Description", "", "One node, against [ADR-101](../adr/ADR-101-x.md) and [the guide](https://example.invalid/g). Costs $& {{status}}.", "",
  "## Impact", "", o.impact ?? "### Operational Risk\n\nA node loss stops the flow.\n\n### Security Risk\n\nKeys in memory.", "", "## Possible Solutions", "", "- Option A: replicate.", "", "## Owner", "", "- **Technical**: Platform", "", "---", "", "## History", "", "- 2026-05-13: Created. Status: `Open`.", ""].join("\n");
const fmt = loadFormat(FMT);
const one = (o?: O) => renderRecord("tdr/TDR-001-a.md", rec(o), fmt);

describe("a block in the organization's format", () => {
  test("every value comes from the record, in the format's words; the page stands alone", () => {
    const r = one(); expect(r.missing).toEqual([]);
    expect(r.block).toBe("## The cache has one node\n\n| LIVE | P | Orders \\| Core | Order Desk | D | 2026-05-13 |\n\n### What\n\nOne node, against ADR-101 and [the guide](https://example.invalid/g). Costs $& {{status}}.\n\n### Impact\n\n#### Ops\n\nA node loss stops the flow.\n\n#### Sec\n\nKeys in memory.\n\n### Fix\n\n- Option A: replicate.\n\nEnd\n");
  });
  test("a committed date changes the word and brings its line", () => {
    const r = one({ target: "2027-01-31" }); expect(r.word).toBe("DATED"); expect(r.block).toContain("\n\nBy 2027-01-31\n\nEnd");
    expect(one({ status: "In Progress" }).word).toBe("DATED");
  });
  test("what the record does not state is named, never inferred", () => {
    const r = one({ keys: ["found-in: Production"], impact: "A node loss stops the flow." });
    expect(r.missing).toEqual(["squad", "found-in (`Production` is not in the list)", "risk type"]); expect(r.block).toContain(`#### ${MISSING}\n\nA node loss stops the flow.`);
    expect(one({ impact: "### Security Risk\n" }).missing).toEqual(["impact — Sec"]);
  });
  test("a CRLF record renders the same", () => {
    const p = join(TMP, "crlf"); mkdirSync(join(p, "tdr"), { recursive: true }); writeFileSync(join(p, "tdr/TDR-001-a.md"), rec().replace(/\n/g, "\r\n"));
    expect(render(p, fmt).records[0].block).toBe(one().block);
  });
});

describe("a field drawn from the organization's list", () => {
  const d = join(TMP, "list"); mkdirSync(d);
  writeFileSync(join(d, "format.json"), JSON.stringify({ ...FORMAT, fields: [{ key: "squad", valuesFrom: "squads.json", strip: "^squad\\s+(of\\s+)?" }, FORMAT.fields[1]] }));
  writeFileSync(join(d, "squads.json"), JSON.stringify({ values: [{ code: "ord", name: "Squad of Órders", active: true }, { code: "old", name: "SQUAD Returns", active: false }, { code: "dat", name: "Guild Data", active: true }] }));
  writeFileSync(join(d, "t.md"), "{{squad}}");
  const f = loadFormat(d), of = (s: string) => renderRecord("tdr/TDR-001-a.md", rec({ keys: [`squad: ${s}`, "found-in: Design"] }), f);
  test("the code, the official name or the short one give the short name", () => {
    expect(["ord", "Squad of Orders", "órders", "Guild Data"].map((s) => of(s).block)).toEqual(["Órders", "Órders", "Órders", "Guild Data"]);
  });
  test("outside the list is a gap; an inactive one is rendered and noted; --fields lists the active ones", () => {
    expect([of("Sales").block, of("Sales").missing]).toEqual([MISSING, ["squad (`Sales` is not in the list)"]]);
    expect([of("old").block, of("old").missing, of("old").notes]).toEqual(["Returns", [], ["squad `Returns` is inactive in the list"]]);
    const out = Bun.spawnSync(["bun", SCRIPT, "--format", d, "--fields"]).stdout.toString(); expect(out).toContain("Órders (ord)"); expect(out).not.toContain("Returns");
  });
});

describe("the project", () => {
  const p = join(TMP, "p"); mkdirSync(join(p, "tdr"), { recursive: true });
  writeFileSync(join(p, "tdr/TDR-001-a.md"), rec({ status: "In Progress", comps: "\n  - Hub API\n  - Relay (orders, returns)" }));
  writeFileSync(join(p, "tdr/TDR-002-b.md"), rec({ keys: ["found-in: Design"] }));
  test("a component takes the most severe word among all its records, even when one block is asked for", () => {
    expect(render(p, fmt, ["TDR-001"]).components).toEqual([{ name: "Hub API", status: "LIVE", records: ["TDR-001", "TDR-002"] }, { name: "Relay (orders, returns)", status: "DATED", records: ["TDR-001"] }]);
  });
  test("the CLI writes one file per record, exits 1 on a gap, 2 on an unknown id, and lists the fields", () => {
    const run = (...a: string[]) => { const r = Bun.spawnSync(["bun", SCRIPT, ...a]); return [r.exitCode, r.stdout.toString() + r.stderr.toString()] as const; };
    expect(run(p, "--format", FMT, "TDR-001", "--write")[0]).toBe(0); expect(readFileSync(join(p, "exports/board/TDR-001.md"), "utf8")).toStartWith("## The cache"); expect(existsSync(join(p, "exports/board/TDR-002.md"))).toBe(false);
    const all = run(p, "--format", FMT, "--write"); expect(all[0]).toBe(1); expect(all[1]).toContain("missing: squad");
    expect(run(p, "--format", FMT, "TDR-009")[0]).toBe(2); expect(run("--format", FMT, "--fields")[1]).toContain("found-in: Design | Implementation");
  });
  test("an output outside the project is refused", () => {
    const bad = join(TMP, "bad"); mkdirSync(bad); writeFileSync(join(bad, "format.json"), JSON.stringify({ ...FORMAT, output: "../x" })); writeFileSync(join(bad, "t.md"), "x");
    expect(Bun.spawnSync(["bun", SCRIPT, p, "--format", bad, "--write"]).exitCode).toBe(2); expect(existsSync(join(TMP, "x"))).toBe(false);
  });
});
