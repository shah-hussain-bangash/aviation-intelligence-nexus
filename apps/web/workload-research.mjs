import {apiFetch} from './research-auth.mjs';
import {validateWorkloadProfile,renderWorkloadProfile} from './workload-profile.mjs';
const escape=value=>String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const count=value=>value.toLocaleString('en-US');
const totalsKeys=['reported_records','observed_completed_departures','delayed_departures','completed_missing_delay'];
const validDay=value=>typeof value==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(value)&&Number.isFinite(Date.parse(value))&&new Date(value).toISOString().slice(0,10)===value;
export function validateWorkload(data){
  if(data?.format!=='ain-workload-view-v1'||!['synthetic','historical_us_research'].includes(data.data_kind)||!/^\d{4}-(0[1-9]|1[0-2])$/.test(data.period)||!Number.isFinite(Date.parse(data.period+'-01'))||!/^[A-Z]{3}$/.test(data.airport))throw new Error('Invalid workload identity');
  for(const key of ['forecast_performance_evaluated','receipt_authenticated','calendar_authority_verified','source_rights_verified','primary_database_checked','production_ready'])if(data[key]!==false)throw new Error('Invalid workload scope');
  if(data.retrospective_only!==true||data.coverage_scope!=='complete_selected_archive_reporting_carrier_subset_not_all_airport_operations'||data.availability_basis!=='local_snapshot_scan_completion_not_historical_publication')throw new Error('Invalid workload coverage');
  if(typeof data.available_at_utc!=='string'||!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/.test(data.available_at_utc)||!Number.isFinite(Date.parse(data.available_at_utc)))throw new Error('Invalid observation time');
  const source=data.source;if(!source||!/^[a-f0-9]{32}$/.test(source.run_id))throw new Error('Invalid intake record');
  for(const key of ['archive_sha256','receipt_sha256','calendar_file_sha256'])if(!/^[a-f0-9]{64}$/.test(source[key]))throw new Error('Invalid evidence identity');
  const [year,month]=data.period.split('-').map(Number);
  if(year<1900||year>2099||!validDay(data.available_at_utc.slice(0,10)))throw new Error('Unsupported calendar range');
  if(source.declared_source_url!==`https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_${year}_${month}.zip`)throw new Error('Invalid declared source');
  const days=new Date(Date.UTC(year,month,0)).getUTCDate();
  if(!Array.isArray(data.daily)||data.daily.length!==days)throw new Error('Incomplete monthly calendar');
  const totals=Object.fromEntries(totalsKeys.map(key=>[key,0]));
  data.daily.forEach((row,index)=>{
    if(!validDay(row?.service_date)||row.service_date!==`${data.period}-${String(index+1).padStart(2,'0')}`||typeof row.coverage_complete!=='boolean')throw new Error('Invalid daily date');
    for(const key of totalsKeys){if(!Number.isSafeInteger(row[key])||row[key]<0||row[key]>5_000_000)throw new Error('Invalid daily count');totals[key]+=row[key];}
    if(row.delayed_departures>row.observed_completed_departures||row.observed_completed_departures+row.completed_missing_delay>row.reported_records||row.coverage_complete!==(row.completed_missing_delay===0))throw new Error('Inconsistent daily coverage');
  });
  if(!data.totals||totalsKeys.some(key=>data.totals[key]!==totals[key]))throw new Error('Inconsistent monthly totals');
  if(data.admin_evidence&&(data.admin_evidence.receipt?.run_id!==source.run_id||data.admin_evidence.receipt?.archive_sha256!==source.archive_sha256||data.admin_evidence.calendar?.airport!==data.airport||data.admin_evidence.calendar?.period!==data.period))throw new Error('Inconsistent admin evidence');
  return data;
}

