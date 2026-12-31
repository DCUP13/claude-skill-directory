#!/usr/bin/env node
/**
 * ip-consulting · HTML 报告生成器
 *
 * 用法：node build-report.js <report-data.json> [输出.html]
 *
 * - 零依赖（Node 16+），输出单个自包含 HTML（内联 CSS/JS/SVG，离线可用、可打印为 PDF）
 * - 缺失的部分显示为"待完成"，可用于中途回顾
 * - 控制台输出质检提示：缺失字段、〔待确认〕残留、朋友圈加粗符号、主线故事字数
 */
'use strict';
const fs = require('fs');
const path = require('path');

// ---------------------------------------------------------------- 输入
const [, , inPath, outArg] = process.argv;
if (!inPath) {
  console.error('用法: node build-report.js <report-data.json> [输出.html]');
  process.exit(1);
}
let raw, data;
try {
  raw = fs.readFileSync(inPath, 'utf8').replace(/^﻿/, '');
  data = JSON.parse(raw);
} catch (e) {
  console.error('读取或解析 JSON 失败：' + e.message);
  process.exit(1);
}

const warnings = [];
const missing = [];

// ---------------------------------------------------------------- 工具
const esc = (s) =>
  String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

const has = (v) => {
  if (v === undefined || v === null) return false;
  if (typeof v === 'string') return v.trim() !== '';
  if (Array.isArray(v)) return v.some(has);
  if (typeof v === 'object') return Object.values(v).some(has);
  return true;
};

const arr = (v) => (Array.isArray(v) ? v.filter(has) : []);

/** 转义 + 高亮〔待确认〕 */
const mark = (s) => esc(s).replace(/〔待确认[^〕]*〕/g, (m) => `<mark class="tbc">${m}</mark>`);
/** 单段：换行转 <br> */
const inline = (s) => mark(String(s ?? '').trim()).replace(/\n/g, '<br>');
/** 多段：空行分段 */
const rich = (s) =>
  has(s)
    ? String(s)
        .trim()
        .split(/\n\s*\n/)
        .map((p) => `<p>${inline(p)}</p>`)
        .join('')
    : '';

const pending = (what) => `<div class="pending"><span>⏳</span>${esc(what)} · 待完成</div>`;
const val = (v) => (has(v) ? inline(v) : '<span class="na">待补</span>');
const kv = (label, v) => `<div class="kv"><dt>${esc(label)}</dt><dd>${val(v)}</dd></div>`;
const NUM = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧', '⑨', '⑩'];
const cjkLen = (s) => String(s ?? '').replace(/\s/g, '').length;

let uid = 0;
const nextId = (p) => `${p}${++uid}`;

// ---------------------------------------------------------------- 元信息
const meta = data.meta || {};
const client = meta.client || '案主';
const theme = ['ink', 'dawn', 'forest'].includes(meta.theme) ? meta.theme : 'ink';
const isFinal = meta.status === '已确认';

const parts = [
  { id: 'p1', no: '第一部分', title: '基本信息', key: 'basic', ok: has(data.basic) },
  { id: 'p2', no: '第二部分', title: '核心成交理由', key: 'reasons', ok: has(data.reasons) },
  { id: 'p3', no: '第三部分', title: '来时路 · 故事资产库', key: 'stories', ok: has(data.stories) || has(data.weapons) },
  { id: 'p4', no: '第四部分', title: '主线故事 · 朋友圈连载', key: 'mainStory', ok: has(data.mainStory) || has(data.moments) },
  { id: 'p5', no: '第五部分', title: '明理 · 未来篇', key: 'future', ok: has(data.future) },
  { id: 'p6', no: '第六部分', title: '诊断建议 · 升维破局', key: 'diagnosis', ok: has(data.diagnosis) },
];
parts.forEach((p) => !p.ok && missing.push(`${p.no}「${p.title}」`));

// ---------------------------------------------------------------- SVG：情绪曲线
function curveSvg(curve) {
  const pts = arr(curve).filter((p) => typeof p.score === 'number');
  if (pts.length < 2) return '';
  const id = nextId('g');
  const W = 640, H = 236, padX = 46, top = 26, bottom = 60;
  const ih = H - top - bottom;
  const clamp = (s) => Math.max(-5, Math.min(5, s));
  const x = (i) => padX + (i * (W - 2 * padX)) / (pts.length - 1);
  const y = (s) => top + ((5 - clamp(s)) / 10) * ih;
  const P = pts.map((p, i) => [x(i), y(p.score)]);

  let d = `M${P[0][0].toFixed(1)},${P[0][1].toFixed(1)}`;
  for (let i = 0; i < P.length - 1; i++) {
    const p0 = P[i - 1] || P[i], p1 = P[i], p2 = P[i + 1], p3 = P[i + 2] || p2;
    const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6];
    const c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
    d += ` C${c1[0].toFixed(1)},${c1[1].toFixed(1)} ${c2[0].toFixed(1)},${c2[1].toFixed(1)} ${p2[0].toFixed(1)},${p2[1].toFixed(1)}`;
  }
  const zero = y(0);
  const area = `${d} L${P[P.length - 1][0].toFixed(1)},${zero} L${P[0][0].toFixed(1)},${zero} Z`;

  const dots = pts
    .map((p, i) => {
      const cls = p.score >= 0 ? 'pos' : 'neg';
      const ty = p.score >= 0 ? P[i][1] - 11 : P[i][1] + 20;
      return `<g class="${cls}"><title>${esc(p.label)}（${p.score > 0 ? '+' : ''}${p.score}）</title>
        <circle cx="${P[i][0].toFixed(1)}" cy="${P[i][1].toFixed(1)}" r="6"/>
        <text class="sc" x="${P[i][0].toFixed(1)}" y="${ty.toFixed(1)}">${p.score > 0 ? '+' : ''}${p.score}</text>
        <text class="nn" x="${P[i][0].toFixed(1)}" y="${H - 8}">${NUM[i] || i + 1}</text></g>`;
    })
    .join('');

  const legend = pts
    .map((p, i) => `<li class="${p.score >= 0 ? 'pos' : 'neg'}"><b>${NUM[i] || i + 1}</b>${mark(p.label)}</li>`)
    .join('');

  return `<figure class="curve">
  <figcaption>情绪曲线 <small>案主自评 −5 ~ +5</small></figcaption>
  <svg viewBox="0 0 ${W} ${H}" role="img" aria-label="情绪曲线">
    <defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="var(--accent)" stop-opacity=".35"/>
      <stop offset="${((zero - top) / ih).toFixed(2)}" stop-color="var(--accent)" stop-opacity=".04"/>
      <stop offset="1" stop-color="var(--neg)" stop-opacity=".3"/></linearGradient></defs>
    <line class="axis" x1="${padX - 14}" x2="${W - padX + 14}" y1="${zero}" y2="${zero}"/>
    <text class="ax" x="8" y="${top + 4}">+5</text><text class="ax" x="14" y="${zero + 4}">0</text><text class="ax" x="10" y="${top + ih + 4}">−5</text>
    <path d="${area}" fill="url(#${id})" stroke="none"/>
    <path d="${d}" class="line"/>
    ${dots}
  </svg>
  <ol class="legend">${legend}</ol>
</figure>`;
}

