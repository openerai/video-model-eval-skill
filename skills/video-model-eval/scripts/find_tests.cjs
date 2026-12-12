#!/usr/bin/env node
'use strict';
// Search the bundled catalogs, resolve production packs and presets, check a hand-picked
// selection for redundancy, and estimate generation seconds/cost. Never generates media.
const fs = require('fs'), path = require('path');

const USAGE = [
  '검색:   --source master|v2|prd|creator|field|applied|all [--mode I2V] [--axis contact] [--tier A] [--query 텍스트] [--id ID] [--limit 20] [--compact]',
  '팩:     --list-packs | --pack narrative [--estimate --repeats 3 --models 2 --price-per-second 0.12 --budget 300] [--compact]',
  '부분집합: --pack narrative --capabilities t2v,i2v,r2v,multishot [--max-refs 2] [--compact] [--estimate]',
  '프리셋: --list-presets | --preset "첫 비교 12개"',
  '점검:   --check-ids MASTER:V-T001,EV2:T2V-20,...'
].join('\n');
if (require.main === module && process.argv.length === 3 && ['--help', '-h'].includes(process.argv[2])) {
  console.log(USAGE);
  process.exit(0);
}
const FLAGS = new Set(['compact', 'estimate', 'list-packs', 'list-presets']);
const VALUED = new Set(['source', 'mode', 'axis', 'tier', 'query', 'id', 'limit', 'pack', 'preset', 'repeats', 'models', 'price-per-second', 'budget', 'check-ids', 'capabilities', 'max-refs']);
const DEFAULT_SECONDS = 10;
const DESIGN_SOURCES = ['master', 'v2', 'prd', 'creator', 'field'];

function parse(argv) {
  const o = {};
  for (let i = 0; i < argv.length; i++) {
    const key = argv[i].replace(/^--/, '');
    if (!argv[i].startsWith('--')) throw Error(`알 수 없는 인자: ${argv[i]}\n${USAGE}`);
    if (FLAGS.has(key)) { o[key] = true; continue; }
    if (!VALUED.has(key) || argv[i + 1] === undefined || argv[i + 1].startsWith('--')) throw Error(`옵션 오류: --${key}\n${USAGE}`);
    o[key] = argv[++i];
  }
  if (o['max-refs'] !== undefined && o.capabilities === undefined) throw Error('--max-refs에는 --capabilities가 필요합니다');
  if (o.capabilities !== undefined) {
    if (!o.pack || ['preset', 'list-packs', 'list-presets', 'check-ids', 'source', 'query', 'id', 'mode', 'tier', 'axis', 'limit'].some(k => k in o))
      throw Error('--capabilities는 --pack으로 선택한 팩에만 사용할 수 있습니다');
    if (!o.estimate && ['budget', 'price-per-second', 'repeats', 'models'].some(k => k in o)) throw Error('예산·반복 계산에는 --estimate가 필요합니다');
  }
  return o;
}

const ref = name => JSON.parse(fs.readFileSync(path.join(__dirname, '../references', name), 'utf8'));
// Read the published bilingual recipes directly so search and documentation stay in sync.
function creatorRows() {
  const file = 'Creator-Video-Tests-22-EN-KR.md';
  const document = fs.readFileSync(path.join(__dirname, '../references', file), 'utf8').replace(/\r\n?/g, '\n');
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
    field: ref('field-probes.json').cases.map(r => ({ ns: 'FIELD', id: r.case_id, r })),
    applied: applied.records.map(r => ({ ns: 'APPLIED', id: r.run_key, r: { ...r, mode_inferred: r.historical_mode ?? r.mode ?? inferMode(r.input) } }))
  };
  const index = new Map();
  for (const key of DESIGN_SOURCES) for (const row of rows[key]) index.set(`${row.ns}:${row.id}`, row);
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
  const aliases = row.ns === 'MASTER' ? [] : Object.entries(TAG_TO_AXIS)
    .filter(([, names]) => names.some(name => raw.includes(name.toUpperCase())))
    .map(([tag]) => tag);
  return [...new Set([...raw, ...aliases, ...raw.flatMap(x => TAG_TO_AXIS[x] || []).map(x => x.toUpperCase())])];
}

function seconds(row) {
  const s = row.planning_seconds ?? row.r.duration_seconds;
  return { seconds: typeof s === 'number' ? s : DEFAULT_SECONDS, assumed: typeof s !== 'number', clips: row.r.clip_count || 1 };
}

