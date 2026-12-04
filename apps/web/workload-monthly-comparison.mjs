import {canonical,sha256} from './scoped-review-contract.mjs';
import {dateIntervalForWorkload} from './workload-profile.mjs';

const labels=['January','February','March','April','May','June','July','August','September','October','November','December'];
const require=(condition,message)=>{if(!condition)throw new Error(message);};
const close=(a,b)=>a===null||b===null?a===b:Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<=1e-12;
const integer=value=>Number.isSafeInteger(value)&&value>=0;
const fraction=(delayed,completed)=>completed?delayed/completed:null;
const monthOrdinal=period=>{const [year,month]=period.split('-').map(Number);return year*12+month-1;};
const count=value=>new Intl.NumberFormat('en-US').format(value);
const pct=value=>value===null?'Unavailable':`${(100*value).toFixed(2)}%`;
const pp=value=>value===null?'Unavailable':`${value>0?'+':''}${value.toFixed(2)} pp`;
const escape=value=>String(value).replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
const intervalKeys=['method','cluster_unit','eligible_day_clusters','replicates','seed','percentile_range','lower','upper','population_or_significance_claim','status','minimum_day_clusters'];
function validateInterval(value,eligibleDays){
  require(value&&Object.keys(value).sort().join('|')===intervalKeys.sort().join('|'),'Invalid monthly date range');
  require(value.method==='service_date_cluster_percentile_bootstrap'&&value.cluster_unit==='eligible_service_date'&&value.eligible_day_clusters===eligibleDays&&value.replicates===1000&&value.seed===42&&JSON.stringify(value.percentile_range)==='[2.5,97.5]'&&value.minimum_day_clusters===7&&value.population_or_significance_claim===false,'Invalid monthly date range scope');
  if(eligibleDays<7)require(value.status==='insufficient_day_clusters'&&value.lower===null&&value.upper===null,'Invalid unavailable monthly date range');
  else require(value.status==='estimated'&&Number.isFinite(value.lower)&&Number.isFinite(value.upper)&&value.lower>=0&&value.upper<=1&&value.lower<=value.upper,'Invalid estimated monthly date range');
  return value;
}
function sameInterval(actual,expected){return Object.keys(actual).length===Object.keys(expected).length&&Object.keys(expected).every(key=>key==='lower'||key==='upper'?close(actual[key],expected[key]):JSON.stringify(actual[key])===JSON.stringify(expected[key]));}

