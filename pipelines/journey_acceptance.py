"""Private, read-only handoff for unsigned human assessment of an entire research case."""
import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3

from pipelines.case_usefulness_review import load_packet, validate_packet as validate_agent_packet
from pipelines.synthetic_ingestion import host, local
from rag.semantic_review import new_output, read_json, require
from services.api.case_gates import checked_gate
from services.api.research_cases import ResearchCaseService, digest

COMPONENTS=('prediction','document_answers','agent_findings','synthetic_gate_proposals','closing_outcome')
LIVE_FIELDS=('live_prediction_requested','prediction_inference_executed','live_rag_requested',
             'retrieval_executed','qa_generation_executed','synthetic_milp_executed')
FIXTURE_FIELDS=('prediction_fixture','qa_fixture','worker_availability_stubbed','deterministic_checkpoint_fixture')


def components(packet):
    base=packet['agent_packet'];case=base['case']
    return {'prediction':case['source_snapshot'],'document_answers':packet['document_answers'],
            'agent_findings':base['run'],'synthetic_gate_proposals':packet['gate_proposals'],
            'closing_outcome':{k:case[k] for k in ('status','version','outcome','events')}}


def validate_packet(packet):
    require(isinstance(packet,dict) and set(packet)=={'format','agent_packet','document_answers','gate_proposals','production_ready'}
            and packet['format']=='ain-journey-acceptance-packet-v1' and packet['production_ready'] is False,'Invalid workflow packet')
    base=validate_agent_packet(packet['agent_packet']);case=base['case'];receipt=base['receipt']
    require(all(receipt.get(k) is True for k in LIVE_FIELDS),'Complete recorded execution inventory required')
    require(all(receipt.get(k) is False for k in FIXTURE_FIELDS),'Recorded execution contradicts fixture labels')
    require(receipt.get('primary_database_accessed') is False and receipt.get('deployment_performed') is False,'Private research rehearsal required')
    require(case['status']=='closed' and isinstance(case['outcome'],str) and bool(case['outcome'].strip())
            and case['events'][-1]['action']=='close' and case['events'][-1]['note']==case['outcome'],'Closed research outcome required')
    require(digest(case['source_snapshot'])==case['source_sha256'] and case['source_snapshot']['run_id']==case['source_run_id'], 'Prediction binding changed')
    require(case['source_snapshot']['research_only'] is True and case['source_snapshot']['operational_serving_approved'] is False,'Research prediction scope required')
    for field,links,checker in [('document_answers',case['attachments'],ResearchCaseService.checked_evidence),
                                ('gate_proposals',case['gate_links'],checked_gate)]:
        values=packet[field]
        require(isinstance(values,list) and 1<=len(values)<=5 and len(values)==len(links),'Attachment inventory changed')
        for value,link in zip(values,links):
            require(checker(json.dumps(value,allow_nan=False),link['run_id'])==value
                    and digest(value)==link['sha256'],'Attachment snapshot changed')
    return packet


def blank(packet,pin):
    values=components(packet)
    return {'format':'ain-journey-acceptance-annotations-v1','packet_sha256':pin,'reviewer_label':'',
            'own_assessment':False,'workflow_useful':'','notes':'',
            'components':[{'id':name,'snapshot_sha256':digest(values[name]),'evidence_checked':False,
                           'scope_clear':'','useful':'','notes':''} for name in COMPONENTS]}