// ---------------------------------------------------------------- SVG：三圈
function vennSvg(title, circles, intersection) {
  // circles: [{name, words:[]}] ×3
  const C = [
    { cx: 150, cy: 118, lx: 112, ly: 62 },
    { cx: 250, cy: 118, lx: 288, ly: 62 },
    { cx: 200, cy: 200, lx: 200, ly: 232 },
  ];
  const r = 92;
  const fit = (w) => {
    const s = String(w);
    return s.length > 7 ? s.slice(0, 6) + '…' : s;
  };
  const body = circles
    .map((c, i) => {
      const words = arr(c.words).slice(0, 3);
      const pos = C[i];
      const lines = words
        .map((w, k) => `<text class="vw" x="${pos.lx}" y="${pos.ly + 18 + k * 16}"><title>${esc(w)}</title>${esc(fit(w))}</text>`)
        .join('');
      return `<circle class="vc vc${i}" cx="${pos.cx}" cy="${pos.cy}" r="${r}"/>
        <text class="vn" x="${pos.lx}" y="${pos.ly}">${esc(c.name)}</text>${lines}`;
    })
    .join('');
  return `<figure class="venn">
  <figcaption>${esc(title)}</figcaption>
  <svg viewBox="40 10 320 300" role="img" aria-label="${esc(title)}">${body}
    <text class="vstar" x="200" y="152">★</text></svg>
  <div class="vx"><span>交集</span>${val(intersection)}</div>
</figure>`;
}

// ---------------------------------------------------------------- 各部分
function sectionHead(p, emoji) {
  return `<header class="part-head"><span class="part-no">${p.no}</span><h2>${emoji} ${esc(p.title)}</h2></header>`;
}

function partBasic() {
  const b = data.basic;
  if (!has(b)) return pending('基础信息梳理');
  const id = b.identity || {}, au = b.audience || {}, pr = b.product || {};
  const tags = arr(b.tags);
  return `<div class="grid3">
    <article class="card"><h3>👤 核心身份画像</h3><dl>
      ${kv('人设定位', id.positioning)}${kv('IP Slogan', id.slogan)}${kv('业务 / 领域', id.business)}${kv('沟通风格', id.style)}
    </dl></article>
    <article class="card"><h3>🎯 目标受众透视</h3><dl>
      ${kv('核心人群', au.crowd)}${kv('客户痛点', au.pain)}${kv('赚钱能力', au.spending)}${kv('决策关键点', au.decision)}
    </dl></article>
    <article class="card"><h3>🏰 产品与护城河</h3><dl>
      ${kv('核心优势', pr.advantage)}${kv('产品 / 服务', pr.offerings)}
    </dl></article>
  </div>
  <div class="tags-wrap"><h3>🏷️ 社交货币 · 黄金标签</h3>
    <div class="tags">${tags.length ? tags.map((t) => `<span class="tag">${mark(t)}</span>`).join('') : '<span class="na">待补</span>'}</div>
  </div>`;
}

function partReasons() {
  const rs = arr(data.reasons);
  if (!rs.length) return pending('成交理由定位');
  const medals = [['🥇', 'gold'], ['🥈', 'silver'], ['🥉', 'bronze']];
  return `<div class="grid3">${rs
    .slice(0, 3)
    .map(
      (r, i) => `<article class="card reason ${medals[i][1]}">
      <div class="medal">${medals[i][0]}</div>
      <div class="reason-no">理由${'一二三'[i]}</div>
      <h3>${mark(r.title)}</h3>
      <div class="logic"><span>底层逻辑</span>${rich(r.logic) || '<span class="na">待补</span>'}</div>
    </article>`
    )
    .join('')}</div>`;
}

function storyCard(s, n) {
  return `<article class="card story">
    <div class="story-head"><span class="story-no">故事 ${n}</span>${has(s.tag) ? `<span class="pill">【${mark(s.tag)}】</span>` : ''}</div>
    <h4>${mark(s.title || '（未命名）')}</h4>
    ${curveSvg(s.curve)}
    <div class="prose">${rich(s.body) || '<span class="na">正文待补</span>'}</div>
    ${has(s.quote) ? `<blockquote class="gold-quote">“${mark(s.quote)}”${has(s.quoteSource) ? `<cite>${esc(s.quoteSource)}</cite>` : ''}</blockquote>` : ''}
  </article>`;
}

