#!/usr/bin/env node
// tdr-block.js — a TDR in the format an organization registers its debt in (a modelling tool, a board): one Markdown block per
// record, rendered from tdr/ by code. The record stays the source; the format is data an institution pack provides (`tdrFormat`).
//
//   bun tdr-block.js <project-root> --format <dir> [TDR-NNN …] [--write] [--json]    the blocks; --write puts one file per record in the format's `output`
//   bun tdr-block.js --format <dir> --fields                                          what a record needs besides the template, to ask when it is created
//
// <dir> is `packs.js --path tdr-format`: `format.json` and the template it names.
//   template    Markdown with {{title}} {{status}} {{driver}} {{initiative}} {{date}} {{target-date}} {{description}} {{solutions}}, one {{<key>}}
//               per entry of `fields`, and {{#risks}} … {{type}} … {{text}} … {{/risks}}; a line whose only value is an empty {{target-date}} is dropped
//   status      the record's status → the format's word; `statusDated` — the same for a record that carries `target-date:`
//   precedence  the format's status words, most severe first: a component with several records takes the first present
//   drivers     Driver → the format's word · risks: `### <heading>` under `## Impact` → the format's risk type
//   fields      [{ key, ask, values? | valuesFrom?, strip? }] — frontmatter keys the format needs; `values` maps the closed set the record
//               may carry; `valuesFrom` names a JSON file of the folder, { values: [{ code, name, active }] }: the record carries a name or
//               its code, the block the name, without what the regular expression `strip` matches; an inactive one is rendered and noted
//   output      the folder --write uses, inside the project
//
// A value the record does not carry, or one outside its list, is written `[NOT DOCUMENTED]` and listed; exit 1 while one is missing. Never inferred.
'use strict';
const fs = require('fs');
const path = require('path');
const { checkRecord, frontmatter, listOf, field, sectionBody, ORDER } = require('./tdr-check.js');

const MISSING = '[NOT DOCUMENTED]';
const read = (p) => fs.readFileSync(p, 'utf8').replace(/\r\n?/g, '\n');
const sectionOf = (name) => ORDER.find(([n]) => n === name)[1];
const fold = (s) => String(s || '').normalize('NFD').replace(/\p{M}/gu, '').replace(/\s+/g, ' ').trim().toLowerCase();
const pick = (map, word) => { const k = Object.keys(map || {}).find((x) => fold(x) === fold(word)); return k ? map[k] : null; };

function loadFormat(dir) {
  const f = JSON.parse(read(path.join(dir, 'format.json')));
  ['template', 'status', 'drivers', 'risks', 'fields', 'output'].forEach((k) => { if (!f[k]) throw new Error(`${path.join(dir, 'format.json')}: no "${k}"`); });
  const fields = f.fields.map((x) => {
    if (!x.valuesFrom) return x;
    const strip = x.strip ? new RegExp(x.strip, 'i') : null;
    return { ...x, list: JSON.parse(read(path.join(dir, x.valuesFrom))).values.map((v) => ({ ...v, shown: strip ? v.name.replace(strip, '') : v.name })) };
  });
  return { ...f, fields, body: read(path.join(dir, f.template)) };
}

