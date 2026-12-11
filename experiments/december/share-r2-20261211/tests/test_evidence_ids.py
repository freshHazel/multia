import unittest

from backend.peer_choice.appraisal_v2 import contract, error_code
from backend.peer_choice.model import matches


class EvidenceIds(unittest.TestCase):
    def branches(self, text, gated=True):
        ctx = dict(source_id='298', source=dict(text=text, source_type='peer statement', course='C02'),
                   eligible=['C03', 'C01', 'C04'], evidence_gate=gated)
        schema, _ = contract(ctx, ['unchanged', 'interest', 'career', 'teaching', 'workload',
                                   'grade', 'assessment', 'team'])
        rules = schema['properties']['claims']['items']['oneOf']
        return ctx, [branch['properties'] for branch in rules]

    def test_bounds_for_each_action(self):
        for count in (1, 3, 5):
            with self.subTest(count=count):
                _, branches = self.branches(' '.join(['C02 has labs.'] * count))
                for branch in branches:
                    cites = branch['evidence_ids']
                    self.assertEqual(cites['maxItems'], min(4, count))
                    self.assertEqual(len(cites['items']['enum']), count)

    def test_peer_message_from_v4e_event_301(self):
        text = ('A Year 4 student mentioned that in C02, the design rubric rewards explaining '
                'one rejected option, and the sample answer shows how much detail to give. '
                'This might help with clarity and reducing risk.')
        ctx, branches = self.branches(text)
        duplicate = ['298:1', '298:1']
        for branch in branches:
            cites = branch['evidence_ids']
            if branch['action']['enum'] == ['maintain']:
                self.assertEqual(cites['maxItems'], 2)
            else:
                self.assertTrue(matches(cites, ['298:1']))
                self.assertFalse(matches(cites, duplicate))
        self.assertEqual(error_code(dict(stance='accept', action='update', evidence_ids=duplicate),
                                    ctx), 'DUPLICATE_ID')

    def test_ungated_contract_keeps_original_array(self):
        _, branches = self.branches('C02 has labs.', gated=False)
        for branch in branches:
            self.assertEqual(branch['evidence_ids'], dict(type='array', minItems=1, maxItems=4,
                                                         items={'enum': ['298:1']}))
