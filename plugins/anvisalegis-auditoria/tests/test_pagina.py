"""Regressão editorial. As frases aprovadas ficam em tests/fixtures/pagina.json."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]

def get(path):
    return (ROOT / path).read_text(encoding='utf-8-sig')

def data(path):
    return json.loads(get(path))

def phrase(text, ceiling):
    if not isinstance(text, str) or not text.strip() or len(text)>ceiling:
        raise ValueError('Texto ausente ou longo demais. Reescreva a frase inteira.')
    if text.strip()!=text or not text.endswith(('.', '?', '!')) or any(x in text for x in ('…','...','\n','\r','\ufffd')):
        raise ValueError('Frase incompleta, reticências ou quebra indevida.')
    if re.search(r'\b(a|as|o|os|e|de|do|da|dos|das|em|ou|um|uma|por|para|com|no|na)[.!?]$',text,re.I):
        raise ValueError('Final incompleto.')

class PageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.package=data('plugin.json')
        cls.ui=cls.package['extensions']['com.openai']['interface']
        cls.expected=data('tests/fixtures/pagina.json')
        cls.entries=data('evals/rotas.json')

    def test_all_cards_reviewed(self):
        self.assertEqual({r['direto'][1:] for r in self.entries},set(self.expected['cards']))
        self.assertEqual(len(self.entries),len(self.expected['cards']))
        for r in self.entries:
            n=r['modulo']
            name,short,example=self.expected['cards'][r['direto'][1:]]
            with self.subTest(n=n):
                meta=data('skills/'+n+'/agents/openai.yaml')
                card=meta['interface']
                self.assertEqual(card['display_name'],name)
                self.assertEqual(card['short_description'],short)
                self.assertEqual(card['default_prompt'],'Use $'+n+'. '+example)
                self.assertIs(meta['policy']['allow_implicit_invocation'],False)
                phrase(short,90)
                phrase(example,140)
                self.assertIn(example,get('skills/'+n+'/SKILL.md'))

    def test_incomplete_sentences_rejected(self):
        for t in ['Compare rodadas, veri','Confirme as relações e de.','Confira documentos…','Verifique o prazo,','A' * 94+'.','Texto com falha\ufffd.']:
            with self.subTest(t=t):
                self.assertRaises(ValueError,phrase,t,90)

    def test_no_shortening(self):
        for name,short,example in self.expected['cards'].values():
            self.assertRaises(ValueError,phrase,short[:-1],90)
            self.assertRaises(ValueError,phrase,example[:-1],140)

    def test_page_examples(self):
        starters=self.ui['defaultPrompt']
        self.assertEqual(starters,self.expected['prompts'])
        self.assertEqual(3,len({' '.join(x.split()).casefold() for x in starters}))
        for v in starters:
            phrase(v,128)
            self.assertNotIn('@',v)
            self.assertIn(v,get('README.md'))

    def test_metadata(self):
        ui=self.ui
        self.assertEqual(ui['longDescription'],self.expected['intro'])
        self.assertEqual(ui['shortDescription'],self.expected['subtitle'])
        self.assertEqual(ui['category'],self.expected['category'])
        self.assertEqual(self.package['keywords'],self.expected['keywords'])
        self.assertLessEqual(len(ui['shortDescription']),30)
        self.assertLessEqual(len(ui['longDescription']),4000)
        for token in ('/menu','/versao','/transferir','JSON','PharmaAI','AnvisaLegis'):
            self.assertIn(token,ui['longDescription'])
        for key in ('name','description','version','keywords','author'):
            self.assertEqual(self.package[key],data('.codex-plugin/plugin.json')[key])

    def test_menu_matches_version_and_routes(self):
        menus={get('skills/'+r['modulo']+'/references/MENU.md') for r in self.entries}
        self.assertEqual(len(menus),1)
        menu=menus.pop()
        self.assertIn(self.ui['displayName']+' '+self.package['version'],menu)
        for r in self.entries:
            self.assertIn(r['direto']+' — ',menu)
            for v in self.expected['cards'][r['direto'][1:]][:2]:
                self.assertIn(v,menu)
        self.assertIn(menu.strip(),get('README.md'))

    def test_scope_and_limits(self):
        required=['GRC Radar','sob demanda','/perfil','agendamento','risco','fornecedor'] if self.package['name']=='pharmaai-governance' else ['independente','fontes oficiais','restrita','artigo por artigo','/exportar','manual']
        for term in required:
            self.assertIn(term,self.ui['longDescription'])

if __name__=='__main__':
    unittest.main()
