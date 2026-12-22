import unittest,runpy,json,copy,tempfile,importlib.util
from pathlib import Path
S=Path(__file__).resolve().parents[1]/'skills/relatar-governanca/'
M=runpy.run_path(str(S/'scripts/analytics.py'))
paths=[S/f'assets/rodada-{k}.json' for k in (1,2)]
def load(p):
    return json.loads(p.read_text('utf8'))
def get(d,k='sistema'):
    return next(r for r in M['analyze'](d)['Indicadores'][::-1] if r[-1]==k)
class TestAnalytics(unittest.TestCase):
    def setUp(self):
        self.a,self.b=map(load,paths)
        self.rows=self.a['registros']
    def test_series(self):
        self.assertEqual(get([self.b,self.a])[2:9],[2,2,1,0,0,1,50])
        self.assertEqual(get([self.a,self.b],'evento')[7],1)
        self.assertIsNone(get([self.a,self.b],'risco')[7])
    def test_limits(self):
        self.b['completo']=False
        self.assertEqual(get([self.a,self.b])[7:9],[None,None])
    def test_missing(self):
        self.rows[11].pop('prazo')
        self.assertEqual(get([self.a],'obrigacao')[2:7],[0,0,None,1,0])
    def test_window(self):
        for day,n in [('2026-10-30',0),('2026-10-31',1),('2026-11-30',1),('2026-12-01',0)]:
            self.rows[11]['prazo']=day
            self.assertEqual(get([self.a],'obrigacao')[2],n)
        self.assertEqual(get([self.a],'pendencia')[2],1)
    def test_closed(self):
        self.rows[6]['estado']='encerrada'
        self.assertEqual(get([self.a],'pendencia')[2:7],[0,0,None,0,1])
    def test_duplicate(self):
        self.rows.append(self.rows[0])
        self.assertRaises(ValueError,get,[self.a])
    def test_duplicate_event(self):
        self.rows.append(dict(self.rows[-1],id="novo-id"))
        self.assertRaises(ValueError,get,[self.a])
    def test_unrelated(self):
        self.assertRaises(ValueError,get,[self.a,self.a])
        self.b['escopo']='outro'
        self.assertRaises(ValueError,get,[self.a,self.b])
    def test_invalid(self):
        self.rows[0]['estado']='aprovado'
        self.assertRaises(ValueError,get,[self.a])
        self.assertRaises(ValueError,M['unique'],[('x',1),('x',1)])
    def test_proof(self):
        self.rows[3]['estado']='eficaz'
        self.assertRaises(ValueError,get,[self.a])
    def test_changed_base(self):
        self.b['registros'].pop(1)
        self.assertIsNone(get([self.a,self.b])[8])
    def test_empty(self):
        self.rows.clear()
        self.assertEqual(len(M['analyze']([self.a])['Indicadores']),1)
    def test_bridge(self):
        d=load(S/'assets/caso.json')
        self.assertEqual(get([d],'evidencia')[2:5],[1,1,1])
        d['itens'][0]['evidencias']=['orfao']
        self.assertRaises(ValueError,get,[d],'evidencia')
    def test_conservative(self):
        self.assertEqual(get([self.a],'controle')[2:4],[0,1])
        self.assertEqual(get([self.a],'comprovacao')[2],1)
        self.rows[-1]['estado']='triagem'
        self.assertIsNone(get([self.a],'evento')[4])
    def test_portable(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'base'
            M['build'](paths,p)
            self.assertTrue((p/'painel.html').exists())
            self.assertRaises(FileExistsError,M['build'],paths,p)
            self.assertEqual(M['safe'](' =1'),"' =1")
    @unittest.skipUnless(all(importlib.util.find_spec(x) for x in ('pandas','openpyxl','xlsxwriter')),'Bibliotecas opcionais')
    def test_parity(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d)
            self.rows[0]['objeto']='=1+1<script>alert(1)</script>'
            inp=d/'test.json'
            inp.write_text(json.dumps(self.a),encoding='utf8')
            a,b=d/'a',d/'b'
            M['build']([inp,paths[1]],a)
            M['build']([inp,paths[1]],b,30,True,True)
            for p in a.iterdir():
                self.assertEqual(p.read_bytes(),(b/p.name).read_bytes())
            self.assertNotIn('<script>alert', (a/'painel.html').read_text('utf8'))
            import openpyxl
            wb=openpyxl.load_workbook(b/'painel.xlsx')
            self.assertTrue(wb['Indicadores']._charts)
            self.assertEqual(wb['Registros']['F2'].data_type,'s')
            wb.close()