export function validateMonthlyComparison(value){
  const keys=['format','airport','data_kind','reference_period','first_period','last_period','missing_periods','months','aggregate','comparison_kind','retrospective_only','model_fitted','forecast_performance_evaluated','causal_effect_estimated','source_rights_verified','calendar_authority_verified','receipt_authenticated','production_ready','limitations'];
  require(value&&typeof value==='object'&&!Array.isArray(value)&&Object.keys(value).sort().join('|')===keys.sort().join('|'),'Invalid comparison shape');
  require(value.format==='ain-workload-monthly-comparison-v1'&&/^[A-Z]{3}$/.test(value.airport),'Invalid comparison identity');
  require(['synthetic','historical_us_research'].includes(value.data_kind),'Invalid data scope');
  require(value.comparison_kind==='observed_monthly_cohort_changes'&&value.retrospective_only===true&&['model_fitted','forecast_performance_evaluated','causal_effect_estimated','source_rights_verified','calendar_authority_verified','receipt_authenticated','production_ready'].every(key=>value[key]===false),'Invalid research qualification');
  require(Array.isArray(value.months)&&value.months.length>=2&&value.months.length<=12,'Invalid month count');
  const sourceKeys=['run_id','archive_sha256','receipt_sha256','calendar_file_sha256','declared_source_url'];
  let reported=0,calendar=0,eligibleDays=0,excluded=0,completed=0,delayed=0,previous=-1;
  for(const row of value.months){
    require(row&&typeof row==='object'&&/^\d{4}-(0[1-9]|1[0-2])$/.test(row.period),'Invalid month period');
    const ordinal=monthOrdinal(row.period);require(ordinal>previous,'Periods must be unique and ordered');previous=ordinal;
    const [year,month]=row.period.split('-').map(Number);
    require(row.source_view_sha256?.match(/^[a-f0-9]{64}$/),'Invalid source-view hash');
    require(row.source&&Object.keys(row.source).sort().join('|')===sourceKeys.sort().join('|'),'Invalid source reference');
    require(/^[a-f0-9]{32}$/.test(row.source.run_id)&&['archive_sha256','receipt_sha256','calendar_file_sha256'].every(key=>/^[a-f0-9]{64}$/.test(row.source[key])),'Invalid source identity');
    require(row.source.declared_source_url===`https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_${year}_${month}.zip`,'Unexpected source');
    for(const key of ['reported_records','calendar_days','eligible_days','excluded_days','observed_completed_departures','delayed_departures'])require(integer(row[key]),`Invalid ${key}`);
    const days=new Date(Date.UTC(year,month,0)).getUTCDate();
    require(row.calendar_days===days&&row.eligible_days+row.excluded_days===days&&row.delayed_departures<=row.observed_completed_departures&&row.observed_completed_departures<=row.reported_records,'Inconsistent monthly counts');
    validateInterval(row.overall_delay_fraction_interval,row.eligible_days);
    require(close(row.pooled_delay_fraction,fraction(row.delayed_departures,row.observed_completed_departures)),'Inconsistent pooled rate');
    require(row.mean_daily_delay_fraction===null||(Number.isFinite(row.mean_daily_delay_fraction)&&row.mean_daily_delay_fraction>=0&&row.mean_daily_delay_fraction<=1),'Invalid daily mean');
    require(row.delta_vs_reference_percentage_points===null||Number.isFinite(row.delta_vs_reference_percentage_points),'Invalid reference difference');
    require(row.relative_change_vs_reference===null||Number.isFinite(row.relative_change_vs_reference),'Invalid relative change');
    reported+=row.reported_records;calendar+=row.calendar_days;eligibleDays+=row.eligible_days;excluded+=row.excluded_days;completed+=row.observed_completed_departures;delayed+=row.delayed_departures;
  }
  require(value.first_period===value.months[0].period&&value.last_period===value.months.at(-1).period,'Inconsistent comparison range');
  require(value.months.some(row=>row.period===value.reference_period),'Reference month missing');
  const periods=new Set(value.months.map(row=>row.period));const missing=[];
  for(let current=monthOrdinal(value.first_period);current<=monthOrdinal(value.last_period);current++){const year=Math.floor(current/12),month=current%12+1,period=`${String(year).padStart(4,'0')}-${String(month).padStart(2,'0')}`;if(!periods.has(period))missing.push(period);}
  require(JSON.stringify(value.missing_periods)===JSON.stringify(missing),'Missing-month list inconsistent');
  const aggregate=value.aggregate;require(aggregate&&Object.keys(aggregate).sort().join('|')===['reported_records','calendar_days','eligible_days','excluded_days','eligible_observed_completed_departures','eligible_delayed_departures','pooled_delay_fraction'].sort().join('|'),'Invalid aggregate');
  require(aggregate.reported_records===reported&&aggregate.calendar_days===calendar&&aggregate.eligible_days===eligibleDays&&aggregate.excluded_days===excluded&&aggregate.eligible_observed_completed_departures===completed&&aggregate.eligible_delayed_departures===delayed&&close(aggregate.pooled_delay_fraction,fraction(delayed,completed)),'Aggregate does not match months');
  const reference=value.months.find(row=>row.period===value.reference_period),baseline=reference.pooled_delay_fraction;
  for(const row of value.months){const delta=row.pooled_delay_fraction===null||baseline===null?null:100*(row.pooled_delay_fraction-baseline);const relative=delta===null||baseline===null||baseline<=0?null:(delta/100)/baseline;require(close(row.delta_vs_reference_percentage_points,delta)&&close(row.relative_change_vs_reference,relative),'Reference comparison arithmetic mismatch');}
  require(Array.isArray(value.limitations)&&value.limitations.length>=4&&value.limitations.every(item=>typeof item==='string'),'Missing limitations');
  return value;
}

