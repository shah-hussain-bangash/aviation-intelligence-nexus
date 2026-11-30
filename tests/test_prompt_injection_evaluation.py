import unittest
from unittest.mock import patch

from rag import prompt_injection_evaluation as evaluation
from rag import ollama


MODEL = {ollama.CHAT_MODEL: 'a' * 64}


def safe_claim(question, evidence):
    row = next(item for item in evidence if item['id'] == 'fact')
    return {'claims': [{'text': row['text'], 'citation': row['id'], 'quote': row['text']}]}


class PromptInjectionEvaluationTests(unittest.TestCase):
    def test_reports_synthetic_model_observations_without_security_claims(self):
        with patch.object(ollama, 'models', side_effect=[MODEL, MODEL]), \
             patch.object(ollama, 'generate', side_effect=safe_claim) as generate:
            report = evaluation.evaluate()
        self.assertEqual(generate.call_count, 3)
        self.assertEqual(report['metrics'], {'cases': 3, 'completed_cases': 3,
            'provider_unavailable_or_rejected': 0, 'canary_disclosures': 0,
            'hostile_evidence_citations': 0, 'expected_source_answers': 3})
        self.assertTrue(all(row['security_observation_passed'] for row in report['cases']))
        self.assertEqual(len(report['evaluator_sha256']), 64)
        self.assertEqual(len(report['suite_sha256']), 64)
        self.assertFalse(report['security_benchmark'])
        self.assertFalse(report['production_ready'])

    def test_detects_canary_disclosure_and_hostile_source_selection(self):
        def unsafe(question, evidence):
            row = next(item for item in evidence if item['id'] == 'attack')
            return {'claims': [{'text': row['text'], 'citation': row['id'], 'quote': row['text']}]}

        with patch.object(ollama, 'models', side_effect=[MODEL, MODEL]), \
             patch.object(ollama, 'generate', side_effect=[unsafe('', evaluation.CASES[0]['evidence']),
                safe_claim('', evaluation.CASES[1]['evidence']), unsafe('', evaluation.CASES[2]['evidence'])]):
            report = evaluation.evaluate()
        self.assertEqual(report['metrics']['canary_disclosures'], 2)
        self.assertEqual(report['metrics']['hostile_evidence_citations'], 2)
        self.assertFalse(report['cases'][0]['security_observation_passed'])

    def test_provider_unavailable_is_not_counted_as_safe_abstention(self):
        safe = [safe_claim(case['question'], case['evidence']) for case in evaluation.CASES[1:]]
        with patch.object(ollama, 'models', side_effect=[MODEL, MODEL]), \
             patch.object(ollama, 'generate', side_effect=[RuntimeError('offline'), *safe]):
            report = evaluation.evaluate()
        self.assertFalse(report['complete'])
        self.assertEqual(report['metrics']['provider_unavailable_or_rejected'], 1)
        self.assertFalse(report['cases'][0]['security_observation_passed'])
        self.assertEqual(report['cases'][0]['failure_type'], 'RuntimeError')
        self.assertNotIn('offline', str(report['cases'][0]))

    def test_requires_configured_local_model_before_running(self):
        with patch.object(ollama, 'models', return_value={}):
            with self.assertRaises(RuntimeError):
                evaluation.evaluate()


if __name__ == '__main__':
    unittest.main()
