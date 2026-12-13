import unittest, json, importlib.util, copy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
p=root/'skills/auditar-integral/scripts/check_matrix.py'
spec=importlib.util.spec_from_file_location('check',p)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
class TestMatrix(unittest.TestCase):
    def setUp(self):
        self.data=json.loads((root/'tests/fixtures/matriz.json').read_text(encoding='utf8'))
    def test_ok(self):
        self.assertEqual(m.check(self.data),2)
    def test_cobertura(self):
        self.data['cobertura'][0]['ids_relacionados']=[]
        self.assertRaises(ValueError,m.check,self.data)
    def test_total(self):
        self.data['sessao']['totalizadores']['obrigacoes']=0
        self.assertRaises(ValueError,m.check,self.data)
    def test_ancora(self):
        self.data['obrigacoes'][0]['evidencias'][0]['documento']='X'
        self.assertRaises(ValueError,m.check,self.data)
    def test_inferencia(self):
        self.data['obrigacoes'][0]['registro']='INFERENCIA_COMBINATORIA'
        self.assertRaises(ValueError,m.check,self.data)
    def test_duplicado(self):
        self.data['obrigacoes']*=2
        self.data['sessao']['totalizadores']['obrigacoes']=2
        self.assertRaises(ValueError,m.check,self.data)

