#!/usr/bin/env node
'use strict';
// Search the bundled catalogs, resolve production packs and presets, check a hand-picked
// selection for redundancy, and estimate generation seconds/cost. Never generates media.
const fs = require('fs'), path = require('path');

const USAGE = [
  '검색:   --source master|v2|prd|creator|applied|all [--mode I2V] [--axis contact] [--tier A] [--query 텍스트] [--id ID] [--limit 20] [--compact]',
  '팩:     --list-packs | --pack narrative [--estimate --repeats 3 --models 2 --price-per-second 0.12 --budget 300] [--compact]',
  '프리셋: --list-presets | --preset "첫 비교 12개"',
  '점검:   --check-ids MASTER:V-T001,EV2:T2V-20,...'
].join('\n');
const FLAGS = new Set(['compact', 'estimate', 'list-packs', 'list-presets']);
const VALUED = new Set(['source', 'mode', 'axis', 'tier', 'query', 'id', 'limit', 'pack', 'preset', 'repeats', 'models', 'price-per-second', 'budget', 'check-ids']);
const DEFAULT_SECONDS = 10;

function parse(argv) {
  const o = {};
  for (let i = 0; i < argv.length; i++) {
    const key = argv[i].replace(/^--/, '');
    if (!argv[i].startsWith('--')) throw Error(`알 수 없는 인자: ${argv[i]}\n${USAGE}`);
    if (FLAGS.has(key)) { o[key] = true; continue; }
    if (!VALUED.has(key) || argv[i + 1] === undefined || argv[i + 1].startsWith('--')) throw Error(`옵션 오류: --${key}\n${USAGE}`);
    o[key] = argv[++i];
  }
  return o;
}

const ref = name => JSON.parse(fs.readFileSync(path.join(__dirname, '../references', name), 'utf8'));
// Read the published bilingual recipes directly so search and documentation stay in sync.
function creatorRows() {
  const file = 'Creator-Video-Tests-22-EN-KR.md';
  const document = fs.readFileSync(path.join(__dirname, '../references', file), 'utf8');
  const tiers = { '진단': 'A', '제작': 'B', '스트레스': 'C' };
  const axes = ['motion', 'audio', 'text', 'acting', 'instruction', 'camera', 'physics', 'reference',
    'motion', 'continuity', 'edit_fidelity', 'continuity', 'continuity', 'acting', 'visual', 'physics',
    'instruction', 'camera', 'camera', 'temporal', 'reference', 'camera'];
  return document.split(/^## /m).slice(1).map(section => {
    const [heading, metadata] = section.trim().split(/\n\s*\n/, 2);
    const [id, ...title] = heading.split(' ');
    const [mode, tier, aspect_ratio, duration] = metadata.split(' / ');
    return { ns: 'CREATOR', id, r: { title: title.join(' '), mode: mode.split(' ')[0],
      input_mode: mode, tier: tiers[tier], aspect_ratio, duration_seconds: parseInt(duration, 10),
      primary_axis: axes[Number(id) - 1], clip_count: id === '19' ? 2 : 1,
      status: 'designed_not_executed', source_body: section.trim() } };
  });
}
let cache = null;
function load() {
  if (cache) return cache;
  const master = ref('catalog-master-200.json'), v2 = ref('catalog-v2-170.json'), prd = ref('catalog-production-gap.json');
  const applied = ref('applied-observations.json'), pack = ref('production-pack.json');
  const rows = {
    creator: creatorRows(),
    master: master.cases.map(r => ({ ns: 'MASTER', id: r.case_id, r })),
    v2: v2.cases.map(r => ({ ns: 'EV2', id: r.test_id, r })),
    prd: prd.cases.map(r => ({ ns: 'PRD', id: r.case_id, r })),
    applied: applied.records.map(r => ({ ns: 'APPLIED', id: r.run_key, r: { ...r, mode_inferred: r.mode ?? inferMode(r.input) } }))
  };
  const index = new Map();
  for (const key of ['master', 'v2', 'prd', 'creator']) for (const row of rows[key]) index.set(`${row.ns}:${row.id}`, row);
  return (cache = { master, rows, index, pack });
}

function inferMode(input = {}) {
  if (input.reference_images) return 'R2V';
  if (input.start_image) return 'I2V';
  return 'T2V';
}

