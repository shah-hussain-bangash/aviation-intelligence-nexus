"""Point-in-time origin-day workload features; explicit synthetic CLI, no fitting or inference."""
import argparse
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re

from pipelines.synthetic_ingestion import host
from rag.semantic_review import canonical, new_output, require

ROW_FIELDS={'data_kind','airport','service_date','window_start_utc','window_end_utc','available_at_utc',
            'completed_departures','delayed_departures','coverage_complete','source_ref','source_sha256'}
REQUEST_FIELDS={'data_kind','airport','target_date','target_start_utc','issued_at_utc'}
KINDS=('synthetic','historical_us_research')


def utc(value):
    require(isinstance(value,str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z',value),'Explicit UTC seconds required')
    return datetime.strptime(value,'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)


def day(value):
    require(isinstance(value,str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}',value),'ISO service date required')
    return date.fromisoformat(value)


def identity(value):
    require(value.get('data_kind') in KINDS and isinstance(value.get('airport'),str)
            and re.fullmatch('[A-Z]{3}',value['airport']),'Labelled airport scope required')


def validate_row(value):
    require(isinstance(value,dict) and set(value)==ROW_FIELDS,'Observation fields changed');identity(value)
    service=day(value['service_date']);start=utc(value['window_start_utc']);end=utc(value['window_end_utc']);available=utc(value['available_at_utc'])
    require(timedelta(hours=23)<=end-start<=timedelta(hours=25) and available>=end
            and abs((start.date()-service).days)<=1,'Closed daily window and later availability required')
    require(type(value['completed_departures']) is int and type(value['delayed_departures']) is int
            and 0<=value['delayed_departures']<=value['completed_departures']<=1_000_000,'Valid conditional departure counts required')
    require(type(value['coverage_complete']) is bool and isinstance(value['source_ref'],str) and 1<=len(value['source_ref'])<=200
            and isinstance(value['source_sha256'],str) and re.fullmatch('[a-f0-9]{64}',value['source_sha256']),'Coverage and source identity required')
    return service,start,end,available


def build_features(observations,request):
    require(isinstance(request,dict) and set(request)==REQUEST_FIELDS,'Forecast request fields changed');identity(request)
    target=day(request['target_date']);target_start=utc(request['target_start_utc']);issued=utc(request['issued_at_utc'])
    require(issued<target_start and target.toordinal()>8 and abs((target_start.date()-target).days)<=1,'Valid future target window and history range required')
    require(isinstance(observations,list) and len(observations)<=10_000,'Bounded observations required')
    seen=set();windows={};eligible={};excluded={k:0 for k in ('other_airport','target_or_future_day','outside_history_window','window_not_closed','published_after_issue','incomplete_coverage')}
    parsed=[]
    for row in observations:
        service,start,end,available=validate_row(row)
        require(row['data_kind']==request['data_kind'],'Synthetic and historical scopes must not mix')
        key=(row['airport'],service)
        require(key not in seen,'Duplicate origin-day observation');seen.add(key)
        windows.setdefault(row['airport'],[]).append((service,start,end));parsed.append((row,service,end,available))
    for values in windows.values():
        values.sort()
        require(all(a[2]<=b[1] for a,b in zip(values,values[1:])),'Overlapping or reversed day windows')
    for row,service,end,available in parsed:
        reason=None
        if row['airport']!=request['airport']:reason='other_airport'
        elif service>=target:reason='target_or_future_day'
        elif (target-service).days>8:reason='outside_history_window'
        elif end>issued:reason='window_not_closed'
        elif available>issued:reason='published_after_issue'
        elif not row['coverage_complete']:reason='incomplete_coverage'
        if reason:excluded[reason]+=1
        else:eligible[service]=row
    def lag(offset):
        row=eligible.get(target-timedelta(days=offset))
        return row['delayed_departures'] if row is not None else None
    history=[target-timedelta(days=offset) for offset in range(2,9)]
    missing=[value.isoformat() for value in history if value not in eligible]
    mean=sum(eligible[value]['delayed_departures'] for value in history)/7 if not missing else None
    return {'format':'ain-origin-workload-features-v1','data_kind':request['data_kind'],'request':dict(request),
            'features':{'target_weekday':target.weekday(),'lag_1_delayed':lag(1),'lag_2_delayed':lag(2),
                        'lag_7_delayed':lag(7),'closed_days_2_to_8_mean':mean,'closed_history_days':7-len(missing)},
            'naive_baselines':{'two_days_ago_count':lag(2),'same_weekday_last_week_count':lag(7)},
            'missing_closed_history_dates':missing,'exclusions':excluded,
            'lineage':[{'service_date':value.isoformat(),'source_ref':row['source_ref'],'source_sha256':row['source_sha256'],
                        'row_sha256':hashlib.sha256(canonical(row)).hexdigest()} for value,row in sorted(eligible.items())],
            'model_fitted':False,'evaluation_performed':False,'operational_approval':False,'production_ready':False,
            'scope':'Historical US or explicitly synthetic origin-day counts for completed non-diverted departures delayed at least 15 minutes; not staffing demand or a UAE operational forecast'}


def synthetic_fixture():
    target=date(2025,1,10);rows=[]
    def timestamp(value):return value.strftime('%Y-%m-%dT%H:%M:%SZ')
    for offset in range(9):
        service=target-timedelta(days=offset);start=datetime.combine(service,datetime.min.time(),tzinfo=timezone.utc);end=start+timedelta(days=1)
        row={'data_kind':'synthetic','airport':'AAA','service_date':service.isoformat(),
             'window_start_utc':timestamp(start),'window_end_utc':timestamp(end),'available_at_utc':timestamp(end+timedelta(hours=2)),
             'completed_departures':100,'delayed_departures':offset,'coverage_complete':True,
             'source_ref':'SYNTHETIC UTC-window fixture; no real airport or publication timing'}
        row['source_sha256']=hashlib.sha256(canonical(row)).hexdigest();rows.append(row)
    request={'data_kind':'synthetic','airport':'AAA','target_date':target.isoformat(),
             'target_start_utc':'2025-01-10T00:00:00Z','issued_at_utc':'2025-01-09T23:00:00Z'}
    return {'observations':rows,'request':request}


def prepare_fixture(output):
    host();fixture=synthetic_fixture();features=build_features(**fixture)
    target=new_output(output);target.mkdir(exist_ok=False)
    for name,value in [('fixture.json',fixture),('features.json',features)]:
        (target/name).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    return {'output':str(target),'data_kind':'synthetic','closed_history_days':features['features']['closed_history_days'],
            'lag_1_unavailable':features['features']['lag_1_delayed'] is None,
            'model_fitted':False,'evaluation_performed':False,'production_ready':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--synthetic-fixture',action='store_true',required=True)
    parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    print(json.dumps(prepare_fixture(args.output),indent=2))


if __name__=='__main__':main()