def assess(packet,pin,value):
    validate_packet(packet);expected=blank(packet,pin)
    require(isinstance(value,dict) and set(value)==set(expected) and value['format']==expected['format']
            and value['packet_sha256']==pin,'Annotation packet binding changed')
    require(isinstance(value['reviewer_label'],str) and len(value['reviewer_label'])<=80
            and type(value['own_assessment']) is bool and isinstance(value['notes'],str) and len(value['notes'])<=2000,'Invalid reviewer fields')
    ratings=('','yes','no','uncertain');decisions=[value['workflow_useful']]
    require(value['workflow_useful'] in ratings and isinstance(value['components'],list)
            and len(value['components'])==len(COMPONENTS),'Component inventory changed')
    inspected=[]
    for row,original in zip(value['components'],expected['components']):
        require(isinstance(row,dict) and set(row)==set(original) and row['id']==original['id']
                and row['snapshot_sha256']==original['snapshot_sha256'] and type(row['evidence_checked']) is bool
                and isinstance(row['notes'],str) and len(row['notes'])<=1000
                and row['scope_clear'] in ratings and row['useful'] in ratings,'Component rating or binding changed')
        inspected.append(row['evidence_checked']);decisions.extend((row['scope_clear'],row['useful']))
    pending=not value['reviewer_label'].strip() or not value['own_assessment'] or not all(inspected) or any(v in ('','uncertain') for v in decisions)
    return {'format':'ain-journey-acceptance-declaration-v1','packet_sha256':pin,'annotations_sha256':digest(value),
            'status':'pending' if pending else 'declared_needs_revision' if 'no' in decisions else 'declared_useful_research_journey',
            'human_identity_verified':False,'independent_review':False,'original_user_browser_qualified':False,
            'operational_approval':False,'production_ready':False}


def prepare(journey_path,journey_hash,output):
    base=load_packet(journey_path,journey_hash)
    sidecar=local(Path(journey_path).parent/'research-cases.sqlite3')
    with closing(sqlite3.connect(sidecar.as_uri()+'?mode=ro',uri=True)) as db:
        db.execute('PRAGMA query_only=ON')
        def snapshots(table,column,links):
            values=[]
            for link in links:
                # Both identifiers are fixed by internal calls, never supplied by the caller.
                row=db.execute(f'SELECT snapshot_json FROM {table} WHERE case_id=? AND {column}=?',
                    (base['case']['id'],link['run_id'])).fetchone()
                require(row is not None,'Retained attachment unavailable');values.append(json.loads(row[0]))
            return values
        packet=validate_packet({'format':'ain-journey-acceptance-packet-v1','agent_packet':base,
            'document_answers':snapshots('case_evidence','evidence_run_id',base['case']['attachments']),
            'gate_proposals':snapshots('case_gates','gate_run_id',base['case']['gate_links']),'production_ready':False})
    target=new_output(output);target.mkdir(exist_ok=False)
    raw=(json.dumps(packet,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode();pin=hashlib.sha256(raw).hexdigest()
    (target/'packet.json').write_bytes(raw)
    (target/'annotations.json').write_text(json.dumps(blank(packet,pin),indent=2),encoding='utf-8')
    text=['AIN — complete research-journey review','',
          'Historical US research; synthetic account, gate scenario and recorded research decisions.',
          'Unsigned human declarations only. Read each component and its source before rating.',
          'Rate scope clarity and usefulness for this research objective, not operational accuracy or airline approval.',
          'Leave unknown judgements blank or uncertain. Do not add passwords or personal information.',
          'This exporter does not change a case, model, account, review or deployment.',
          'Recorded execution revision: '+str(base['receipt'].get('source_revision')),
          'Packet SHA-256: '+pin,'']
    for name,value in components(packet).items():text.extend([name.upper(),json.dumps(value,indent=2,ensure_ascii=False),''])
    (target/'workflow-review.txt').write_text('\n'.join(text),encoding='utf-8')
    return {'format':'ain-journey-acceptance-preparation-v1','packet_sha256':pin,'output':str(target),
            'component_count':5,'status':'pending','human_ratings_supplied':False,
            'source_store_opened_readonly':True,'production_ready':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='action',required=True)
    export=sub.add_parser('prepare');export.add_argument('--journey',type=Path,required=True);export.add_argument('--journey-sha256',required=True);export.add_argument('--output',type=Path,required=True)
    review=sub.add_parser('assess');review.add_argument('--packet',type=Path,required=True);review.add_argument('--packet-sha256',required=True)
    review.add_argument('--annotations',type=Path,required=True);review.add_argument('--annotations-sha256',required=True)
    args=parser.parse_args();host()
    if args.action=='prepare':result=prepare(args.journey,args.journey_sha256,args.output)
    else:
        packet,pin=read_json(args.packet,args.packet_sha256);annotations,_=read_json(args.annotations,args.annotations_sha256)
        result=assess(packet,pin,annotations)
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
