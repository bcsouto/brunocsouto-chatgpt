import copy, hashlib, importlib.util, json, subprocess, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def changed(base,path,value):
    d=copy.deepcopy(base);o=d
    for p in path[:-1]:o=o[p]
    o[path[-1]]=value;return d

S=ROOT/'skills/consulta-anvisalegis';v=module('anvisa',S/'scripts/validate_export.py')
BASE=read(S/'assets/exemplo-documental.json');LEGACY=read(ROOT/'tests/fixtures/legacy-1.0.0.json')
def temporal():
    d=copy.deepcopy(BASE);d['fontes'][0]['natureza']='texto_normativo'
    d['eventos']=[{'id':'evento_a','ato_id':'ato_a','dispositivo_ids':['disp_a'],'tipo':'suspensao','data_inicio':'2026-10-01','data_fim':None,'condicao':None,'evidencia_ids':['evid_a'],'estado':'confirmado'}]
    d['completude']['conferencia_temporal']=True;return d
def relation():
    d=temporal();other=copy.deepcopy(d['atos'][0]);other['id']='ato_b';d['atos'].append(other)
    d['relacoes']=[{'id':'rel_a','origem_ato_id':'ato_b','tipo':'suspensao','alvo_ato_id':'ato_a','dispositivo_ids':['disp_a'],'evidencia_ids':['evid_a'],'estado':'confirmada'}];return d
class ExportTests(unittest.TestCase):
    def test_new_and_legacy(self):
        self.assertFalse(v.validate(BASE));self.assertFalse(v.validate(LEGACY))
    def test_legacy_regressions(self):
        for c in read(ROOT/'tests/fixtures/legacy-cases.json'):
            with self.subTest(case=c['name']):self.assertEqual(not v.validate(c['data']),c['valid'])
    def test_offset_components(self):
        for offset in ('+00:99','-03:75','+24:00'):
            d=copy.deepcopy(BASE);d['consulta']['data_hora']='2026-10-03T12:00:00'+offset;d['fontes'][0]['acessada_em']='2026-10-03T11:50:00'+offset
            self.assertTrue(v.validate(d))
    def test_unicode(self):self.assertTrue(v.validate(changed(BASE,['conclusoes',0,'texto'],chr(0xd800))))
    def test_temporal_event(self):self.assertFalse(v.validate(temporal()))
    def test_temporal_missing(self):self.assertTrue(v.validate(changed(BASE,['completude','conferencia_temporal'],True)))
    def test_invalid_interval(self):self.assertTrue(v.validate(changed(temporal(),['eventos',0,'data_fim'],'2026-09-01')))
    def test_missing_device(self):self.assertTrue(v.validate(changed(temporal(),['eventos',0,'dispositivo_ids'],['missing'])))
    def test_missing_evidence(self):self.assertTrue(v.validate(changed(temporal(),['eventos',0,'evidencia_ids'],['missing'])))
    def test_confirmation_requires_support(self):self.assertTrue(v.validate(changed(temporal(),['eventos',0,'evidencia_ids'],[])))
    def test_conditional_event(self):
        d=temporal();d['eventos'][0].update(data_inicio=None,condicao='A partir de marco demonstrado no material fictício.');self.assertFalse(v.validate(d))
    def test_pending_event(self):
        d=temporal();d['eventos'][0].update(estado='pendente',data_inicio=None,evidencia_ids=[]);d['completude'].update(cobertura='parcial',conferencia_temporal=False)
        self.assertTrue(v.validate(d));d['pendencias']=[{'id':'gap_a','categoria':'nao_verificado','objeto_tipo':'evento','objeto_id':'evento_a','descricao':'Data ausente.','impacto':'Efeito temporal não confirmado.','resolucao':'Obter documento.'}]
        self.assertFalse(v.validate(d))
    def test_nature_and_origin(self):
        self.assertFalse(v.validate(relation()))
        for nature in ('outro','comunicado'):
            self.assertTrue(v.validate(changed(relation(),['fontes',0,'natureza'],nature)))
    def test_closed_web(self):self.assertTrue(v.validate(changed(BASE,['fontes',0,'origem'],'web')))
    def test_supplied_not_current(self):
        d=temporal();d['consulta'].update(universo='aberto',rota='web');d['fontes'][0]['temporalidade']='atual';d['conclusoes'][0]['verificacao_atual']=True;self.assertTrue(v.validate(d))
        d['fontes'][0]['origem']='web';self.assertFalse(v.validate(d))
    def test_full_not_partial(self):self.assertTrue(v.validate(changed(BASE,['fontes',0,'acesso'],'parcial')))
    def test_duplicate_event(self):
        d=temporal();d['eventos'].append(copy.deepcopy(d['eventos'][0]));self.assertTrue(v.validate(d))
    def test_cli(self):
        proc=subprocess.run([sys.executable,'-B',str(v.__file__),str(S/'assets/exemplo-documental.json')],capture_output=True,encoding='utf-8');self.assertEqual(proc.returncode,0,proc.stdout+proc.stderr)
    def test_event_requires_normative_source(self):
        for nature in ('comunicado','registro_historico','outro'):
            self.assertTrue(v.validate(changed(temporal(),['fontes',0,'natureza'],nature)))
    def test_event_requires_source_identity(self):
        self.assertTrue(v.validate(changed(temporal(),['fontes',0,'identidade_conferida'],False)))
if __name__=='__main__':unittest.main()