function compact(row) {
  const r = row.r, s = seconds(row);
  return { id: `${row.ns}:${row.id}`, mode: r.mode_inferred ?? r.mode ?? null, tier: r.tier ?? null,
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

// Only the caller supplies evidence of availability. Do not look up a model by name.
const CAPABILITY = {
  text_to_video: 't2v', image_as_first_frame: 'i2v', reference_images: 'r2v',
  video_editing: 'edit', video_extension: 'extend', first_and_last_frame: 'first_last',
  motion_reference: 'motion_ref', camera_reference: 'camera_ref', native_multishot: 'multishot',
  native_speech_audio: 'speech', native_action_audio: 'sfx', native_music_audio: 'music',
  target_region_binding: 'region', camera_reshoot: 'reshoot', lip_sync: 'lip_sync',
  dubbing: 'dubbing', outpaint: 'outpaint'
};

// EV2 has no structured capabilities. Audit only the IDs in the fixed tracks.
// Every new EV2 pack member must be classified before it can enter a subset.
const EV2_PACK = {
  'T2V-20': ['t2v'], 'T2V-23': ['t2v'], 'T2V-24': ['t2v', 'music'],
  'T2V-33': ['t2v'], 'T2V-34': ['t2v'], 'T2V-45': ['t2v'], 'T2V-46': ['t2v'],
  'T2V-57': ['t2v'], 'T2V-67': ['t2v'], 'T2V-68': ['t2v'],
  'I2V-01': ['i2v'], 'I2V-06': ['i2v', 'speech'], 'I2V-10': ['i2v'],
  'I2V-26': ['i2v'], 'I2V-29': ['i2v'], 'R2V-08': ['r2v'], 'R2V-29': ['motion_ref'],
  'V2V-01': ['edit'], 'V2V-05': ['edit'], 'V2V-10': ['edit'], 'V2V-14': ['edit'],
  'V2V-16': ['edit', 'dubbing', 'lip_sync'], 'V2V-20': ['edit', 'lip_sync'],
  'V2V-24': ['edit', 'outpaint'], 'V2V-26': ['extend'], 'V2V-30': ['edit']
};
const EXTRA = {
  'MASTER:V-X003': ['t2v', 'sfx'], 'MASTER:V-X018': ['t2v'],
  'MASTER:V-X019': ['t2v'], 'MASTER:V-X020': ['t2v'], 'PRD:PRD-18': ['t2v']
};
const IMAGE_REFS = { 'EV2:R2V-08': 4, 'PRD:PRD-16': 1 };
// Preserve legacy pack estimates. A filtered plan can use lengths explicit in the source text.
const EV2_SECONDS = {
  'T2V-57': 8, 'T2V-67': 8, 'T2V-68': 8, 'R2V-29': 5, 'V2V-01': 6, 'V2V-05': 5,
  'V2V-10': 6, 'V2V-14': 5, 'V2V-16': 8, 'V2V-20': 8, 'V2V-24': 5, 'V2V-26': 4, 'V2V-30': 6
};

function packSubset(rows, o) {
  const names = new Set(Object.values(CAPABILITY));
  const confirmed = new Set(o.capabilities.split(',').map(value => {
    const name = value.trim().toLowerCase();
    if (Object.hasOwn(CAPABILITY, name)) return CAPABILITY[name];
    if (!names.has(name)) throw Error(`확인할 수 없는 기능 키: ${name} (가능한 값: ${[...names].join(', ')})`);
    return name;
  }));
  const value = o['max-refs'];
  if (value !== undefined && (!/^\d+$/.test(value) || !Number.isSafeInteger(Number(value)))) throw Error('--max-refs는 0 이상의 정수여야 합니다');
  const maxRefs = value === undefined ? Number(confirmed.has('r2v')) : Number(value);
  const selected = [], excluded = [], requirements = {};
  for (const row of rows) {
    const id = `${row.ns}:${row.id}`;
    const caps = row.ns === 'EV2' ? EV2_PACK[row.id] : row.r.required_capabilities?.map(k => CAPABILITY[k]);
    if (!caps?.length || caps.some(c => !names.has(c))) {
      excluded.push({id, reason: 'requirements_unconfirmed'});
      continue;
    }
    const required = [...new Set([...caps, ...(EXTRA[id] || [])])];
    const refs = required.includes('r2v') ? (IMAGE_REFS[id] ?? row.r.references?.length) : 0;
    if (required.includes('r2v') && !refs) {
      excluded.push({id, reason: 'reference_count_unconfirmed'});
      continue;
    }
    const missing = required.filter(c => !confirmed.has(c));
    const planning_seconds = row.ns === 'EV2' ? EV2_SECONDS[row.id] : undefined;
    requirements[id] = { capabilities: required, image_refs: refs, planning_seconds };
    if (missing.length || refs > maxRefs) {
      excluded.push({ id, reason: 'unconfirmed', missing, ...(refs > maxRefs ? { required_image_refs: refs } : {}) });
    } else selected.push({ ...row, planning_seconds });
  }
  return { selected, meta: { selection: 'capability_subset', original_count: rows.length,
    confirmed_capabilities: [...confirmed], max_refs: maxRefs, requirements, excluded,
    selection_note: '누락된 기능은 미확인입니다. 입력 파일, 기능 조합, 길이·화면비와 실제 단가를 별도로 확인하세요.' } };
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
                   max_repeats_within_budget: perRepeat ? Math.floor(usable / (perRepeat * models * price) + 1e-9) : 0,
                   rule: '예비 15%를 남긴다(cost-yield.md). 반복이 1 미만이면 항목 수나 모델 수를 줄인다.' };
  }
  if (o.capabilities !== undefined) {
    const allowed = rows.length ? Math.min(repeats, out.budget?.max_repeats_within_budget ?? repeats) : 0;
    out.requested_repeats = repeats;
    out.repeats = allowed;
    out.generations = generations * allowed * models;
    out.generated_seconds = perRepeat * allowed * models;
    out.estimated_cost = money(out.generated_seconds);
    if (!allowed) out.pilot = {repeats: 0, generations: 0, generated_seconds: 0, estimated_cost: money(0)};
    if (out.budget) {
      out.budget.requested_within_budget = !!rows.length && allowed === repeats;
      out.budget.within_budget = allowed > 0;
    }
    if (!rows.length) out.stop_reason = 'no_confirmed_cases';
    else if (!allowed) out.stop_reason = 'insufficient_budget';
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
  for (const x of [...pack.conflicts, ...pack.errata]) if (full.includes(x.id)) out.conflicts.push(x);
  out.ok = !out.missing.length && !out.cluster_collisions.length && !out.conflicts.length;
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
    let rows = ids.map(resolve);
    if (o.capabilities !== undefined) {
      const subset = packSubset(rows, o);
      rows = subset.selected;
      ids = rows.map(row => `${row.ns}:${row.id}`);
      Object.assign(meta, subset.meta);
      if (meta.pack === 'audio') meta.use_when = '확인된 네이티브 음성·효과음 경로에 맞춰 시험을 고릅니다.';
      meta.why = Object.fromEntries(ids.map(id => [id, meta.why[id]]));
    }
    result = { ...meta, count: rows.length, records: o.compact ? rows.map(compact) : rows.map(row => ({ id: `${row.ns}:${row.id}`, ...row.r })) };
    if (o.estimate) result.estimate = estimate(rows, o, data.pack.default_repeats);
    result.redundancy_check = checkIds(ids);
  } else {
    const sources = o.source === 'all' ? DESIGN_SOURCES : [o.source || 'master'];
    if (sources.some(s => !Object.hasOwn(data.rows,s))) throw Error('source는 master/v2/prd/creator/field/applied/all');
    const q = o.query?.toLowerCase(), axis = o.axis?.toUpperCase(), mode = o.mode?.toUpperCase(), tier = o.tier?.toUpperCase();
    const matches = sources.flatMap(s => data.rows[s]).filter(row => {
      const r = row.r;
      const m = String(r.mode_inferred ?? r.mode ?? '').toUpperCase();
      if (mode && m !== mode) return false;
      if (tier && String(r.tier ?? '').toUpperCase() !== tier) return false;
      if (axis && !axesOf(row).includes(axis)) return false;
      if (o.id && ![row.id, `${row.ns}:${row.id}`, r.case_id, r.test_id].includes(o.id)) return false;
      if (q && !JSON.stringify(r).toLowerCase().includes(q)) return false;
      return true;
    });
    result = { source: o.source || 'master', matched: matches.length, returned: Math.min(limit, matches.length),
               records: matches.slice(0, limit).map(row => o.compact ? compact(row) : { id: `${row.ns}:${row.id}`, ...row.r }) };
    const shown = new Set(matches.slice(0, limit).map(row => `${row.ns}:${row.id}`));
    const issues = [...data.pack.conflicts, ...data.pack.errata].filter(x => shown.has(x.id));
    if (issues.length) result.conflicts = issues;
    if (axis && sources.includes('v2')) result.note = 'EV2 원문에는 축 필드가 없어 --axis 검색에서 제외된다.';
  }
  console.log(JSON.stringify(result, null, 2));
}

try { main(); } catch (e) { console.error(e.message); process.exitCode = 1; }