function partStories() {
  const st = data.stories || {};
  if (!has(data.stories) && !has(data.weapons)) return pending('来时路故事挖掘');
  let n = 0;
  const mod = (cls, emoji, name, sub, list, skippedNote) => {
    const items = arr(list);
    let inner;
    if (items.length) inner = items.map((s) => storyCard(s, ++n)).join('');
    else if (skippedNote) inner = `<div class="skipped">🤍 ${skippedNote}</div>`;
    else inner = pending(name);
    return `<section class="module ${cls}"><h3 class="mod-title">${emoji} ${name}<small>${sub}</small></h3>${inner}</section>`;
  };
  const w = data.weapons || {};
  const views = arr(w.views), quotes = arr(w.quotes);
  const weapons = has(w)
    ? `<section class="module weapons"><h3 class="mod-title">💡 内容核武器<small>思想弹药</small></h3>
      <div class="grid2">
        <article class="card"><h4>反认知观点</h4><ol class="views">${views
          .map((v) => `<li>${has(v.topic) ? `<b>关于${mark(v.topic)}：</b>` : ''}${inline(v.view)}</li>`)
          .join('') || '<li class="na">待补</li>'}</ol></article>
        <article class="card"><h4>击穿人心的金句</h4><ol class="quotes">${quotes
          .map((q) => `<li>“${mark(q)}”</li>`)
          .join('') || '<li class="na">待补</li>'}</ol></article>
      </div></section>`
    : `<section class="module weapons"><h3 class="mod-title">💡 内容核武器</h3>${pending('反认知观点与金句')}</section>`;

  return (
    mod('hi', '🌟', '高光故事', '展示实力与专业壁垒', st.highlight) +
    mod('lo', '🌑', '低谷故事', '展示真实人性与敬畏因果', st.lowlight) +
    mod('in', '💖', '亲密故事', '展示温度与生活智慧', st.intimate, st.intimateSkipped ? '本人选择暂不公开亲密故事，我们尊重这份边界。' : '') +
    weapons
  );
}

function partMain() {
  const ms = data.mainStory || {};
  const moments = arr(data.moments);
  if (!has(ms) && !moments.length) return pending('主线故事打磨');
  let html = '';

  if (has(ms)) {
    const secs = arr(ms.sections);
    const total = secs.reduce((a, s) => a + cjkLen(s.body), 0);
    if (total && (total < 900 || total > 2400)) warnings.push(`主线故事正文约 ${total} 字，建议 900~2400 字`);
    const stepNo = ['目标有阻碍', '努力但挫败', '意外来转弯', '经验变王牌'];
    html += `<article class="card main-story">
      <div class="ms-top"><span class="pill">主线故事 · 3.0 爽文</span>${has(ms.role) ? `<span class="pill ghost">叙事角色：${mark(ms.role)}</span>` : ''}${total ? `<span class="count">全文约 ${total} 字</span>` : ''}</div>
      <h3 class="ms-title">${mark(ms.title || '（标题待定）')}</h3>
      ${secs
        .map(
          (s, i) => `<section class="ms-sec"><h4><span class="step">${NUM[i] || ''}</span>${mark(s.name)}${
            i < 4 && !String(s.name || '').includes(stepNo[i]) ? `<small>${stepNo[i]}</small>` : ''
          }</h4><div class="prose">${rich(s.body)}</div></section>`
        )
        .join('')}
      ${
        arr(ms.quotes).length
          ? `<div class="ms-quotes"><h4>✨ 金句参考 · 可用于其他场景</h4><ul>${arr(ms.quotes)
              .map((q) => `<li><span>“${mark(q.text)}”</span>${has(q.scene) ? `<em>${mark(q.scene)}</em>` : ''}</li>`)
              .join('')}</ul></div>`
          : ''
      }
    </article>`;
  } else html += pending('主线故事');

  if (moments.length) {
    const initial = esc(String(client).slice(0, 1));
    html += `<h3 class="sub-title">📱 朋友圈连载 · ${moments.length} 条</h3><div class="moments">${moments
      .map((m, i) => {
        if (/\*\*|__/.test(m.body || '')) warnings.push(`朋友圈第 ${i + 1} 条正文含加粗符号（** 或 __），需去除`);
        const tid = nextId('mt'), pid = nextId('mp');
        return `<article class="moment">
        <div class="m-head"><div class="avatar">${initial}</div><div><b>${esc(client)}</b><small>第 ${i + 1} 条 · ${esc(m.type || '')}</small></div>
          <button class="copy" data-copy="${tid}">复制正文</button></div>
        <div class="m-body">${mark(m.body || '')}</div>
        <textarea id="${tid}" hidden>${esc(m.body || '')}</textarea>
        ${has(m.interaction) ? `<div class="m-extra"><span>💬 互动引导</span>${inline(m.interaction)}</div>` : ''}
        ${
          has(m.imageZh) || has(m.imagePrompt)
            ? `<div class="m-extra img"><span>🖼️ 配图建议</span>${has(m.imageZh) ? `<p>${inline(m.imageZh)}</p>` : ''}${
                has(m.imagePrompt)
                  ? `<code>${esc(m.imagePrompt)}</code><textarea id="${pid}" hidden>${esc(m.imagePrompt)}</textarea><button class="copy small" data-copy="${pid}">复制 Prompt</button>`
                  : ''
              }</div>`
            : ''
        }
      </article>`;
      })
      .join('')}</div>`;
  } else html += pending('朋友圈连载');
  return html;
}

