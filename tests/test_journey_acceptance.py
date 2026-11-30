import copy
import hashlib
import json
from pathlib import Path
import unittest
from uuid import uuid4

from pipelines import journey_acceptance as acceptance
from tests import test_case_usefulness as fixture_review


class JourneyAcceptanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture_review.CaseUsefulnessTests.setUpClass.__func__(cls)
        # Deliberately simulated metadata for validator tests; no provider/inference execution.
        cls.receipt.update({name:True for name in acceptance.LIVE_FIELDS})
        cls.receipt.update({name:False for name in acceptance.FIXTURE_FIELDS})
        cls.receipt.update(primary_database_accessed=False,deployment_performed=False)
        cls.report=cls.root/'fixture/report.json';cls.report.write_text(json.dumps(cls.receipt),encoding='utf-8')
        cls.pin=hashlib.sha256(cls.report.read_bytes()).hexdigest()

    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()

    def prepare(self):
        target=self.root/'reviews'/uuid4().hex
        result=acceptance.prepare(self.report,self.pin,target)
        packet=json.loads((target/'packet.json').read_bytes());value=json.loads((target/'annotations.json').read_bytes())
        return result,packet,value,target

    def test_five_components_are_exported_readonly_with_blank_ratings(self):
        source=self.root/'fixture/research-cases.sqlite3';before=hashlib.sha256(source.read_bytes()).hexdigest()
        result,packet,value,target=self.prepare()
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),before)
        self.assertEqual([r['id'] for r in value['components']],list(acceptance.COMPONENTS))
        self.assertTrue(all(r['scope_clear']==r['useful']=='' and not r['evidence_checked'] for r in value['components']))
        self.assertEqual(acceptance.assess(packet,result['packet_sha256'],value)['status'],'pending')
        text=(target/'workflow-review.txt').read_text(encoding='utf-8')
        self.assertIn('SYNTHETIC',text);self.assertIn('DOCUMENT_ANSWERS',text);self.assertIn('SYNTHETIC_GATE_PROPOSALS',text)

    def test_changed_component_and_missing_inventory_are_rejected(self):
        _,packet,_,_=self.prepare()
        for mutate in (lambda p:p['document_answers'][0].update(question='Changed question'),
                       lambda p:p['gate_proposals'][0].update(proposal_sha256='0'*64),
                       lambda p:p.update(document_answers=[]),
                       lambda p:p['agent_packet']['receipt'].update(prediction_fixture=True),
                       lambda p:p.update(production_ready=True)):
            changed=copy.deepcopy(packet);mutate(changed)
            with self.assertRaises(ValueError):acceptance.validate_packet(changed)

    def test_wrong_pin_and_existing_output_are_preserved(self):
        target=self.root/'reviews'/uuid4().hex
        with self.assertRaises(ValueError):acceptance.prepare(self.report,'0'*64,target)
        self.assertFalse(target.exists())
        _,_,_,target=self.prepare();before={p.name:p.read_bytes() for p in target.iterdir()}
        with self.assertRaises(ValueError):acceptance.prepare(self.report,self.pin,target)
        self.assertEqual(before,{p.name:p.read_bytes() for p in target.iterdir()})

    def test_assessment_is_exactly_bound_and_strictly_typed(self):
        result,packet,value,_=self.prepare()
        for mutate in (lambda v:v.update(packet_sha256='0'*64),lambda v:v.update(own_assessment=1),
                       lambda v:v['components'][0].update(snapshot_sha256='0'*64),
                       lambda v:v['components'][0].update(evidence_checked=1),lambda v:v.update(components=[])):
            changed=copy.deepcopy(value);mutate(changed)
            with self.assertRaises(ValueError):acceptance.assess(packet,result['packet_sha256'],changed)

    def test_positive_negative_uncertain_and_incomplete_are_unsigned(self):
        result,packet,value,_=self.prepare();pin=result['packet_sha256']
        value.update(reviewer_label='SYNTHETIC TEST',own_assessment=True,workflow_useful='yes')
        for row in value['components']:row.update(evidence_checked=True,scope_clear='yes',useful='yes')
        status=acceptance.assess(packet,pin,value)
        self.assertEqual(status['status'],'declared_useful_research_journey')
        self.assertFalse(status['human_identity_verified']);self.assertFalse(status['production_ready'])
        value['components'][0]['useful']='no'
        self.assertEqual(acceptance.assess(packet,pin,value)['status'],'declared_needs_revision')
        value['components'][0]['useful']='uncertain'
        self.assertEqual(acceptance.assess(packet,pin,value)['status'],'pending')
        value['components'][0]['useful']='yes';value['components'][0]['evidence_checked']=False
        self.assertEqual(acceptance.assess(packet,pin,value)['status'],'pending')
