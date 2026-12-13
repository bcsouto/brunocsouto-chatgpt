import json, unittest, tempfile, importlib.util, copy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def read(p):
    return json.loads(p.read_text(encoding='utf8'))
def load(p):
    s=importlib.util.spec_from_file_location('tool',p)
    m=importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m
bridge=next(root.glob('skills/*/scripts/bridge.py'))
tool=load(bridge)
sample=read(bridge.parents[1]/'assets/caso.json')
class TestRegistro(unittest.TestCase):
    def setUp(self):
        self.d=copy.deepcopy(sample)
        self.row=self.d['itens'][0]
    def test_sample(self):
        self.assertEqual(tool.verify(self.d),{})
    def test_duplicated(self):
        self.d['itens'].append(self.row)
        self.assertRaises(ValueError,tool.verify,self.d)
    def test_missing(self):
        self.row['evidencias']=['E-045']
        self.assertRaises(ValueError,tool.verify,self.d)
    def test_unsupported(self):
        self.row['evidencias']=[]
        self.assertRaises(ValueError,tool.verify,self.d)
    def test_conflict(self):
        self.d['itens'].append(dict(self.row,id='C-002',valor='50'))
        self.assertIn(self.row['chave'],tool.verify(self.d))
    def test_compare(self):
        self.d['evidencias'][0]['trecho']='Outro trecho'
        self.assertEqual(tool.compare(sample,self.d)['alterados'],['C-001'])
    def test_cross_case(self):
        self.d['caso']='outro'
        self.assertRaises(ValueError,tool.compare,sample,self.d)
    def test_date(self):
        self.d['data_referencia']='2026-02-31'
        self.assertRaises(ValueError,tool.verify,self.d)
    def test_csv(self):
        self.row['texto']='=1+1'
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'out.csv'
            tool.sheet(self.d,p)
            self.assertIn("'=1+1",p.read_text(encoding='utf-8-sig'))
            self.assertRaises(FileExistsError,tool.sheet,self.d,p)
    def test_conditioned(self):
        native=dict(schema_version='1.1.0',fontes=[],evidencias=[],data_referencia='2026-01-01',consulta=dict(universo='fechado',limites=['x']),conclusoes=[dict(id='item',camada='interpretacao',texto='Proposta',estado='condicionada',evidencia_ids=[])])
        r=tool.convert(native,'X','test')
        self.assertEqual(r['itens'][0]['suporte'],'nao_verificada')
        self.assertEqual(r['origem'],native)
    def test_routes(self):
        cases=read(root/'evals/rotas.json')
        self.assertEqual(set(r['modulo'] for r in cases),{p.parent.name for p in root.glob('skills/*/SKILL.md')})
        for case in cases:
            s=(root/'skills'/case['modulo']/'SKILL.md').read_text(encoding='utf8')
            self.assertIn(case['direto'],s)
            self.assertIn(case['esperado'],s)
    def test_manifest(self):
        r=read(root/'plugin.json')
        c=read(root/'.codex-plugin/plugin.json')
        self.assertEqual(r['version'],c['version'])
        self.assertEqual(r['extensions']['com.openai']['interface'],c['interface'])
if __name__=='__main__':
    unittest.main()