function partFuture() {
  const f = data.future;
  if (!has(f)) return pending('未来篇');
  const j = f.jinxishan || {}, s = f.sanquan || {};
  const grid = f.grid || {};
  const cells = arr(grid.cells);
  const order = [0, 1, 2, 3, null, 4, 5, 6, 7];
  const gridHtml = has(grid)
    ? `<div class="nine">${order
        .map((k) =>
          k === null
            ? `<div class="cell center"><span>三年核心目标</span>${val(grid.center)}</div>`
            : `<div class="cell"><span>${esc(cells[k]?.area || '')}</span>${cells[k] ? inline(cells[k].text) : '<i class="na">待补</i>'}</div>`
        )
        .join('')}</div>`
    : pending('三年梦想九宫格');

  return `<h3 class="sub-title">① 自我定位</h3>
  <div class="grid2">
    ${has(j) ? vennSvg('金喜善 · 生存土壤', [
      { name: '金 · 能赚钱', words: j.jin },
      { name: '喜 · 真喜欢', words: j.xi },
      { name: '善 · 最擅长', words: j.shan },
    ], j.intersection) : pending('金喜善')}
    ${has(s) ? vennSvg('责任 · 天赋 · 梦想 · 核心源动力', [
      { name: '责任', words: s.responsibility },
      { name: '天赋', words: s.talent },
      { name: '梦想', words: s.dream },
    ], s.intersection) : pending('三圈')}
  </div>

  <h3 class="sub-title">② IP 维度跃迁</h3>
  <div class="leap">
    <div class="leap-box red"><span>原定位 · 红海</span>${val(f.from)}</div>
    <div class="leap-arrow">➜<small>L1 → L3</small></div>
    <div class="leap-box blue"><span>升维定位 · 蓝海</span>${val(f.to)}</div>
  </div>
  ${has(f.socialValue) ? `<div class="card social"><b>🌍 社会价值</b>${rich(f.socialValue)}</div>` : ''}

  <h3 class="sub-title">③ 人生北极星</h3>
  <div class="star">
    <div class="star-item"><span>🌠 愿景</span>${val(f.vision)}</div>
    <div class="star-item"><span>🔥 使命</span>${val(f.mission)}</div>
    <div class="star-item"><span>🧭 价值观</span>${arr(f.values).length ? `<div class="tags">${arr(f.values).map((v) => `<span class="tag">${mark(v)}</span>`).join('')}</div>` : '<span class="na">待补</span>'}</div>
  </div>

  <h3 class="sub-title">④ 三年梦想九宫格</h3>
  ${gridHtml}

  <h3 class="sub-title">⑤ 终局画面</h3>
  ${has(f.endgame) ? `<blockquote class="museum"><span>🏛️ 生活博物馆</span>${rich(f.endgame)}</blockquote>` : pending('终局画面')}`;
}

function scale(options, chosen) {
  const c = String(chosen || '');
  return `<div class="scale">${options
    .map(([k, label]) => `<span class="${c && (c.includes(k) || c.includes(label)) ? 'on' : ''}"><b>${esc(k)}</b>${esc(label)}</span>`)
    .join('')}</div>`;
}

function partDiagnosis() {
  const d = data.diagnosis;
  if (!has(d)) return pending('多维诊断');
  const money = d.money || {}, form = d.form || {}, cul = d.culture || {}, ord = d.order || {}, rx = d.prescription || {};
  const path = arr(rx.path);
  const eco = data.ecosystem;
  return `<h3 class="sub-title">模块一 · 多维透视诊断</h3>
  <div class="grid3">
    <article class="card diag"><h4>💰 赚钱思维层级</h4>${scale([['L1', '生意人'], ['L2', '商人'], ['L3', '企业家']], money.level)}
      <div class="verdict"><span>判词</span>${rich(money.verdict) || '<span class="na">待补</span>'}</div></article>
    <article class="card diag"><h4>🏢 企业形态进化</h4>${scale([['产品型', '利润驱动'], ['服务型', '体验驱动'], ['文化型', '价值驱动']], form.type)}
      <div class="verdict"><span>判词</span>${rich(form.verdict) || '<span class="na">待补</span>'}</div></article>
    <article class="card diag"><h4>🧬 文化底色扫描</h4>${scale([['负向', '消耗'], ['摇摆', '路口'], ['正向', '建设']], cul.type)}
      <div class="verdict"><span>风险提示</span>${rich(cul.risk) || '<span class="na">待补</span>'}</div></article>
  </div>

  <h3 class="sub-title">模块二 · 组织序位</h3>
  <div class="grid2">
    <div class="card order ok"><span>✅ 当前优势层级</span>${val(ord.current)}</div>
    <div class="card order gap"><span>🧩 需补齐的序位</span>${val(ord.gap)}</div>
  </div>

  <h3 class="sub-title">模块三 · 升维破局处方</h3>
  <div class="grid2">
    <div class="card rx"><span>1 · 思维破局</span>${rich(rx.mindset) || '<span class="na">待补</span>'}</div>
    <div class="card rx"><span>2 · 机制破局</span>${rich(rx.mechanism) || '<span class="na">待补</span>'}</div>
  </div>
  <div class="card path"><span class="path-title">3 · 路径破局 · 行动指南</span>
    <ol class="timeline">${
      path.length
        ? path.map((p, i) => `<li><b>第${'一二三四五'[i] || i + 1}步 · ${mark(p.step)}</b>${rich(p.text)}</li>`).join('')
        : '<li class="na">待补</li>'
    }</ol></div>
  ${has(eco) ? `<aside class="eco"><span class="eco-tag">可选建议</span><h4>🤝 ${mark(eco.name || '合作生态')}</h4>${rich(eco.text)}</aside>` : ''}`;
}

function closing() {
  if (!has(data.closing)) return isFinal ? '' : `<section class="closing" id="closing">${pending('结语')}</section>`;
  return `<section class="closing" id="closing">
    <div class="closing-inner">
      <div class="closing-mark">“</div>
      <div class="closing-text">${rich(data.closing)}</div>
      <div class="sign">${has(meta.consultant) ? `—— ${esc(meta.consultant)}` : ''}${has(meta.date) ? `<br><small>${esc(meta.date)}</small>` : ''}</div>
    </div>
  </section>`;
}

// ---------------------------------------------------------------- 质检
const tbcCount = (raw.match(/〔待确认/g) || []).length;
if (tbcCount) {
  if (isFinal) warnings.push(`状态为「已确认」，但仍有 ${tbcCount} 处〔待确认〕，正式版不得残留`);
  else warnings.push(`有 ${tbcCount} 处〔待确认〕，报告中已黄色高亮`);
}
if (!has(data.motto)) missing.push('核心箴言 motto');
if (isFinal && missing.length) warnings.push('状态为「已确认」，但仍有部分未完成');