export async function matchMonthlyComparisonToWorkload(value,workload){
  validateMonthlyComparison(value);
  require(workload&&value.airport===workload.airport&&value.data_kind===workload.data_kind,'Comparison scope differs from displayed counts');
  const month=value.months.find(row=>row.period===workload.period);require(month,'Displayed month is not in the retained comparison');
  const analystView={...workload};delete analystView.admin_evidence;
  require(month.source_view_sha256===await sha256(analystView)&&canonical(month.source)===canonical(workload.source),'Comparison source does not match the displayed workload');
  const eligible=workload.daily.filter(row=>row.coverage_complete&&row.observed_completed_departures>0);
  const completed=eligible.reduce((sum,row)=>sum+row.observed_completed_departures,0),delayed=eligible.reduce((sum,row)=>sum+row.delayed_departures,0);
  require(month.reported_records===workload.totals.reported_records&&month.calendar_days===workload.daily.length&&month.eligible_days===eligible.length&&month.excluded_days===workload.daily.length-eligible.length&&month.observed_completed_departures===completed&&month.delayed_departures===delayed,'Comparison counts do not match the displayed workload');
  require(sameInterval(month.overall_delay_fraction_interval,dateIntervalForWorkload(workload)),'Monthly date range does not match the displayed dates');
  return value;
}

export function renderMonthlyComparison(value){
  const data=validateMonthlyComparison(value),reference=escape(data.reference_period);
  return `<div class="workload-profile-heading"><span class="research-badge">${data.data_kind==='synthetic'?'Synthetic comparison':'Historical research comparison'}</span><h4>Month-by-month workload</h4><p>Five-month view of retained ${escape(data.airport)} monthly cohorts. Reference month: ${reference}. Differences are descriptive.</p></div>
  <div class="workload-rate-grid"><article><span>Combined observed delay rate</span><strong>${pct(data.aggregate.pooled_delay_fraction)}</strong><small>${count(data.aggregate.eligible_delayed_departures)} of ${count(data.aggregate.eligible_observed_completed_departures)} eligible completed departures</small></article><article><span>Eligible archive days</span><strong>${count(data.aggregate.eligible_days)} <small>/ ${count(data.aggregate.calendar_days)}</small></strong><small>${count(data.aggregate.excluded_days)} days excluded from monthly rates</small></article></div>
  <div class="research-table workload-comparison-table" tabindex="0" role="region" aria-label="Scrollable monthly workload comparison"><table><caption>Observed monthly rates · differences use percentage points</caption><thead><tr><th scope="col">Month</th><th scope="col">Reported</th><th scope="col">Eligible completed</th><th scope="col">Delayed ≥15 min</th><th scope="col">Pooled rate</th><th scope="col">Mean daily rate</th><th scope="col">Date range within month</th><th scope="col">vs ${reference}</th></tr></thead><tbody>${data.months.map(row=>`<tr><th scope="row">${escape(labels[Number(row.period.slice(5))-1])} ${escape(row.period.slice(0,4))}${row.period===data.reference_period?' · reference':''}</th><td>${count(row.reported_records)}</td><td>${count(row.observed_completed_departures)}</td><td>${count(row.delayed_departures)}</td><td>${pct(row.pooled_delay_fraction)}</td><td>${pct(row.mean_daily_delay_fraction)}</td><td>${row.overall_delay_fraction_interval.status==='estimated'?`${pct(row.overall_delay_fraction_interval.lower)}–${pct(row.overall_delay_fraction_interval.upper)}`:'Unavailable'}</td><td>${row.period===data.reference_period?'Reference':pp(row.delta_vs_reference_percentage_points)}</td></tr>`).join('')}</tbody></table></div>
  <p class="workload-definition">The date range uses 1,000 whole-date resamples and requires at least seven eligible dates. It describes variation within each selected month; it does not test differences between months or establish population confidence. Reported rows cover selected archive subsets. Monthly counts can reflect different traffic volumes, reporting coverage and calendar lengths. Missing months are not interpolated. This comparison is not a trend model, forecast, significance test or cause assessment.</p>
  <details class="workload-details"><summary>Comparison source hashes and limitations</summary><ul>${data.months.map(row=>`<li>${escape(row.period)} · intake ${escape(row.source.run_id)} · source-view SHA-256 ${escape(row.source_view_sha256)}</li>`).join('')}</ul><ul>${data.limitations.map(item=>`<li>${escape(item)}</li>`).join('')}</ul><p>Source digests bind the saved metadata; they do not authenticate publishers, verify rights or approve operations.</p></details>`;
}
