'use strict';
const assert=require('assert/strict'),fs=require('fs'),path=require('path'),cp=require('child_process');
const base=path.join(__dirname,'..');
const read=p=>JSON.parse(fs.readFileSync(path.join(base,'references',p),'utf8'));
const master=read('catalog-master-200.json'),v2=read('catalog-v2-170.json'),applied=read('applied-observations.json');
const prd=read('catalog-production-gap.json'),pack=read('production-pack.json');
const crypto=require('crypto');

// Catalog integrity
// Counts are checked against each catalog's own declared metadata, so adding entries with updated metadata does not break the test.
assert.equal(master.cases.length,master.stats.test_cases);
assert.deepEqual(master.cases.reduce((o,r)=>(o[r.mode]=(o[r.mode]||0)+1,o),{}),master.stats.by_mode);
assert.equal(new Set(master.cases.map(r=>r.case_id)).size,master.cases.length);
assert.equal(v2.cases.length,v2.actual_count);
assert.equal(new Set(v2.cases.map(r=>r.test_id)).size,v2.cases.length);
assert(v2.cases.every(r=>r.prompt_en&&r.source_body&&r.status==='designed_not_executed'));
assert.equal(applied.records.length,applied.record_count);
assert.equal(applied.records.filter(r=>r.local_video_relative_to_original_workspace).length,applied.rendered_video_count);

// PRD gap catalog: unique IDs, required fields, 2-4 checks, prompt hashes, recognized axes, MASTER reference IDs
const AXES=new Set(['instruction','temporal','motion','contact','physics','acting','camera','visual','reference','audio','text','sync','continuity','edit_fidelity','source_preservation']);
const TAGS=new Set(Object.keys(master.axes));const REFS=new Set(master.references.map(r=>r.id));
assert.equal(new Set(prd.cases.map(r=>r.case_id)).size,prd.cases.length);
for(const c of prd.cases){
  for(const k of ['case_id','version','mode','title','tier','primary_axis','duration_seconds','aspect_ratio','clip_count','production_need','procedure','measurement','discriminator','status','source'])assert(c[k]!==undefined&&c[k]!=='',`${c.case_id}: ${k}`);
  assert(['A','B','C'].includes(c.tier));assert(AXES.has(c.primary_axis));assert(c.secondary_axes.length<=2&&c.secondary_axes.every(a=>AXES.has(a)));
  assert(c.tags.every(t=>TAGS.has(t)),`${c.case_id}: unknown tag`);
  assert(c.checks.length>=2&&c.checks.length<=4,`${c.case_id}: checks`);assert(c.failures.length>=2&&c.failures.length<=3,`${c.case_id}: failures`);
  assert.equal(c.status,'designed_not_executed');
  assert(c.prompt_blocks.some(b=>b.role.startsWith('video')));
  assert(/ vs /.test(c.discriminator),`${c.case_id}: discriminator must name two failure modes`);
  if(['I2V','R2V'].includes(c.mode))assert(c.prompt_blocks.some(b=>['first_frame','reference'].includes(b.role))||(c.references||[]).length,`${c.case_id}: input preparation prompt or reference ID required`);
  for(const b of c.prompt_blocks)assert.equal(b.sha256,crypto.createHash('sha256').update(b.text,'utf8').digest('hex'),`${c.case_id}: prompt hash`);
  for(const r of c.references||[])assert(REFS.has(r),`${c.case_id}: unknown reference ${r}`);
}

// Production pack: every ID resolves, representatives belong to clusters, no track repeats a cluster
const ids={MASTER:new Set(master.cases.map(r=>r.case_id)),EV2:new Set(v2.cases.map(r=>r.test_id)),PRD:new Set(prd.cases.map(r=>r.case_id))};
const exists=id=>{const [ns,k]=id.split(':');return ids[ns]&&ids[ns].has(k)};
const all=[...pack.tracks.flatMap(t=>t.items.map(i=>i.id)),...pack.redundancy_clusters.flatMap(c=>[...c.members,...c.representative]),...pack.low_value.map(x=>x.id),...pack.conflicts.map(x=>x.id)];
for(const id of all)assert(exists(id),`pack references unknown ${id}`);
for(const c of pack.redundancy_clusters)for(const r of c.representative)assert(c.members.includes(r),`${c.id}: representative ${r}`);
for(const t of pack.tracks){
  assert.equal(new Set(t.items.map(i=>i.id)).size,t.items.length,`${t.id}: duplicate item`);
  for(const c of pack.redundancy_clusters)assert(t.items.filter(i=>c.members.includes(i.id)).length<=1,`${t.id} repeats cluster ${c.id}`);
  for(const x of pack.low_value)assert(!t.items.some(i=>i.id===x.id),`${t.id} includes low-value ${x.id}`);
  for(const x of pack.conflicts)assert(!t.items.some(i=>i.id===x.id),`${t.id} includes conflicting ${x.id}`);
}
for(const p of Object.values(master.presets))for(const id of p)assert(ids.MASTER.has(id));

