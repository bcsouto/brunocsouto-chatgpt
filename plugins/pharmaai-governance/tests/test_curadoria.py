import runpy
from pathlib import Path
import unittest

S = Path(__file__).resolve().parents[1] / 'skills' / 'avaliar-governanca-ia'
check = runpy.run_path(str(S / 'scripts' / 'cobertura.py'))['coverage']
row = {'id':'GOVERN 1.1','estado':'documentado','referencia':'doc-A'}

class Profile(unittest.TestCase):
    def test_scope(self):
        result = check([row,dict(id='MAP 1.2',estado='pendente')])
        self.assertEqual(len(result['nao_examinados']),70)
        self.assertEqual(result['percentual_documentado_no_recorte'],50)
    def test_none(self):
        for rows in ([],[dict(row,estado='excluido')]):
            self.assertIsNone(check(rows)['percentual_documentado_no_recorte'])
    def test_reject(self):
        for rows in ([row,row],[dict(row,id='MAP 9.9')],[dict(row,referencia=' ')],[dict(row,estado='conforme')],[dict(row,extra=1)]):
            self.assertRaises(ValueError,check,rows)
    def test_all(self):
        ids = [s.split('|')[1].strip() for s in (S/'references'/'RMF.md').read_text(encoding='utf-8').splitlines() if s.startswith('| ')][1:]
        self.assertEqual(check([dict(row,id=k) for k in ids])['examinados'],72)
