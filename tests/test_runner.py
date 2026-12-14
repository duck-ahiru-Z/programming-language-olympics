import os
import sys
import unittest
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
        self.assertNotIn('cpu_model',data)
        self.assertNotIn('boot_id_sha256',data)
        self.assertNotIn('os_release',data)
        self.assertNotIn('hostname',data)
if __name__=='__main__': unittest.main()