// MASTER purpose tags -> scoring axes of summarize_eval.py (same table as capability-map.md).
const TAG_TO_AXIS = { BIND: ['instruction'], ORDER: ['instruction'], MORPH: ['instruction'], CONTACT: ['contact'], ACT: ['acting'],
  CAMERA: ['camera'], SPACE: ['camera'], MOTION: ['motion'], PHYS: ['physics'], ID: ['temporal'], CROWD: ['temporal'],
  JOIN: ['continuity'], CUT: ['continuity'], REF: ['reference'], TEXT: ['text'], AUDIO: ['audio', 'sync'], EDIT: ['edit_fidelity'] };

function axesOf(row) {
  const r = row.r;
  const raw = [r.primary_axis, ...(r.secondary_axes || []), ...(r.tags || [])].filter(Boolean).map(x => String(x).toUpperCase());
  return [...new Set([...raw, ...raw.flatMap(x => TAG_TO_AXIS[x] || []).map(x => x.toUpperCase())])];
}

function seconds(row) {
  const s = row.r.duration_seconds;
  return { seconds: typeof s === 'number' ? s : DEFAULT_SECONDS, assumed: typeof s !== 'number', clips: row.r.clip_count || 1 };
}

function compact(row) {
  const r = row.r, s = seconds(row);
  return { id: `${row.ns}:${row.id}`, mode: r.mode ?? r.mode_inferred ?? null, tier: r.tier ?? null,
           axis: r.primary_axis ?? null, title: r.title ?? r.case_id ?? null,
           duration_s: row.ns === 'APPLIED' ? (r.input?.duration ?? null) : s.seconds,
           duration_assumed: row.ns === 'APPLIED' ? undefined : s.assumed, clips: row.ns === 'APPLIED' ? undefined : s.clips };
}

function resolve(id) {
  const { index } = load();
  if (index.has(id)) return index.get(id);
  const bare = [...index.values()].filter(row => row.id === id);
  if (bare.length === 1) return bare[0];
  throw Error(bare.length ? `ID가 여러 카탈로그에 있음: ${id} (MASTER:/EV2:/PRD: 접두어 사용)` : `ID 없음: ${id}`);
}

function positive(value, name, { integer = true, max = Infinity } = {}) {
  const n = Number(value);
  if (!Number.isFinite(n) || n <= 0 || n > max || (integer && !Number.isInteger(n))) throw Error(`${name}은 양수${integer ? ' 정수' : ''}여야 합니다`);
  return n;
}

function estimate(rows, o, defaultRepeats) {
  const repeats = o.repeats ? positive(o.repeats, 'repeats', { max: 50 }) : defaultRepeats;
  const models = o.models ? positive(o.models, 'models', { max: 50 }) : 1;
  const price = o['price-per-second'] !== undefined ? positive(o['price-per-second'], 'price-per-second', { integer: false }) : null;
  let perRepeat = 0, generations = 0;
  const assumed = [];
  for (const row of rows) {
    const s = seconds(row);
    perRepeat += s.seconds * s.clips;
    generations += s.clips;
    if (s.assumed) assumed.push(`${row.ns}:${row.id}`);
  }
  const totalSeconds = perRepeat * repeats * models;
  const money = x => price === null ? null : Math.round(x * price * 100) / 100;
  const out = { tests: rows.length, repeats, models, generations: generations * repeats * models,
           generated_seconds: totalSeconds, price_per_second: price, estimated_cost: money(totalSeconds),
           pilot: { repeats: 1, generations: generations * models, generated_seconds: perRepeat * models, estimated_cost: money(perRepeat * models) },
           duration_assumed_10s: assumed,
           note: '추정치다. 재시도·거절·업스케일·참조 이미지 생성 비용은 포함하지 않는다. 단가는 사용자가 확인한 값만 넣는다.' };
  if (o.budget !== undefined) {
    if (price === null) throw Error('--budget에는 --price-per-second가 필요합니다');
    const budget = positive(o.budget, 'budget', { integer: false });
    const usable = budget * 0.85;
    out.budget = { total: budget, reserve_15pct: Math.round(budget * 0.15 * 100) / 100, available_after_reserve: Math.round(usable * 100) / 100,
                   within_budget: out.estimated_cost <= usable,
                   max_repeats_within_budget: Math.floor(usable / (perRepeat * models * price) + 1e-9),
                   rule: '예비 15%를 남긴다(cost-yield.md). 반복이 1 미만이면 항목 수나 모델 수를 줄인다.' };
  }
  return out;
}

