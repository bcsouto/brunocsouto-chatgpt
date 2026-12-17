import runpy
from pathlib import Path
import unittest

S = Path(__file__).resolve().parents[1] / 'skills' / 'conferir-prazos'
compare = runpy.run_path(str(S / 'scripts' / 'transicao.py'))['compare']

class Timeline(unittest.TestCase):
    def test_transition(self):
        t = '2030-02-28'
        val = compare(t,t,'2030-03-01')
        self.assertEqual(val['emissao'],'no_limite')
        self.assertTrue(val['cruza_limite_inclusivo'])
        self.assertIsNone(val['decisao_regulatoria'])
    def test_positions(self):
        for d, pos in [('2028-02-28','antes'),('2028-02-29','no_limite'),('2028-03-01','depois')]:
            val = compare('2028-02-29',d,d)
            self.assertEqual(val['apresentacao'],pos)
            self.assertFalse(val['cruza_limite_inclusivo'])
    def test_dates(self):
        for d in ['2030-02-29','20300228','2030-01-01']:
            self.assertRaises(ValueError,compare,'2030-02-28','2030-02-28',d)
