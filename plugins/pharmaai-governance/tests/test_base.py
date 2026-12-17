import unittest, runpy
from pathlib import Path
module=runpy.run_path(str(Path(__file__).resolve().parents[1]/'skills/auditar-evidencias/scripts/conferir_base.py'))
class TestBase(unittest.TestCase):
    def test_double_key(self):
        self.assertRaises(ValueError,module['unique'],[('id','x'),('id','z')])
    def test_unsupported(self):
        self.assertRaises(ValueError,module['validar'],{'versao':'9'})
    def test_incomplete(self):
        r=dict(id='x',afirmacao='A',referencias_para_consulta=[],verificacao=dict(estado='PENDENTE_DE_FONTE',validacao_integral=False))
        x=dict(versao='2.0.0',registros=[r],pendencias_de_verificacao=['x'])
        self.assertEqual(module['validar'](x)['atestados'],0)
        x['registros'].append(r)
        self.assertRaises(ValueError,module['validar'],x)
