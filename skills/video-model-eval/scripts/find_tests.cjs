#!/usr/bin/env node
'use strict';
const fs=require('fs'),path=require('path');
const args=process.argv.slice(2),opts={source:'master',limit:5};
try {
  for(let i=0;i<args.length;i+=2){const key=args[i].replace(/^--/,'');if(!['source','mode','query','id','limit'].includes(key)||args[i+1]===undefined)throw Error('옵션: --source master|v2|applied --mode I2V --query 검색어 --id ID --limit 5');opts[key]=args[i+1]}
  const names={master:'catalog-master-200.json',v2:'catalog-v2-170.json',applied:'applied-observations.json'};
  if(!names[opts.source])throw Error('source는 master/v2/applied');
  const limit=Number(opts.limit);if(!Number.isInteger(limit)||limit<1||limit>200)throw Error('limit은 1~200 정수');
  const data=JSON.parse(fs.readFileSync(path.join(__dirname,'../references',names[opts.source]),'utf8'));
  const rows=data.cases??data.records;
  const matches=rows.filter(r=>(!opts.mode||r.mode===opts.mode.toUpperCase())&&(!opts.id||[r.case_id,r.test_id,r.run_key].includes(opts.id))&&(!opts.query||JSON.stringify(r).toLowerCase().includes(opts.query.toLowerCase())));
  console.log(JSON.stringify({source:opts.source,matched:matches.length,returned:Math.min(limit,matches.length),records:matches.slice(0,limit)},null,2));
} catch(e){console.error(e.message);process.exitCode=1}