export function renderWorkload(data,admin=false){
  validateWorkload(data);const totals=data.totals,complete=data.daily.filter(row=>row.coverage_complete).length;
  const peak=Math.max(1,...data.daily.map(row=>row.delayed_departures));
  const bars=data.daily.map((row,index)=>{const height=140*row.delayed_departures/peak;return `<rect x="${index*24+3}" y="${150-height}" width="16" height="${height}" class="${row.coverage_complete?'workload-bar':'workload-bar-incomplete'}"><title>${row.service_date}: ${row.delayed_departures} observed delayed departures${row.coverage_complete?'':' · incomplete'}</title></rect>`;}).join('');
  return `<div class="workload-context"><span class="workload-airport">${escape(data.airport)}</span><div><strong>${escape(data.period)} · Departure delay counts</strong><span class="workload-scope">${data.data_kind==='synthetic'?'Synthetic fixture · not observed airline data':'Historical US reporting-carrier archive'} · Retrospective research</span></div></div>
  <div class="workload-kpis"><article><span>Reported records</span><strong>${count(totals.reported_records)}</strong></article><article><span>Observed completed</span><strong>${count(totals.observed_completed_departures)}</strong></article><article><span>Departure delay ≥15 min</span><strong>${count(totals.delayed_departures)}</strong></article><article><span>Complete archive days</span><strong>${complete}<small> / ${data.daily.length}</small></strong></article></div>
  <p class="workload-definition">Completed counts exclude cancelled/diverted flights and require an observed departure delay. ${count(totals.completed_missing_delay)} completed records have missing delay values; they are not imputed.</p>
  <figure class="workload-chart"><figcaption>Daily observed delayed departures <span>Highest daily count: ${count(peak===1&&totals.delayed_departures===0?0:peak)}</span></figcaption><svg viewBox="0 0 ${data.daily.length*24} 160" preserveAspectRatio="none" role="img" aria-label="Daily observed departure-delay counts. Exact values and coverage are available in the daily table."><line x1="0" y1="150" x2="${data.daily.length*24}" y2="150" stroke="#b8c2cb"/>${bars}</svg><div class="workload-axis" aria-hidden="true"><span>Day 01</span><span>Day ${String(Math.ceil(data.daily.length/2)).padStart(2,'0')}</span><span>Day ${data.daily.length}</span></div><p>Red: complete archive-subset day. Slate: incomplete day. Zero observed counts have no bar.</p></figure>
  <div class="workload-boundary"><strong>Historical counts, not a forecast</strong><p>BTS data is published after the reporting month. This preparation observed the batch at ${escape(data.available_at_utc)}. That time is not its original publication time; these outcomes cannot be assumed available for earlier forecasts.</p><p>Coverage is this archive's reporting-carrier subset, not every airport operation. Calendar authority, source rights and receipt authentication remain unverified.</p></div>
  <details class="workload-details"><summary>Daily counts and coverage</summary><div class="research-table" tabindex="0" role="region" aria-label="Scrollable daily workload table"><table><caption>Observed departures by local service date · Missing values are not zero-filled</caption><thead><tr><th scope="col">Date</th><th scope="col">Reported</th><th scope="col">Observed completed</th><th scope="col">Delayed ≥15 min</th><th scope="col">Missing delay</th><th scope="col">Coverage</th></tr></thead><tbody>${data.daily.map(row=>`<tr><th scope="row">${row.service_date}</th><td>${count(row.reported_records)}</td><td>${count(row.observed_completed_departures)}</td><td>${count(row.delayed_departures)}</td><td>${count(row.completed_missing_delay)}</td><td>${row.coverage_complete?'Complete subset':'Incomplete'}</td></tr>`).join('')}</tbody></table></div></details>
  <details class="workload-details"><summary>Source and recorded intake evidence</summary><p><a href="${escape(data.source.declared_source_url)}" target="_blank" rel="noopener noreferrer">Declared BTS monthly archive</a> · This page reads saved metadata; it does not rescan the archive.</p><dl>${[['Intake record','accepted/'+data.source.run_id],['Archive SHA-256',data.source.archive_sha256],['Receipt SHA-256',data.source.receipt_sha256],['Calendar file SHA-256',data.source.calendar_file_sha256]].map(([label,value])=>`<dt>${label}</dt><dd>${escape(value)}</dd>`).join('')}</dl></details>
  ${admin&&data.admin_evidence?`<details class="workload-details"><summary>Administrator · Full retained receipt and calendar</summary><pre>${escape(JSON.stringify(data.admin_evidence,null,2))}</pre></details>`:'<p class="workload-access">Full receipt and calendar are restricted to administrators.</p>'}`;
}