// CLI behaviour
const run=args=>cp.spawnSync(process.execPath,[path.join(__dirname,'find_tests.cjs'),...args],{encoding:'utf8'});
const ok=args=>{const r=run(args);assert.equal(r.status,0,r.stderr);return JSON.parse(r.stdout)};
const creator=ok(['--source','creator','--limit','22']);
assert.deepEqual(creator.records.map(r=>r.id),Array.from({length:22},(_,i)=>'CREATOR:'+String(i+1).padStart(2,'0')));
for(const item of creator.records){
  assert(AXES.has(item.primary_axis) && ['A','B','C'].includes(item.tier));
  assert([10,15].includes(item.duration_seconds));
  const languages=[...item.source_body.matchAll(/^\*\*(.+?)(?: ·)? (EN|KR)\*\*$/gm)];
  assert(languages.some(m=>m[1].startsWith('영상')));
  assert.deepEqual(languages.filter(m=>m[2]==='EN').map(m=>m[1]),languages.filter(m=>m[2]==='KR').map(m=>m[1]));
  assert(item.source_body.includes('**통과 조건**') && item.source_body.includes('**실패 징후**'));
}
assert.equal(creator.records[18].clip_count,2);
assert.equal(ok(['--source','all','--id','CREATOR:15']).matched,1);
let data=ok(['--source','master','--mode','I2V','--query','시차','--limit','3']);assert(data.matched>0);assert(data.records.every(r=>r.mode==='I2V'));assert(data.returned<=3);
data=ok(['--source','v2','--id','V2V-36']);assert.equal(data.matched,1);assert(data.records[0].prompt_en.includes('Replace only'));
assert(ok(['--source','applied','--id','K5-03','--limit','6']).matched>=6);
data=ok(['--source','applied','--mode','I2V','--limit','200']);assert(data.matched>applied.records.filter(r=>r.mode==='I2V').length,'mode inference adds null-mode records');
data=ok(['--source','prd','--compact']);assert.equal(data.matched,prd.cases.length);assert(data.records.every(r=>r.id.startsWith('PRD:')&&!('prompt_blocks' in r)));
data=ok(['--source','all','--axis','acting','--compact','--limit','400']);assert(data.records.some(r=>r.id.startsWith('MASTER:'))&&data.records.some(r=>r.id.startsWith('PRD:')),'tag/axis aliases');
data=ok(['--list-packs']);assert.deepEqual(data.tracks.map(t=>t.id),pack.tracks.map(t=>t.id));
data=ok(['--pack','smoke','--estimate','--repeats','2','--models','3','--price-per-second','0.5']);
const smoke=pack.tracks.find(t=>t.id==='smoke');assert.equal(data.count,smoke.items.length);
const lookup=id=>{const [ns,k]=id.split(':');return (ns==='MASTER'?master.cases.find(c=>c.case_id===k):ns==='PRD'?prd.cases.find(c=>c.case_id===k):{})};
const secs=smoke.items.reduce((s,i)=>{const c=lookup(i.id);return s+(c.duration_seconds??10)*(c.clip_count||1)},0);
assert.equal(data.estimate.generated_seconds,secs*2*3);assert.equal(data.estimate.estimated_cost,Math.round(secs*2*3*0.5*100)/100);
assert(data.redundancy_check.ok);
assert.equal(data.estimate.pilot.generated_seconds,secs*3);
data=ok(['--pack','smoke','--estimate','--models','1','--price-per-second','1','--budget',String(secs*2/0.85)]);assert.equal(data.estimate.budget.max_repeats_within_budget,2);assert.equal(data.estimate.budget.within_budget,false);
assert.notEqual(run(['--pack','smoke','--estimate','--budget','10']).status,0,'budget requires price');
data=ok(['--check-ids','MASTER:V-T049,V-T020,EV2:T2V-06,MISSING-1']);assert.equal(data.ok,false);assert.equal(data.cluster_collisions[0].cluster,'fast_spin');assert.deepEqual(data.missing,['MISSING-1']);assert.equal(data.conflicts[0].id,'EV2:T2V-06');
assert.equal(ok(['--list-presets']).presets[Object.keys(master.presets)[0]],master.presets[Object.keys(master.presets)[0]].length);
for(const bad of [['--source','invalid'],['--limit','0'],['--pack','nope'],['--bogus','1'],['--pack','smoke','--estimate','--repeats','-1'],['--id']])assert.notEqual(run(bad).status,0,bad.join(' '));
console.log('PASS: catalog integrity (MASTER/EV2/PRD/applied), pack resolution & cluster rules, presets, filtered/axis/mode-inferred search, estimate math, redundancy check, invalid arguments');
