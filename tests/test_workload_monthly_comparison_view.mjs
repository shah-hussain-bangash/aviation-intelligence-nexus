import test from 'node:test';
import assert from 'node:assert/strict';
import {validateMonthlyComparison,renderMonthlyComparison} from '../apps/web/workload-monthly-comparison.mjs';

function fixture(){
  const months=[['2025-01',10,1],['2025-02',20,4]].map(([period,reported,delayed],index)=>{
    const [year,month]=period.split('-').map(Number),calendarDays=new Date(Date.UTC(year,month,0)).getUTCDate(),observed=reported*calendarDays,late=delayed*calendarDays;
    return {period,source_view_sha256:String(index+1).repeat(64),source:{run_id:String(index+1).repeat(32),archive_sha256:String(index+3).repeat(64),receipt_sha256:String(index+5).repeat(64),calendar_file_sha256:String(index+7).repeat(64),declared_source_url:`https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_${year}_${month}.zip`},reported_records:observed,calendar_days:calendarDays,eligible_days:calendarDays,excluded_days:0,observed_completed_departures:observed,delayed_departures:late,pooled_delay_fraction:late/observed,mean_daily_delay_fraction:late/observed,overall_delay_fraction_interval:{method:'service_date_cluster_percentile_bootstrap',cluster_unit:'eligible_service_date',eligible_day_clusters:calendarDays,replicates:1000,seed:42,percentile_range:[2.5,97.5],lower:late/observed,upper:late/observed,population_or_significance_claim:false,status:'estimated',minimum_day_clusters:7},delta_vs_reference_percentage_points:index?10:0,relative_change_vs_reference:index?1:0};
  });
  return {format:'ain-workload-monthly-comparison-v1',airport:'AAA',data_kind:'synthetic',reference_period:'2025-01',first_period:'2025-01',last_period:'2025-02',missing_periods:[],months,aggregate:{reported_records:870,calendar_days:59,eligible_days:59,excluded_days:0,eligible_observed_completed_departures:870,eligible_delayed_departures:143,pooled_delay_fraction:143/870},comparison_kind:'observed_monthly_cohort_changes',retrospective_only:true,model_fitted:false,forecast_performance_evaluated:false,causal_effect_estimated:false,source_rights_verified:false,calendar_authority_verified:false,receipt_authenticated:false,production_ready:false,limitations:['Subset coverage only.','Not a forecast.','No causal analysis.','No significance test.']};
}

test('monthly comparison checks source identity, denominator totals and reference differences',()=>{const value=validateMonthlyComparison(fixture());const html=renderMonthlyComparison(value);assert.match(html,/Synthetic comparison/);assert.match(html,/January 2025 · reference/);assert.match(html,/\+10\.00 pp/);assert.match(html,/870/);assert.match(html,/not a trend model/);assert.equal((html.match(/<tr>/g)||[]).length,3);});

test('monthly comparison refuses altered provenance, rates, totals, period gaps and unsupported claims',()=>{
  for(const mutate of [x=>x.months[0].source.archive_sha256='x',x=>x.months[1].pooled_delay_fraction=.3,x=>x.aggregate.eligible_delayed_departures++,x=>x.missing_periods=['2025-02'],x=>x.model_fitted=true,x=>x.private_path='secret']){const value=fixture();mutate(value);assert.throws(()=>validateMonthlyComparison(value));}
});

test('month table and source limitations are escaped',()=>{const value=fixture();value.limitations.push('<img src=x onerror=bad>');const html=renderMonthlyComparison(value);assert.match(html,/&lt;img/);assert.doesNotMatch(html,/<img/);});
