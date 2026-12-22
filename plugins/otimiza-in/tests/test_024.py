import sys, unittest
from pathlib import Path
S=Path(__file__).resolve().parents[1]/'skills/instructions/scripts'
sys.path.insert(0,str(S))
from diferencas import compare
from desempenho import summarize
from editorial_helper import check_source

class Test024(unittest.TestCase):
    def test_numbers(self):
        x=compare('Pode usar 10 mg.','Deve usar 10 g.')
        self.assertEqual(set(x['alertas']),{'numeros','modalidade'})
    def test_order(self):
        self.assertTrue(compare('10 ou 12','12 ou 10')['alertas']['numeros']['somente_ordem'])
    def test_subject(self):
        self.assertTrue(compare('A informa B','B informa A')['revisao_humana'])
    def test_stable(self):
        self.assertFalse(compare('🌞','🌞')['revisao_humana'])
    def test_url(self):
        self.assertNotIn('example.org',str(compare('https://example.org','texto')))
        self.assertTrue(check_source({'url':'ftp://example.org'},1))
        self.assertTrue(check_source({'url':'https://example.org/a b'},1))
    def test_missing(self):
        r=dict(id='A',data='2026-11-02',grupo='grupo',tema='tema',formato='texto',distribuicao='local',horas=24,impressoes=10,engajamentos=1)
        a=summarize([dict(r,salvamentos=0),dict(r,id='B')])
        self.assertEqual(a['grupos'][0]['cobertura']['salvamentos'],1)
        self.assertIsNone(a['grupos'][0]['acoes']['salvamentos'])
        self.assertTrue(a['engajamento_pendente'])
        self.assertFalse(summarize([dict(r,definicao_engajamentos='reações')])['engajamento_pendente'])
    def test_size(self):
        self.assertRaises(ValueError,compare,'a'*50001,'b')
