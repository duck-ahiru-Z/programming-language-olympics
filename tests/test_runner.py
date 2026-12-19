import os
import sys
import unittest
import csv
import json
import tempfile
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import runner

class RunnerTests(unittest.TestCase):
    def test_reference(self):
        for n in (0,1,10,10000):
            x=1
            for _ in range(n): x=(251*x+17)%65521
            self.assertEqual(runner.expected('integer',n),x)
        self.assertEqual(runner.expected('sieve',1000000),78498)
    def test_output_must_be_one_exact_line(self):
        cpu=min(os.sched_getaffinity(0))
        self.assertEqual(runner.measure(['/bin/echo','42'],42,5,cpu)['status'],'ok')
        self.assertEqual(runner.measure(['/bin/echo',' 42 '],42,5,cpu)['status'],'wrong_answer')
        self.assertEqual(runner.measure(['/bin/echo','42','43'],42,5,cpu)['status'],'wrong_answer')
    def test_statuses(self):
        cpu=min(os.sched_getaffinity(0))
        cases=[(['/bin/echo','42'],42,5,'ok'),(['/bin/echo','41'],42,5,'wrong_answer'),(['/bin/false'],42,5,'runtime_error'),(['/bin/sleep','2'],'',0.1,'timeout')]
        for cmd,want,timeout,status in cases:
            with self.subTest(status=status):
                self.assertEqual(runner.measure(cmd,want,timeout,cpu)['status'],status)
    def test_host_metadata_omits_machine_identifiers(self):
        data=runner.host(min(os.sched_getaffinity(0)))
        self.assertNotIn('boot_id_sha256',data)
        self.assertNotIn('os_release',data)
        self.assertNotIn('hostname',data)
        self.assertIn('cpu_model',data)
        self.assertIn('os',data)
    def test_review_requires_vectors_and_matching_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'src').mkdir()
            (root/'src/championship.json').write_text(json.dumps({'events':{'startup':[0]}}))
            (root/'src/oracle_vectors.json').write_text(json.dumps({'startup':{'0':42,'1':42}}))
            hashes={p:'test-hash' for p in runner.REVIEW_FILES}
            policy={'approved':True,'reviewed_events':{'startup':dict(hashes)}}
            (root/'src/ranking_policy.json').write_text(json.dumps(policy))
            with patch.object(runner,'ROOT',root):
                self.assertEqual(runner.ranking_review(hashes,True)['startup'],[])
                hashes['src/championship_codegen.py']='changed'
                self.assertIn('oracle_review_not_approved_for_sources',runner.ranking_review(hashes,True)['startup'])
                self.assertIn('not_formal_championship',runner.ranking_review(hashes,False)['startup'])
                (root/'src/oracle_vectors.json').write_text(json.dumps({'startup':{'0':42}}))
                self.assertIn('independent_oracle_insufficient',runner.ranking_review(hashes,True)['startup'])

    def test_summary_requires_complete_successful_rounds(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            (out/'trials').mkdir()
            (out/'manifest.json').write_text(json.dumps({'rounds':5,'smoke':False,'environment_id':'lab-test','division':'championship_process_same_algorithm_v1','ranking_review':{'startup':[]}}))
            cases=[(-1,'warmup')]+[(i,'measure') for i in range(5)]
            for rnd,phase in cases:
                record={'event':'startup','size':0,'language':'python','round':rnd,'phase':phase,
                        'status':'ok','wall_ns':1000,'metrics':{'max_rss_kib':10}}
                (out/'trials'/f'{rnd}.json').write_text(json.dumps(record))
            runner.summary(out)
            with (out/'summary.csv').open(newline='') as f:
                self.assertEqual(next(csv.DictReader(f))['rank_eligible'],'True')
            failed=json.loads((out/'trials'/'2.json').read_text())
            failed['status']='wrong_answer'
            (out/'trials'/'2.json').write_text(json.dumps(failed))
            runner.summary(out)
            with (out/'summary.csv').open(newline='') as f:
                row=next(csv.DictReader(f))
                self.assertEqual(row['rank_eligible'],'False')
                self.assertIn('trial_failure',json.loads(row['rank_exclusion_reasons']))
if __name__=='__main__': unittest.main()