function checkIds(ids) {
  const { pack } = load();
  const out = { checked: ids.length, missing: [], cluster_collisions: [], low_value: [], conflicts: [] };
  for (const id of ids) { try { resolve(id); } catch (e) { out.missing.push(id); } }
  const full = ids.map(id => { try { const r = resolve(id); return `${r.ns}:${r.id}`; } catch (e) { return id; } });
  for (const c of pack.redundancy_clusters) {
    const hit = full.filter(id => c.members.includes(id));
    if (hit.length > 1) out.cluster_collisions.push({ cluster: c.id, name: c.name, ids: hit, representative: c.representative });
  }
  for (const x of pack.low_value) if (full.includes(x.id)) out.low_value.push(x);
  for (const x of pack.conflicts) if (full.includes(x.id)) out.conflicts.push(x);
  out.ok = !out.missing.length && !out.cluster_collisions.length;
  return out;
}

function main() {
  const o = parse(process.argv.slice(2));
  const data = load();
  const limit = o.limit ? positive(o.limit, 'limit', { max: 500 }) : 20;
  let result;
  if (o['list-packs']) {
    result = { pack_version: data.pack.version, tracks: data.pack.tracks.map(t => ({ id: t.id, name: t.name, items: t.items.length, use_when: t.use_when })) };
  } else if (o['list-presets']) {
    result = { source: 'MASTER', presets: Object.fromEntries(Object.entries(data.master.presets).map(([k, v]) => [k, v.length])) };
  } else if (o['check-ids']) {
    result = checkIds(o['check-ids'].split(',').map(x => x.trim()).filter(Boolean));
  } else if (o.pack || o.preset) {
    let ids, meta;
    if (o.pack) {
      const track = data.pack.tracks.find(t => t.id === o.pack);
      if (!track) throw Error(`팩 없음: ${o.pack} (사용 가능: ${data.pack.tracks.map(t => t.id).join(', ')})`);
      ids = track.items.map(i => i.id);
      meta = { pack: track.id, name: track.name, pack_version: data.pack.version, use_when: track.use_when, why: Object.fromEntries(track.items.map(i => [i.id, i.why])) };
    } else {
      const list = data.master.presets[o.preset];
      if (!list) throw Error(`프리셋 없음: ${o.preset} (사용 가능: ${Object.keys(data.master.presets).join(', ')})`);
      ids = list.map(id => `MASTER:${id}`);
      meta = { preset: o.preset };
    }
    const rows = ids.map(resolve);
    result = { ...meta, count: rows.length, records: o.compact ? rows.map(compact) : rows.map(row => ({ id: `${row.ns}:${row.id}`, ...row.r })) };
    if (o.estimate) result.estimate = estimate(rows, o, data.pack.default_repeats);
    result.redundancy_check = checkIds(ids);
  } else {
    const sources = o.source === 'all' ? ['master', 'v2', 'prd', 'creator'] : [o.source || 'master'];
    if (sources.some(s => !data.rows[s])) throw Error('source는 master/v2/prd/creator/applied/all');
    const q = o.query?.toLowerCase(), axis = o.axis?.toUpperCase(), mode = o.mode?.toUpperCase(), tier = o.tier?.toUpperCase();
    const matches = sources.flatMap(s => data.rows[s]).filter(row => {
      const r = row.r;
      const m = String(r.mode ?? r.mode_inferred ?? '').toUpperCase();
      if (mode && m !== mode) return false;
      if (tier && String(r.tier ?? '').toUpperCase() !== tier) return false;
      if (axis && !axesOf(row).includes(axis)) return false;
      if (o.id && ![row.id, `${row.ns}:${row.id}`, r.case_id, r.test_id].includes(o.id)) return false;
      if (q && !JSON.stringify(r).toLowerCase().includes(q)) return false;
      return true;
    });
    result = { source: o.source || 'master', matched: matches.length, returned: Math.min(limit, matches.length),
               records: matches.slice(0, limit).map(row => o.compact ? compact(row) : { id: `${row.ns}:${row.id}`, ...row.r }) };
    if (axis && sources.includes('v2')) result.note = 'EV2 원문에는 축 필드가 없어 --axis 검색에서 제외된다.';
  }
  console.log(JSON.stringify(result, null, 2));
}

try { main(); } catch (e) { console.error(e.message); process.exitCode = 1; }
