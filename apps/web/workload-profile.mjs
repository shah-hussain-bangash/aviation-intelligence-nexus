import {canonical,sha256} from './scoped-review-contract.mjs';
const weekdays=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'];
const counts=['reported_records','observed_completed_departures','delayed_departures','completed_missing_delay'];
const escape=value=>String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const number=value=>value.toLocaleString('en-US');
const rate=value=>value===null?'Unavailable':`${(value*100).toFixed(2)}%`;
const topKeys=['format','data_kind','airport','period','source_view_sha256','source','coverage_scope','availability_basis','retrospective_only','receipt_authenticated','calendar_authority_verified','source_rights_verified','cohort_policy','overall','overall_delay_fraction_interval','weekdays','highest_delayed_count_day','highest_delay_fraction_day','daily','analysis_kind','model_fitted','forecast_performance_evaluated','causal_effect_estimated','production_ready','limitations'];
function same(value,expected){
  if(typeof expected==='number')return typeof value==='number'&&Number.isFinite(value)&&(Number.isInteger(expected)?value===expected:Math.abs(value-expected)<=1e-12);
  if(expected===null||typeof expected!=='object')return value===expected;
  if(Array.isArray(expected))return Array.isArray(value)&&value.length===expected.length&&value.every((item,index)=>same(item,expected[index]));
  return value&&typeof value==='object'&&!Array.isArray(value)&&Object.keys(value).sort().join('|')===Object.keys(expected).sort().join('|')&&Object.keys(expected).every(key=>same(value[key],expected[key]));
}
function expectedRows(view){return view.daily.map(row=>{const weekday=weekdays[(new Date(row.service_date+'T00:00:00Z').getUTCDay()+6)%7];const reason=!row.coverage_complete?'incomplete_coverage':row.observed_completed_departures===0?'no_observed_completed_departures':null;return {service_date:row.service_date,...Object.fromEntries(counts.map(key=>[key,row[key]])),weekday,eligible:reason===null,exclusion_reason:reason,delay_fraction:reason===null?row.delayed_departures/row.observed_completed_departures:null};});}
function cohort(rows){const eligible=rows.filter(row=>row.eligible),completed=eligible.reduce((n,row)=>n+row.observed_completed_departures,0),delayed=eligible.reduce((n,row)=>n+row.delayed_departures,0);return {calendar_days:rows.length,eligible_days:eligible.length,excluded_days:rows.length-eligible.length,observed_completed_departures:completed,delayed_departures:delayed,pooled_delay_fraction:completed?delayed/completed:null,mean_daily_delay_fraction:eligible.length?eligible.reduce((n,row)=>n+row.delay_fraction,0)/eligible.length:null};}
function expectedInterval(rows){
  const eligible=rows.filter(row=>row.eligible),count=eligible.length;
  const base={method:'service_date_cluster_percentile_bootstrap',cluster_unit:'eligible_service_date',eligible_day_clusters:count,replicates:1000,seed:42,percentile_range:[2.5,97.5],lower:null,upper:null,population_or_significance_claim:false};
  if(count<7)return {...base,status:'insufficient_day_clusters',minimum_day_clusters:7};
  let state=42;const rates=[];
  for(let replicate=0;replicate<1000;replicate++){
    let numerator=0,denominator=0;
    for(let sample=0;sample<count;sample++){
      state^=state<<13;state>>>=0;state^=state>>>17;state>>>=0;state^=state<<5;state>>>=0;
      const row=eligible[Math.floor(state*count/0x100000000)];
      numerator+=row.delayed_departures;denominator+=row.observed_completed_departures;
    }
    rates.push(numerator/denominator);
  }
  rates.sort((a,b)=>a-b);
  const quantile=probability=>{const position=(rates.length-1)*probability,lower=Math.floor(position),upper=Math.ceil(position),fraction=position-lower;return rates[lower]*(1-fraction)+rates[upper]*fraction;};
  return {...base,status:'estimated',minimum_day_clusters:7,lower:quantile(.025),upper:quantile(.975)};
}
export function dateIntervalForWorkload(view){return expectedInterval(expectedRows(view));}
function check(profile,view){
  if(!profile||Object.keys(profile).sort().join('|')!==[...topKeys].sort().join('|')||profile.format!=='ain-workload-descriptive-profile-v1'||profile.data_kind!==view.data_kind||profile.airport!==view.airport||profile.period!==view.period||profile.retrospective_only!==true||profile.analysis_kind!=='descriptive_counts_and_rates'||profile.cohort_policy!=='complete_archive_days_with_positive_observed_completed_denominator')throw new Error('Invalid analysis identity');
  for(const key of ['model_fitted','forecast_performance_evaluated','causal_effect_estimated','production_ready','receipt_authenticated','calendar_authority_verified','source_rights_verified'])if(profile[key]!==false)throw new Error('Invalid analysis scope');
  if(profile.coverage_scope!==view.coverage_scope||profile.availability_basis!==view.availability_basis||canonical(profile.source)!==canonical(view.source)||!/^[a-f0-9]{64}$/.test(profile.source_view_sha256))throw new Error('Analysis source mismatch');
  const daily=expectedRows(view),eligible=daily.filter(row=>row.eligible);
  const highest=key=>eligible.reduce((best,row)=>!best||row[key]>best[key]?row:best,null);
  if(!same(profile.daily,daily)||!same(profile.overall,cohort(daily))||!same(profile.weekdays,weekdays.map(weekday=>({weekday,...cohort(daily.filter(row=>row.weekday===weekday))})))||!same(profile.highest_delayed_count_day,highest('delayed_departures'))||!same(profile.highest_delay_fraction_day,highest('delay_fraction')))throw new Error('Analysis counts or rates do not match displayed data');
  if(!same(profile.overall_delay_fraction_interval,expectedInterval(daily)))throw new Error('Date-resampling interval does not match displayed daily counts');
  if(!Array.isArray(profile.limitations)||profile.limitations.length>10||profile.limitations.some(value=>typeof value!=='string'||value.length>600))throw new Error('Invalid analysis limitations');
}
export async function validateWorkloadProfile(profile,workload){
  const {admin_evidence,...view}=workload;check(profile,view);
  if(await sha256(view)!==profile.source_view_sha256)throw new Error('Analysis belongs to another source view');
  return structuredClone(profile);
}
export function renderWorkloadProfile(profile,workload){
  check(profile,workload);const overall=profile.overall;
  const interval=profile.overall_delay_fraction_interval;
  const intervalValue=interval.status==='estimated'?`${rate(interval.lower)}–${rate(interval.upper)}`:'Unavailable';
  const highlight=(label,row)=>`<article><h5>${label}</h5>${row?`<strong>${escape(row.service_date)}</strong><p>${number(row.delayed_departures)} delayed / ${number(row.observed_completed_departures)} observed completed · ${rate(row.delay_fraction)}</p>`:'<p>Unavailable: no eligible day.</p>'}</article>`;
  return `<div class="workload-profile-heading"><span class="research-badge">${profile.data_kind==='synthetic'?'Synthetic rate analysis':'Historical rate analysis'}</span><h4>Daily and weekday patterns</h4><p>Analysis matched to the displayed counts. ${overall.eligible_days} of ${overall.calendar_days} days are eligible; incomplete days and empty denominators are excluded.</p></div>
  <div class="workload-rate-grid workload-three-rates"><article><span>Pooled departure-delay rate</span><strong>${rate(overall.pooled_delay_fraction)}</strong><p>${number(overall.delayed_departures)} delayed / ${number(overall.observed_completed_departures)} observed completed departures. Higher-volume days contribute more.</p></article><article><span>Mean daily delay rate</span><strong>${rate(overall.mean_daily_delay_fraction)}</strong><p>The average of ${overall.eligible_days} eligible daily rates. Each day contributes equally.</p></article><article><span>Date-resampling range · descriptive</span><strong>${intervalValue}</strong><p>Central 95% percentile range from ${number(interval.replicates)} whole-date resamples. ${interval.eligible_day_clusters} eligible dates; at least ${interval.minimum_day_clusters} are required. This describes variation within this selected month, not population confidence, significance or a forecast.</p></article></div>
  <div class="workload-highlights">${highlight('Highest observed delay count',profile.highest_delayed_count_day)}${highlight('Highest observed delay rate',profile.highest_delay_fraction_day)}</div>
  <div class="research-table" tabindex="0" role="region" aria-label="Scrollable weekday analysis table"><table><caption>Weekday cohorts · Small, unequal samples; descriptive comparisons only</caption><thead><tr><th scope="col">Weekday</th><th scope="col">Eligible / calendar days</th><th scope="col">Observed completed</th><th scope="col">Delayed ≥15 min</th><th scope="col">Pooled rate</th><th scope="col">Mean daily rate</th></tr></thead><tbody>${profile.weekdays.map(row=>`<tr><th scope="row">${row.weekday}</th><td>${row.eligible_days} / ${row.calendar_days}</td><td>${number(row.observed_completed_departures)}</td><td>${number(row.delayed_departures)}</td><td>${rate(row.pooled_delay_fraction)}</td><td>${rate(row.mean_daily_delay_fraction)}</td></tr>`).join('')}</tbody></table></div>
  <p class="workload-definition">These rates describe recorded departures. They do not establish causes, statistical significance or future performance.</p><details class="workload-details"><summary>Analysis source match and limitations</summary><p>Researcher source-view SHA-256</p><p class="workload-profile-hash">${escape(profile.source_view_sha256)}</p><p>Checksums bind content; they do not authenticate publishers or approve operations.</p><ul>${profile.limitations.map(value=>`<li>${escape(value)}</li>`).join('')}</ul></details>`;
}