// prose for a page outside the repository: no comments, a relative link is its text, a heading inside a section is bold
const portable = (s) => s.replace(/<!--[\s\S]*?-->/g, '').replace(/\[([^\]]+)\]\((?!https?:|mailto:)[^)]*\)/g, '$1')
  .replace(/^#{2,6}\s+(.+)$/gm, '**$1**').replace(/^\s*---\s*$/gm, '').replace(/\n{3,}/g, '\n\n').trim();
const cell = (s) => portable(s).replace(/\s*\n\s*/g, ' ').replace(/(?<!\\)\|/g, '\\|');

function renderRecord(file, src, fmt) {
  const lines = src.split('\n'), { keys } = frontmatter(src), missing = [], notes = [];
  const need = (what, v) => { if (v) return v; missing.push(what); return MISSING; };
  const text = (name) => { const s = sectionBody(lines, sectionOf(name)); return s ? s.lines.map((l) => l.t).join('\n') : ''; };
  const top = sectionBody(lines, sectionOf('Status')) || { lines: [] };
  const labelled = (...l) => (field(top.lines, l) || {}).v || '';
  const status = checkRecord(file, src).status, dated = /^\d{4}-\d{2}-\d{2}$/.test(keys['target-date'] || '');
  const word = status && ((dated && (fmt.statusDated || {})[status]) || fmt.status[status]);
  const v = {
    title: need('title', cell((src.match(/^#\s+(.+)$/m) || [])[1] || '').replace(/^TDR-\d+\s*[:.—–-]\s*/i, '')),
    status: need('status', word),
    driver: need('driver', pick(fmt.drivers, keys.driver || labelled('Driver', 'Impulsor', 'Causa').split(/\s+[—–-]\s+/)[0])),
    initiative: need('initiative', cell(labelled('Initiative', 'Iniciativa')).replace(/\s*\((?:architecture|arquitectura)\s+v[^)]*\)\s*$/i, '')),
    date: need('date', /^\d{4}-\d{2}-\d{2}$/.test(keys.date || '') ? keys.date : ''),
    'target-date': dated ? keys['target-date'] : '',
    description: need('description', portable(text('Description'))),
    solutions: need('possible solutions', portable(text('Possible Solutions'))),
  };
  fmt.fields.forEach((f) => {
    const raw = keys[f.key] || '';
    let val = f.values ? pick(f.values, raw) : raw;
    if (f.list) {
      const hit = raw && f.list.find((x) => [x.code, x.name, x.shown].some((n) => fold(n) === fold(raw)));
      val = hit ? hit.shown : null;
      if (hit && hit.active === false) notes.push(`${f.key} \`${hit.shown}\` is inactive in the list`);
    }
    v[f.key] = cell(need(raw && !val ? `${f.key} (\`${raw}\` is not in the list)` : f.key, val));
  });

  // `### <risk>` under Impact; text before the first one belongs to no type, and says so
  const parts = [{ type: null, text: [] }];
  text('Impact').split('\n').forEach((l) => { const h = l.match(/^###\s+(.+?)\s*$/), t = h && pick(fmt.risks, h[1]); if (t) parts.push({ type: t, text: [] }); else parts[parts.length - 1].text.push(l); });
  const risks = parts.map((p) => ({ type: p.type, text: portable(p.text.join('\n')) })).filter((p) => p.type || p.text);
  if (!risks.length) risks.push({ type: null, text: '' });
  risks.forEach((r) => { r.text = need(r.type ? `impact — ${r.type}` : 'impact', r.text); r.type = need('risk type', r.type); });

  // one pass over the template, so a value that contains `{{…}}` or `$` stays as written
  const fill = (tpl, vals) => tpl.replace(/\{\{([\w-]+)\}\}/g, (m, k) => (k in vals ? vals[k] : m));
  const block = fmt.body.split(/(\{\{#risks\}\}\n?[\s\S]*?\{\{\/risks\}\}\n?)/).map((part) => {
    const m = part.match(/^\{\{#risks\}\}\n?([\s\S]*?)\{\{\/risks\}\}\n?$/);
    if (m) return risks.map((r) => fill(m[1], r)).join('');
    return fill(v['target-date'] ? part : part.replace(/^.*\{\{target-date\}\}.*\n(?:[ \t]*\n)?/gm, ''), v);
  }).join('');
  return { id: path.basename(file).match(/^TDR-\d+/i)[0].toUpperCase(), file, status, word: word || null, affected: listOf(keys['affected-components']), missing: [...new Set(missing)], notes, block };
}

function render(root, fmt, ids = []) {
  const dir = path.join(root, 'tdr');
  const all = (fs.existsSync(dir) ? fs.readdirSync(dir) : []).filter((n) => /^TDR-\d+.*\.md$/i.test(n)).sort().map((n) => renderRecord('tdr/' + n, read(path.join(dir, n)), fmt));
  // the component's one word comes from every record on it, whichever blocks were asked for
  const by = new Map(); all.forEach((r) => r.affected.forEach((c) => by.set(c, [...(by.get(c) || []), r])));
  const rank = (w) => { const i = (fmt.precedence || []).indexOf(w); return i < 0 ? Infinity : i; };
  const wanted = (r) => !ids.length || ids.includes(r.id);
  const components = [...by].filter(([, rs]) => rs.some(wanted)).map(([name, rs]) => ({ name, status: rs.map((r) => r.word).filter(Boolean).sort((a, b) => rank(a) - rank(b))[0] || null, records: rs.map((r) => r.id) }));
  return { records: all.filter(wanted), components, unknown: ids.filter((id) => !all.some((r) => r.id === id)) };
}

module.exports = { loadFormat, renderRecord, render, MISSING };

if (require.main === module) {
  const args = process.argv.slice(2), fi = args.indexOf('--format'), dir = fi >= 0 ? args[fi + 1] : null;
  const rest = args.filter((a, i) => !a.startsWith('--') && (fi < 0 || i !== fi + 1));
  const ids = rest.filter((a) => /^TDR-\d+$/i.test(a)).map((a) => a.toUpperCase()), root = rest.find((a) => !/^TDR-\d+$/i.test(a));
  if (!dir || (!root && !args.includes('--fields'))) { console.error('usage: bun tdr-block.js <project-root> --format <dir> [TDR-NNN …] [--write] [--json] | --format <dir> --fields'); process.exit(2); }
  let fmt; try { fmt = loadFormat(dir); } catch (e) { console.error(e.message); process.exit(2); }
  if (args.includes('--fields')) {
    console.log(`TDR_FORMAT: ${fmt.name || path.basename(dir)}\nfrontmatter`);
    fmt.fields.forEach((f) => {
      console.log(`  ${f.key}: ${f.values ? Object.keys(f.values).join(' | ') : f.list ? 'one of the list' : '…'}${f.ask ? ' — ' + f.ask : ''}`);
      if (f.list) f.list.filter((x) => x.active !== false).forEach((x) => console.log(`    ${x.shown} (${x.code})`));
    });
    console.log('## Impact, one `###` per risk that applies\n' + Object.entries(fmt.risks).map(([k, t]) => `  ### ${k} (${t})`).join('\n'));
    process.exit(0);
  }
  const r = render(root, fmt, ids);
  if (r.unknown.length) { console.error(`${r.unknown.join(', ')}: no record in tdr/`); process.exit(2); }
  if (args.includes('--write')) {
    const base = path.resolve(root), out = path.resolve(base, fmt.output), rel = path.relative(base, out);
    if (!rel || rel.startsWith('..') || path.isAbsolute(rel)) { console.error(`output ${fmt.output} is not a folder inside the project`); process.exit(2); }
    fs.mkdirSync(out, { recursive: true });
    r.records.forEach((x) => { fs.writeFileSync(path.join(out, x.id + '.md'), x.block); x.written = path.join(rel, x.id + '.md').split(path.sep).join('/'); });
  }
  if (args.includes('--json')) console.log(JSON.stringify(r, null, 1));
  else {
    if (!args.includes('--write')) r.records.forEach((x) => console.log(x.block));
    console.log(`TDR_BLOCKS: ${r.records.length} record(s)`);
    r.records.forEach((x) => console.log(`  ${x.missing.length ? '✗' : '✓'} ${x.written || x.id} — ${x.word || MISSING}${x.missing.length ? ' — missing: ' + x.missing.join(', ') : ''}${x.notes.length ? ' — note: ' + x.notes.join(', ') : ''}`));
    if (r.components.length) { console.log('  tag per component'); r.components.forEach((c) => console.log(`    ${c.name}: ${c.status || MISSING} (${c.records.join(', ')})`)); }
  }
  process.exit(r.records.some((x) => x.missing.length) ? 1 : 0);
}
