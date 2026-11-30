import test from 'node:test';
import assert from 'node:assert/strict';
import {mountWorkload,renderWorkload,validateWorkload} from '../apps/web/workload-research.mjs';
export function workloadFixture(){
  const daily=Array.from({length:31},(_,i)=>({service_date:`2025-01-${String(i+1).padStart(2,'0')}`,reported_records:100,observed_completed_departures:90,delayed_departures:i,completed_missing_delay:0,coverage_complete:true}));
  return {format:'ain-workload-view-v1',data_kind:'synthetic',airport:'AAA',period:'2025-01',available_at_utc:'2026-11-30T10:00:00Z',daily,totals:{reported_records:3100,observed_completed_departures:2790,delayed_departures:465,completed_missing_delay:0},source:{run_id:'a'.repeat(32),archive_sha256:'b'.repeat(64),receipt_sha256:'c'.repeat(64),calendar_file_sha256:'d'.repeat(64),declared_source_url:'https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_1.zip'},coverage_scope:'complete_selected_archive_reporting_carrier_subset_not_all_airport_operations',availability_basis:'local_snapshot_scan_completion_not_historical_publication',retrospective_only:true,forecast_performance_evaluated:false,receipt_authenticated:false,calendar_authority_verified:false,source_rights_verified:false,primary_database_checked:false,production_ready:false};
}
test('workload view labels synthetic counts, scope, chart and exact table',()=>{const html=renderWorkload(workloadFixture());assert.match(html,/Synthetic fixture/);assert.match(html,/Historical counts, not a forecast/);assert.match(html,/3,100/);assert.match(html,/Daily counts and coverage/);assert.equal((html.match(/<rect /g)||[]).length,31);assert.match(html,/2025-01-31/);assert.match(html,/Receipt SHA-256/);});
test('workload view distinguishes historical scope without claiming live data',()=>{const data=workloadFixture();data.data_kind='historical_us_research';assert.match(renderWorkload(data),/Historical US reporting-carrier archive/);assert.doesNotMatch(renderWorkload(data),/Synthetic fixture/);});
test('workload rejects changed totals, missing days, invalid dates and misleading approval flags',()=>{for(const mutate of [d=>d.totals.delayed_departures++,d=>d.daily.pop(),d=>d.daily[0].service_date='2025-01-32',d=>d.production_ready=true,d=>d.daily[0].delayed_departures=91,d=>d.source.declared_source_url='javascript:alert(1)',d=>d.daily[0].reported_records=true]){const data=workloadFixture();mutate(data);assert.throws(()=>validateWorkload(data));}});
test('workload renders incomplete coverage separately and preserves true zero',()=>{const data=workloadFixture();data.daily[0].completed_missing_delay=1;data.daily[0].coverage_complete=false;data.totals.completed_missing_delay=1;const html=renderWorkload(data);assert.match(html,/Incomplete/);assert.match(html,/workload-bar-incomplete/);assert.match(html,/1 completed records have missing delay/);assert.equal(data.daily[0].delayed_departures,0);});
test('admin evidence is escaped and omitted from non-admin rendering',()=>{const data=workloadFixture();data.admin_evidence={receipt:{run_id:data.source.run_id,archive_sha256:data.source.archive_sha256,note:'<img src=x onerror=alert(1)>'},calendar:{airport:'AAA',period:'2025-01'}};assert.doesNotMatch(renderWorkload(data),/Full retained receipt/);const html=renderWorkload(data,true);assert.match(html,/Full retained receipt/);assert.match(html,/&lt;img/);assert.doesNotMatch(html,/<img/);});

function mockMount(){
  const elements=new Map();
  const element=()=>({hidden:false,disabled:false,innerHTML:'',textContent:'',events:{},addEventListener(name,callback){this.events[name]=callback;},replaceChildren(){this.innerHTML='';this.textContent='';},querySelector(selector){if(!elements.has(selector))elements.set(selector,element());return elements.get(selector);}});
  const parent={append(section){this.section=section;}};const old=globalThis.document;
  globalThis.document={createElement:element};const pending=[];
  const card=mountWorkload(parent,()=>new Promise(resolve=>pending.push(resolve)));
  return {card,parent,pending,elements,restore(){card.setSession(null);if(old===undefined)delete globalThis.document;else globalThis.document=old;}};
}
const settle=()=>new Promise(resolve=>setImmediate(resolve));
test('mock DOM lifecycle clears stale admin requests, failed refresh and sign-out results',async()=>{
  const mounted=mockMount();const {card,parent,pending,elements}=mounted;
  try{
    card.setSession({role:'admin'});card.setSession({role:'researcher'});
    const admin=workloadFixture();admin.admin_evidence={receipt:{run_id:admin.source.run_id,archive_sha256:admin.source.archive_sha256},calendar:{airport:'AAA',period:'2025-01'}};
    pending[0]({ok:true,json:async()=>admin});await settle();
    assert.equal(elements.get('[data-export]').disabled,true);assert.doesNotMatch(elements.get('[data-workload]').innerHTML,/Full retained receipt/);
    pending[1]({ok:true,json:async()=>workloadFixture()});await settle();
    assert.equal(elements.get('[data-export]').disabled,false);
    elements.get('[data-refresh]').events.click();pending[2]({ok:false});await settle();
    assert.match(elements.get('[data-workload]').textContent,/Previous results cleared/);assert.equal(elements.get('[data-export]').disabled,true);
    card.setSession({role:'viewer'});card.setSession(null);pending[3]({ok:true,json:async()=>workloadFixture()});await settle();
    assert.equal(parent.section.hidden,true);assert.equal(elements.get('[data-workload]').innerHTML,'');assert.equal(elements.get('[data-export]').disabled,true);
  }finally{mounted.restore();}
});
test('unexpected administrator payload for a viewer is withheld from rendering and export',async()=>{
  const mounted=mockMount();try{
    mounted.card.setSession({role:'viewer'});const data=workloadFixture();data.admin_evidence={receipt:{run_id:data.source.run_id,archive_sha256:data.source.archive_sha256},calendar:{airport:'AAA',period:'2025-01'}};
    mounted.pending[0]({ok:true,json:async()=>data});await settle();
    assert.match(mounted.elements.get('[data-workload]').textContent,/unavailable/);assert.equal(mounted.elements.get('[data-export]').disabled,true);
  }finally{mounted.restore();}
});
