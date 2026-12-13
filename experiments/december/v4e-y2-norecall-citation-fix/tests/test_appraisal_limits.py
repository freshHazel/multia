import copy
import json
import unittest

from backend.peer_choice.appraisal_v2 import contract, evaluate
from backend.peer_choice.model import enum, fields, validate


class AppraisalLimits(unittest.TestCase):
    def setUp(self):
        ctx = dict(source_id='226', source=dict(text='C02 has labs. C02 has exams.',
                   source_type='peer statement', course='C02'), eligible=['C02'], evidence_gate=True)
        schema, _ = contract(ctx, ['grade'])
        self.req = dict(messages=[{}, dict(content=json.dumps(ctx))], schema=schema,
                        appraisal_validation_revision=4)
        self.claim = dict(stance='accept', action='update', course='C02', dimension='grade',
                          target_value=0.5, confidence=0.5, evidence_ids=['226:2', '226:1', '226:2'])
        self.response = dict(claims=[self.claim], leaning='C02', reason='labs', questions=[])

    def test_order_and_raw_receipt(self):
        original = copy.deepcopy(self.response)
        result = evaluate(self.req, self.response, 1)
        row, = result['claims']
        self.assertTrue(row['adopted'])
        self.assertEqual(row['evidence_ids'], ['226:2', '226:1'])
        self.assertEqual(row['deduplicated_ids'], 1)
        self.assertEqual(row['raw_evidence_ids'], original['claims'][0]['evidence_ids'])
        self.assertEqual(self.response, original)

    def test_foreign_id_is_still_invalid(self):
        self.claim['evidence_ids'] = ['226:1', '999:9']
        self.assertEqual(evaluate(self.req, self.response, 1)['error_codes'], ['EVIDENCE_ID'])

    def test_overflow_rejects_entire_appraisal(self):
        self.claim['evidence_ids'] = ['226:1']
        for fields_at_limit, overflow in [
            (dict(questions=['why?']*3), dict(questions=['why?']*4)),
            (dict(claims=[self.claim]*3), dict(claims=[self.claim]*4)),
        ]:
            validate(self.req, dict(self.response, **fields_at_limit))
            response = dict(self.response, **overflow)
            result = evaluate(self.req, response, 1)
            self.assertFalse(result['header_valid'])
            self.assertFalse(any(row['adopted'] for row in result['claims']))
            with self.assertRaises(ValueError):
                validate(self.req, response)

    def test_submission_limit(self):
        ids = list('abcde')
        ctx = dict(task='deadline_final', eligible_submission_evidence=ids)
        schema = fields(action=enum(['submit']), evidence_used=dict(type='array', maxItems=4, items=enum(ids)))
        req = dict(messages=[{}, dict(content=json.dumps(ctx))], schema=schema)
        validate(req, dict(action='submit', evidence_used=ids[:4]))
        with self.assertRaises(ValueError):
            validate(req, dict(action='submit', evidence_used=ids))
