import unittest
from audit_external import compare

class ExternalAuditTests(unittest.TestCase):
    def setUp(self):
        self.row = dict(Date='2022-01-10',HomeTeam='Torino',AwayTeam='Fiorentina',FTHG='4',FTAG='0',B365H='2.00',B365D='3',B365A='4')
        self.fields=['FTHG','FTAG','B365H','B365D','B365A']
    def test_numeric_format_is_not_difference(self):
        other=dict(self.row,B365H='2')
        r=compare([self.row],[other],self.fields)
        self.assertEqual(r['matched_complete_odds'],1)
        self.assertEqual(r['differences'],[])
    def test_changed_result_and_quote_detected(self):
        r=compare([self.row],[dict(self.row,FTHG='1',B365A='5')],self.fields)
        self.assertEqual(len(r['differences']),2)
        self.assertEqual(r['matched_results'],0)
        self.assertEqual(r['matched_complete_odds'],0)
    def test_both_missing_not_confirmed(self):
        row=dict(self.row,B365H='')
        r=compare([row],[row],self.fields)
        self.assertEqual(len(r['missing_values']),1)
        self.assertEqual(r['matched_complete_odds'],0)
    def test_duplicate_and_missing_match_detected(self):
        r=compare([self.row,self.row],[dict(self.row,Date='2022-01-11')],self.fields)
        self.assertEqual(len(r['local_duplicates']),1)
        self.assertEqual(len(r['missing_matches']),2)
        self.assertEqual(len(r['extra_matches']),1)

if __name__ == '__main__': unittest.main()