// ---------------------------------------------------------------- 组装
const emojis = ['📋', '💎', '🛤️', '📖', '🧭', '🩺'];
const builders = [partBasic, partReasons, partStories, partMain, partFuture, partDiagnosis];
const body = parts
  .map(
    (p, i) => `<section class="part" id="${p.id}">${sectionHead(p, emojis[i])}<div class="part-body">${builders[i]()}</div></section>`
  )
  .join('');

const progress = parts
  .map((p) => `<li class="${p.ok ? 'done' : ''}" title="${esc(p.no + ' ' + p.title)}"><span></span>${esc(p.title.split(' ')[0])}</li>`)
  .join('');

const nav = parts.map((p) => `<a href="#${p.id}">${esc(p.no.replace('第', '').replace('部分', ''))} · ${esc(p.title.split(' ')[0])}</a>`).join('');

const html = `<!DOCTYPE html>
<html lang="zh-CN" data-theme="${theme}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(client)} · IP强人设黄金定位报告</title>
<style>
:root{--serif:"Noto Serif SC","Source Han Serif SC","Songti SC","STSong","SimSun",serif;--sans:"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif;--radius:16px}
[data-theme=ink]{--bg:#f3f0e8;--paper:#fffdf8;--ink:#1e2330;--muted:#6d717c;--line:#e7e1d2;--accent:#b08a3e;--accent-soft:#f5ecd8;--deep:#1b2742;--hero1:#16213a;--hero2:#0b1222;--hero-ink:#f4ead3;--pos:#c99a3c;--neg:#4a6aa5}
[data-theme=dawn]{--bg:#fbf4ee;--paper:#fffdfb;--ink:#3a2a22;--muted:#86705f;--line:#f0e1d4;--accent:#c4673f;--accent-soft:#fbe8dc;--deep:#7a3e2b;--hero1:#f3cfb4;--hero2:#e3a983;--hero-ink:#3d1f12;--pos:#d08a3a;--neg:#8a6aa8}
[data-theme=forest]{--bg:#edf2ee;--paper:#fbfdfb;--ink:#1d2b24;--muted:#61736a;--line:#dbe6de;--accent:#3f7d5c;--accent-soft:#e1efe6;--deep:#1f3d30;--hero1:#1f3d30;--hero2:#10231a;--hero-ink:#e7f1e9;--pos:#b58a3a;--neg:#4f7096}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--sans);font-size:16px;line-height:1.85;-webkit-font-smoothing:antialiased}
h1,h2,h3,h4{font-family:var(--serif);line-height:1.4;margin:0}
p{margin:0 0 .8em}p:last-child{margin-bottom:0}
.na{color:var(--muted);opacity:.7;font-style:italic}
mark.tbc{background:#ffe9a8;color:#7a5600;border-radius:4px;padding:0 4px}
/* hero */
.hero{position:relative;overflow:hidden;background:radial-gradient(1200px 500px at 80% -10%,rgba(255,255,255,.12),transparent 60%),linear-gradient(160deg,var(--hero1),var(--hero2));color:var(--hero-ink);padding:88px 24px 72px;text-align:center}
.hero::after{content:"";position:absolute;inset:auto -10% -60% -10%;height:70%;background:radial-gradient(closest-side,rgba(255,255,255,.08),transparent);pointer-events:none}
.hero .eyebrow{letter-spacing:.5em;font-size:13px;opacity:.75}
.hero h1{font-size:clamp(30px,5vw,52px);margin:18px 0 6px;letter-spacing:.06em}
.hero h1 .crown{display:block;font-size:.8em;margin-bottom:6px}
.hero .sub{font-family:var(--serif);font-size:clamp(18px,2.4vw,24px);opacity:.92;letter-spacing:.2em}
.hero .motto{max-width:720px;margin:36px auto 0;font-family:var(--serif);font-size:clamp(18px,2.4vw,24px);line-height:1.7;padding:22px 28px;border-top:1px solid rgba(255,255,255,.25);border-bottom:1px solid rgba(255,255,255,.25)}
.hero .motto small{display:block;font-size:12px;letter-spacing:.4em;opacity:.65;margin-bottom:8px;font-family:var(--sans)}
.chips{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:28px}
.chips span{border:1px solid rgba(255,255,255,.3);border-radius:99px;padding:3px 14px;font-size:13px;opacity:.9}
.progress{display:flex;justify-content:center;gap:6px;list-style:none;padding:0;margin:30px auto 0;flex-wrap:wrap}
.progress li{font-size:12px;opacity:.55;display:flex;align-items:center;gap:6px;padding:0 6px}
.progress li span{width:9px;height:9px;border-radius:50%;border:1.5px solid currentColor}
.progress li.done{opacity:1}.progress li.done span{background:currentColor}
.draft{position:fixed;right:-46px;top:26px;transform:rotate(45deg);background:#d9534f;color:#fff;padding:4px 56px;font-size:12px;z-index:30;letter-spacing:.2em;box-shadow:0 2px 8px rgba(0,0,0,.2)}
/* nav */
nav.toc{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--paper) 88%,transparent);backdrop-filter:blur(10px);border-bottom:1px solid var(--line);display:flex;gap:4px;overflow-x:auto;padding:8px 16px;justify-content:center}
nav.toc a{white-space:nowrap;color:var(--muted);text-decoration:none;font-size:14px;padding:6px 12px;border-radius:99px;transition:.2s}
nav.toc a:hover,nav.toc a.active{background:var(--accent-soft);color:var(--deep)}
nav.toc button{margin-left:8px;border:1px solid var(--line);background:var(--paper);color:var(--muted);border-radius:99px;padding:4px 12px;font-size:13px;cursor:pointer}
main{max-width:1040px;margin:0 auto;padding:24px 20px 40px}
/* parts */
.part{margin:56px 0}
.part-head{display:flex;align-items:baseline;gap:14px;margin-bottom:22px;padding-bottom:14px;border-bottom:2px solid var(--line)}
.part-no{font-size:12px;letter-spacing:.3em;color:var(--paper);background:var(--deep);padding:3px 12px;border-radius:6px;white-space:nowrap}
.part-head h2{font-size:clamp(22px,3vw,30px);color:var(--deep)}
.card{background:var(--paper);border:1px solid var(--line);border-radius:var(--radius);padding:22px 24px;box-shadow:0 1px 2px rgba(0,0,0,.03),0 8px 24px -16px rgba(0,0,0,.18)}
.card h3{font-size:18px;margin-bottom:12px;color:var(--deep)}
.card h4{font-size:17px;margin-bottom:10px;color:var(--deep)}
.grid2,.grid3{display:grid;gap:18px}
.grid2{grid-template-columns:repeat(2,1fr)}.grid3{grid-template-columns:repeat(3,1fr)}
dl{margin:0}.kv{padding:8px 0;border-bottom:1px dashed var(--line)}.kv:last-child{border:0}
.kv dt{font-size:12px;color:var(--accent);letter-spacing:.15em;margin-bottom:2px}.kv dd{margin:0}
.tags-wrap{margin-top:22px;text-align:center}.tags-wrap h3{font-size:16px;color:var(--muted);margin-bottom:12px}
.tags{display:flex;flex-wrap:wrap;gap:10px;justify-content:center}
.tag{background:linear-gradient(135deg,var(--accent-soft),var(--paper));border:1px solid var(--accent);color:var(--deep);border-radius:99px;padding:6px 18px;font-weight:600;font-family:var(--serif)}
.pending{border:1.5px dashed var(--line);border-radius:var(--radius);padding:26px;text-align:center;color:var(--muted);background:repeating-linear-gradient(45deg,transparent,transparent 10px,rgba(0,0,0,.015) 10px,rgba(0,0,0,.015) 20px)}
.pending span{margin-right:8px}
.skipped{padding:18px;border-radius:12px;background:var(--accent-soft);color:var(--deep);text-align:center}
.sub-title{font-size:19px;color:var(--deep);margin:34px 0 14px}
/* reasons */
.reason{position:relative;padding-top:42px}
.reason .medal{position:absolute;top:8px;left:22px;font-size:28px;line-height:1}
.reason-no{font-size:12px;letter-spacing:.3em;color:var(--muted);position:absolute;top:16px;left:60px}
.reason h3{font-size:24px;margin:4px 0 14px}
.reason.gold{border-top:4px solid #d4a640}.reason.silver{border-top:4px solid #a9b1bd}.reason.bronze{border-top:4px solid #c08457}
.logic span{display:inline-block;font-size:12px;color:var(--accent);letter-spacing:.2em;margin-bottom:4px}
/* stories */
.module{margin-bottom:36px}
.mod-title{font-size:20px;margin-bottom:16px;color:var(--deep)}.mod-title small{font-family:var(--sans);font-size:13px;color:var(--muted);margin-left:12px;font-weight:400}
.story{margin-bottom:20px}
.module.hi .story{border-left:4px solid var(--pos)}.module.lo .story{border-left:4px solid var(--neg)}.module.in .story{border-left:4px solid #d77a8c}
.story-head{display:flex;gap:10px;align-items:center;margin-bottom:6px}
.story-no{font-size:12px;color:var(--muted);letter-spacing:.2em}
.pill{display:inline-block;background:var(--accent-soft);color:var(--deep);border-radius:99px;padding:2px 12px;font-size:13px;font-weight:600}
.pill.ghost{background:transparent;border:1px solid var(--line);color:var(--muted);font-weight:400}
.story h4{font-size:21px;margin-bottom:12px}
.prose{font-size:16px}
.gold-quote{margin:18px 0 0;padding:14px 20px;background:var(--accent-soft);border-radius:12px;font-family:var(--serif);font-size:18px;color:var(--deep);position:relative}
.gold-quote cite{display:block;font-size:12px;color:var(--muted);font-style:normal;margin-top:4px;font-family:var(--sans)}
.curve{margin:6px 0 16px;padding:12px 14px;background:linear-gradient(var(--paper),var(--bg));border:1px solid var(--line);border-radius:12px}
.curve figcaption{font-size:13px;color:var(--muted);letter-spacing:.1em}.curve figcaption small{margin-left:6px;opacity:.7}
.curve svg{width:100%;height:auto;display:block}
.curve .axis{stroke:var(--line);stroke-width:1.5;stroke-dasharray:4 4}
.curve .ax{font-size:11px;fill:var(--muted)}
.curve .line{fill:none;stroke:var(--deep);stroke-width:2.5;stroke-linecap:round}
.curve circle{stroke:var(--paper);stroke-width:2.5}.curve .pos circle{fill:var(--pos)}.curve .neg circle{fill:var(--neg)}
.curve .sc{font-size:12px;font-weight:700;text-anchor:middle}.curve .pos .sc{fill:var(--pos)}.curve .neg .sc{fill:var(--neg)}
.curve .nn{font-size:13px;text-anchor:middle;fill:var(--muted)}
.legend{list-style:none;padding:0;margin:6px 0 0;display:flex;flex-wrap:wrap;gap:4px 16px;font-size:13px;color:var(--muted)}
.legend b{margin-right:4px}.legend .pos b{color:var(--pos)}.legend .neg b{color:var(--neg)}
.views li,.quotes li{margin-bottom:10px}.quotes li{font-family:var(--serif);font-size:17px;color:var(--deep)}
/* main story */
.main-story{padding:34px 40px}
.ms-top{display:flex;gap:10px;flex-wrap:wrap;align-items:center}.ms-top .count{margin-left:auto;font-size:13px;color:var(--muted)}
.ms-title{font-size:clamp(24px,3.4vw,34px);text-align:center;margin:22px 0 26px;color:var(--deep)}
.ms-sec{margin-bottom:22px}
.ms-sec h4{font-size:16px;color:var(--accent);letter-spacing:.1em;margin-bottom:8px;display:flex;align-items:center;gap:8px}
.ms-sec h4 small{font-family:var(--sans);color:var(--muted);font-weight:400;font-size:12px}
.ms-sec .prose{font-size:17px;line-height:2}
.ms-quotes{margin-top:26px;padding-top:18px;border-top:1px solid var(--line)}
.ms-quotes ul{list-style:none;padding:0;margin:0}.ms-quotes li{padding:8px 0;border-bottom:1px dashed var(--line)}
.ms-quotes li span{font-family:var(--serif);font-size:17px;color:var(--deep)}.ms-quotes li em{display:block;font-style:normal;font-size:13px;color:var(--muted)}
/* moments */
.moments{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.moment{background:var(--paper);border:1px solid var(--line);border-radius:18px;padding:18px;display:flex;flex-direction:column;box-shadow:0 8px 24px -18px rgba(0,0,0,.3)}
.m-head{display:flex;align-items:center;gap:10px;margin-bottom:12px}
.m-head small{display:block;color:var(--muted);font-size:12px}
.avatar{width:40px;height:40px;border-radius:8px;background:var(--deep);color:var(--paper);display:grid;place-items:center;font-family:var(--serif);font-size:18px;flex:none}
.copy{margin-left:auto;border:0;background:var(--accent);color:#fff;border-radius:99px;padding:5px 14px;font-size:13px;cursor:pointer;white-space:nowrap}
.copy.small{margin:8px 0 0;padding:3px 12px;font-size:12px;background:var(--deep)}
.copy.ok{background:#3c9a5f}
.m-body{white-space:pre-wrap;font-size:15px;line-height:1.8;flex:1}
.m-extra{margin-top:12px;padding:10px 12px;background:var(--bg);border-radius:10px;font-size:14px}
.m-extra>span{display:block;font-size:12px;color:var(--accent);margin-bottom:4px;letter-spacing:.1em}
.m-extra code{display:block;font-size:12px;color:var(--muted);word-break:break-word;font-family:Consolas,Menlo,monospace;margin-top:6px}
/* future */
.venn{margin:0;background:var(--paper);border:1px solid var(--line);border-radius:var(--radius);padding:16px 18px}
.venn figcaption{font-family:var(--serif);font-weight:700;color:var(--deep);text-align:center}
.venn svg{width:100%;max-width:360px;display:block;margin:0 auto}
.vc{mix-blend-mode:multiply;stroke-width:1.5}
.vc0{fill:rgba(212,166,64,.28);stroke:rgba(212,166,64,.8)}.vc1{fill:rgba(215,122,140,.24);stroke:rgba(215,122,140,.8)}.vc2{fill:rgba(74,106,165,.22);stroke:rgba(74,106,165,.8)}
.vn{font-size:14px;font-weight:700;text-anchor:middle;fill:var(--deep)}
.vw{font-size:12px;text-anchor:middle;fill:var(--ink)}
.vstar{font-size:22px;text-anchor:middle;fill:var(--accent)}
.vx{margin-top:6px;padding:10px 14px;background:var(--accent-soft);border-radius:10px;text-align:center;font-family:var(--serif);color:var(--deep)}
.vx span{display:block;font-size:12px;letter-spacing:.3em;color:var(--accent);font-family:var(--sans)}
.leap{display:grid;grid-template-columns:1fr auto 1fr;gap:14px;align-items:stretch}
.leap-box{border-radius:var(--radius);padding:20px 22px;font-family:var(--serif);font-size:18px}
.leap-box span{display:block;font-family:var(--sans);font-size:12px;letter-spacing:.2em;margin-bottom:6px}
.leap-box.red{background:#fbe9e6;color:#7d2e22;border:1px solid #f1c7bf}
.leap-box.blue{background:#e5eefb;color:#1f3d70;border:1px solid #bdd0ef;box-shadow:0 10px 30px -18px #1f3d70}
.leap-arrow{display:grid;place-items:center;font-size:30px;color:var(--accent)}.leap-arrow small{font-size:12px;color:var(--muted)}
.social{margin-top:16px}.social b{display:block;margin-bottom:6px;color:var(--deep)}
.star{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.star-item{background:linear-gradient(160deg,var(--deep),color-mix(in srgb,var(--deep) 70%,#000));color:#f6efdf;border-radius:var(--radius);padding:20px;font-family:var(--serif);font-size:17px}
.star-item>span{display:block;font-family:var(--sans);font-size:13px;letter-spacing:.2em;opacity:.8;margin-bottom:8px}
.star-item .tag{background:rgba(255,255,255,.12);color:#f6efdf;border-color:rgba(255,255,255,.35);font-size:14px;padding:4px 12px}
.star-item .tags{justify-content:flex-start}
.nine{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.cell{background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:14px;min-height:110px;font-size:14px}
.cell span{display:block;font-size:12px;color:var(--accent);letter-spacing:.2em;margin-bottom:4px;font-weight:700}
.cell.center{background:var(--deep);color:#f6efdf;font-family:var(--serif);font-size:17px;display:flex;flex-direction:column;justify-content:center;text-align:center}
.cell.center span{color:var(--accent-soft)}
.museum{margin:0;padding:26px 30px;background:var(--paper);border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:var(--radius);font-family:var(--serif);font-size:18px}
.museum>span{display:block;font-family:var(--sans);font-size:13px;color:var(--accent);letter-spacing:.2em;margin-bottom:8px}
/* diagnosis */
.scale{display:flex;border-radius:10px;overflow:hidden;border:1px solid var(--line);margin-bottom:14px}
.scale span{flex:1;text-align:center;padding:8px 4px;font-size:12px;color:var(--muted);background:var(--bg)}
.scale span b{display:block;font-size:15px;font-family:var(--serif)}
.scale span.on{background:var(--deep);color:#f6efdf}
.verdict span,.order>span,.rx>span{display:block;font-size:12px;color:var(--accent);letter-spacing:.2em;margin-bottom:4px}
.order{font-family:var(--serif);font-size:17px}.order.gap{border-style:dashed}
.path{margin-top:18px}.path-title{display:block;font-size:12px;color:var(--accent);letter-spacing:.2em;margin-bottom:10px}
.timeline{list-style:none;margin:0;padding:0 0 0 22px;border-left:2px solid var(--accent-soft)}
.timeline li{position:relative;padding:0 0 18px 10px}.timeline li:last-child{padding-bottom:0}
.timeline li::before{content:"";position:absolute;left:-30px;top:6px;width:14px;height:14px;border-radius:50%;background:var(--accent);box-shadow:0 0 0 4px var(--accent-soft)}
.timeline b{display:block;font-family:var(--serif);color:var(--deep);font-size:17px}
.eco{margin-top:22px;padding:20px 24px;border-radius:var(--radius);border:1.5px dashed var(--accent);background:color-mix(in srgb,var(--accent-soft) 50%,var(--paper));position:relative}
.eco-tag{position:absolute;top:-11px;left:20px;background:var(--accent);color:#fff;font-size:12px;padding:1px 10px;border-radius:99px}
/* closing */
.closing{background:linear-gradient(160deg,var(--hero1),var(--hero2));color:var(--hero-ink);padding:80px 24px;margin-top:40px}
.closing-inner{max-width:720px;margin:0 auto;text-align:center;position:relative}
.closing-mark{font-family:var(--serif);font-size:96px;line-height:.6;opacity:.35}
.closing-text{font-family:var(--serif);font-size:clamp(18px,2.4vw,23px);line-height:2}
.sign{margin-top:26px;opacity:.8;font-family:var(--serif)}
.closing .pending{color:var(--hero-ink);border-color:rgba(255,255,255,.3);background:none}
footer{text-align:center;font-size:12px;color:var(--muted);padding:24px}
@media (max-width:820px){.grid3,.moments,.star{grid-template-columns:1fr}.grid2{grid-template-columns:1fr}.leap{grid-template-columns:1fr}.leap-arrow{transform:rotate(90deg)}.main-story{padding:24px 20px}.nine{gap:6px}.cell{min-height:90px;padding:10px;font-size:13px}nav.toc{justify-content:flex-start}}
@media print{
  @page{size:A4;margin:12mm}
  *{-webkit-print-color-adjust:exact;print-color-adjust:exact}
  body{background:#fff;font-size:13px}
  nav.toc,.copy,.draft{display:none!important}
  .part{margin:28px 0}.hero{padding:56px 20px 44px}
  .card,.moment,.venn,.cell,.story,.leap,.star-item,.museum,.eco,figure{break-inside:avoid}
  .part-head{break-after:avoid}
  .moments{grid-template-columns:1fr}
}
</style>
</head>
<body>
${isFinal ? '' : `<div class="draft">${esc(meta.status || '草稿')}</div>`}
<header class="hero">
  <div class="eyebrow">IP · PERSONA · POSITIONING</div>
  <h1><span class="crown">👑</span>${esc(client)}</h1>
  <div class="sub">明理IP强人设 · 黄金定位报告</div>
  <div class="motto"><small>核心箴言</small>${has(data.motto) ? inline(data.motto) : '<span class="na">待提炼</span>'}</div>
  <div class="chips">
    ${has(meta.date) ? `<span>📅 ${esc(meta.date)}</span>` : ''}
    <span>📌 ${esc(meta.version || '草稿')}</span>
    <span>${isFinal ? '✅' : '🟡'} ${esc(meta.status || '进行中')}</span>
    ${has(meta.consultant) ? `<span>🖋️ ${esc(meta.consultant)}</span>` : ''}
  </div>
  <ul class="progress">${progress}</ul>
</header>
<nav class="toc">${nav}${has(data.closing) ? '<a href="#closing">结语</a>' : ''}<button onclick="window.print()">打印 / 导出PDF</button></nav>
<main>${body}</main>
${closing()}
<footer>本报告基于 ${esc(client)} 本人讲述并确认的真实经历整理 · 仅供本人使用，未经同意请勿外传</footer>
<script>
document.addEventListener('click',function(e){
  var b=e.target.closest('.copy');if(!b)return;
  var t=document.getElementById(b.dataset.copy);if(!t)return;
  var text=t.value,old=b.textContent;
  function done(){b.textContent='已复制 ✓';b.classList.add('ok');setTimeout(function(){b.textContent=old;b.classList.remove('ok')},1600)}
  if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(text).then(done,fallback)}else fallback();
  function fallback(){var ta=document.createElement('textarea');ta.value=text;ta.style.position='fixed';ta.style.opacity='0';document.body.appendChild(ta);ta.select();try{document.execCommand('copy');done()}catch(err){alert('复制失败，请手动选择文字复制')}document.body.removeChild(ta)}
});
(function(){
  if(!('IntersectionObserver' in window))return;
  var links={};document.querySelectorAll('nav.toc a').forEach(function(a){links[a.getAttribute('href').slice(1)]=a});
  var io=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){for(var k in links)links[k].classList.remove('active');var l=links[en.target.id];if(l)l.classList.add('active')}})},{rootMargin:'-40% 0px -55% 0px'});
  document.querySelectorAll('.part,.closing').forEach(function(s){io.observe(s)});
})();
</script>
</body>
</html>`;

// ---------------------------------------------------------------- 输出
const outPath =
  outArg || path.join(path.dirname(path.resolve(inPath)), `${String(client).replace(/[\\/:*?"<>|]/g, '_')}-IP黄金定位报告.html`);
fs.mkdirSync(path.dirname(path.resolve(outPath)), { recursive: true });
fs.writeFileSync(outPath, html, 'utf8');

console.log(`✅ 报告已生成：${path.resolve(outPath)}`);
console.log(`   状态：${meta.status || '进行中'} · 版本：${meta.version || '草稿'} · 已完成 ${parts.filter((p) => p.ok).length}/6 部分`);
if (missing.length) console.log(`⏳ 待完成：${missing.join('、')}`);
warnings.forEach((w) => console.log(`⚠️  ${w}`));