export function mountWorkload(parent,request=apiFetch){
  const section=document.createElement('section');section.id='workload-research';section.className='research-card workload-research';section.hidden=true;
  section.innerHTML='<div class="workload-heading"><div><span class="research-badge">Recorded research dataset</span><h3>Departure delay workload</h3><p>Explore observed daily counts and trace their source evidence.</p></div><div class="workload-controls"><button type="button" class="btn sm" data-refresh>Refresh recorded counts</button><button type="button" class="btn sm" data-analyse aria-expanded="false" aria-controls="workload-profile-output" disabled>Show rate analysis</button><button type="button" class="btn sm" data-export disabled>Export displayed JSON</button></div></div><div data-workload role="status" aria-live="polite"></div><section id="workload-profile-output" class="workload-profile-output" data-profile aria-label="Descriptive workload analysis" aria-live="polite" hidden></section>';
  parent.append(section);const output=section.querySelector('[data-workload]'),refresh=section.querySelector('[data-refresh]'),download=section.querySelector('[data-export]');
  const analyse=section.querySelector('[data-analyse]'),analysisOutput=section.querySelector('[data-profile]');
  let generation=0,user=null,data=null,controller=null,profile=null,analysisGeneration=0,analysisController=null;
  function clearAnalysis(){analysisGeneration++;analysisController?.abort();profile=null;analysisOutput.replaceChildren();analysisOutput.hidden=true;analyse.disabled=true;analyse.textContent='Show rate analysis';analyse.setAttribute('aria-expanded','false');}
  function clear(){data=null;download.disabled=true;output.replaceChildren();clearAnalysis();}
  async function load(){if(!user)return;const token=++generation;controller?.abort();const active=new AbortController();controller=active;clear();refresh.disabled=true;output.textContent='Loading recorded workload counts…';
    const timeout=setTimeout(()=>active.abort(),10000);
    try{const response=await request('/api/v1/research/workload',{signal:active.signal});if(!response.ok)throw new Error('Unavailable');const payload=validateWorkload(await response.json());if(token!==generation)return;if(user.role!=='admin'&&payload.admin_evidence)throw new Error('Unexpected admin evidence');data=payload;output.innerHTML=renderWorkload(payload,user.role==='admin');download.disabled=false;analyse.disabled=false;}
    catch{if(token===generation){clear();output.textContent='Workload evidence unavailable. Previous results cleared. No counts or forecast are asserted.';}}
    finally{clearTimeout(timeout);if(token===generation)refresh.disabled=!user;}
  }
  refresh.addEventListener('click',load);
  analyse.addEventListener('click',async()=>{if(!user||!data)return;const parentGeneration=generation,token=++analysisGeneration,workload=data;analysisController?.abort();const active=new AbortController();analysisController=active;profile=null;analyse.disabled=true;analysisOutput.hidden=false;analysisOutput.textContent='Matching analysis to the displayed counts…';const timeout=setTimeout(()=>active.abort(),10000);
    try{const response=await request('/api/v1/research/workload-profile',{signal:active.signal});if(!response.ok)throw new Error('Unavailable');const verified=await validateWorkloadProfile(await response.json(),workload);if(parentGeneration!==generation||token!==analysisGeneration)return;profile=verified;analysisOutput.innerHTML=renderWorkloadProfile(verified,workload);analyse.textContent='Refresh rate analysis';analyse.setAttribute('aria-expanded','true');}
    catch{if(parentGeneration===generation&&token===analysisGeneration){profile=null;analysisOutput.replaceChildren();analysisOutput.textContent='Rate analysis unavailable or source changed. Counts above are retained. Refresh recorded counts before retrying.';analyse.setAttribute('aria-expanded','false');}}
    finally{clearTimeout(timeout);if(parentGeneration===generation&&token===analysisGeneration)analyse.disabled=!user||!data;}
  });
  download.addEventListener('click',()=>{if(!user||!data)return;const exported={format:'ain-workload-dashboard-export-v1',workload:data,descriptive_profile:profile,profile_status:profile?'matched_to_displayed_counts':'not_available'};const url=URL.createObjectURL(new Blob([JSON.stringify(exported,null,2)],{type:'application/json'}));const link=document.createElement('a');link.href=url;link.download=`ain-workload-${data.airport}-${data.period}.json`;link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
  return {setSession(value){generation++;controller?.abort();user=value;clear();section.hidden=!user;refresh.disabled=!user;if(user)load();}};
}
