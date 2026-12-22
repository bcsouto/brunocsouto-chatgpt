"""Verificações negativas. Os marcadores de teste são artificiais."""
import io, json, tempfile, unittest, contextlib, runpy
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile
import pacotes as p

class Seguranca(unittest.TestCase):
    def test_privacidade(self):
        for s in ['teste'+'@'+'privado.invalid','ghp'+'_'+'X'*24,'000.'+'000.000-'+'00',
                  '/ho'+'me/ficticio/x','Bearer '+'X'*20,'-----BEGIN '+'PRIVATE KEY-----',
                  'password='+'"'+('x'*12)+'"','x?session'+'id='+'x'*8,'\u202e']:
            with self.subTest(tipo=len(s)),self.assertRaises(ValueError):p.clean(s,'teste')
    def test_caminho(self):
        for k in ('../a.md','/a.md','x\\y.md','D:/a.md','a/.git/b.md','CON.md','.env','a.exe','a//b.py','a\nb.py','hooks.json','mcp.json','apps.json'):
            with self.subTest(caminho=k),self.assertRaises(ValueError):p.checkpath(k)
    def test_icones_estaticos(self):
        icon='<svg xmlns="http://www.w3.org/2000/svg"><rect fill="#ffffff"/></svg>'
        p.svg(icon)
        for attr in ('onclick="a"', 'style="fill:red"', 'fill="url(#externo)"'):
            with self.assertRaises(ValueError):p.svg(icon.replace('fill="#ffffff"',attr))
        with self.assertRaises(ValueError):p.png(b'\x89PNG\r\n\x1a\n')
        for file in (p.ROOT/'plugins').rglob('*.png'):
            data=file.read_bytes()
            p.png(data)
            for modified in (data[:-1],data+b'x',data[:19]+bytes([data[19]^1])+data[20:]):
                with self.assertRaises(ValueError):p.png(modified)

    def test_manifesto_sem_extensoes_nao_revisadas(self):
        original=p.read
        def alterado(path):
            d=original(path)
            if path.name=='marketplace.json':d['plugins'][0]['extra']=True
            return d
        with patch.object(p,'read',alterado),self.assertRaises(ValueError):list(p.inspect_all())

    def test_duplicata(self):
        with self.assertRaises(ValueError):p.loads('{"k":0,"k":1}')
    def test_codigo(self):
        with tempfile.TemporaryDirectory() as d:
            for name,s in [('x.py','import socket'),('x.py','import requests'),('x.svg','<svg onload="x"/>')]:
                f=Path(d,name)
                f.write_text(s,'utf8')
                with self.assertRaises(ValueError):p.validate_file(f,name)
    def test_origem_ativacao_integracoes(self):
        original=p.read
        for kind in ('source','policy','hooks'):
            def mal(path):
                d=original(path)
                if kind=='source' and path.name=='marketplace.json':d['plugins'][0]['source']['path']='../exemplo'
                if kind=='policy' and path.name=='openai.yaml':d['policy']['allow_implicit_invocation']=True
                if kind=='hooks' and path.name=='plugin.json':d['hooks']={}
                return d
            with self.subTest(alvo=kind),patch.object(p,'read',mal),self.assertRaises(ValueError):list(p.inspect_all())
    def test_transferencia(self):
        paths=list(p.ROOT.glob('plugins/**/bridge.py'))
        self.assertEqual(len(paths),5)
        self.assertEqual(len({q.read_bytes() for q in paths}),1)
        m=runpy.run_path(str(paths[0]))
        for s in ['teste'+'@'+'example.org','000.'+'000.000-'+'00','Bearer '+'X'*20,'0'*16,'senha'+'=X']:
            with self.assertRaisesRegex(ValueError,'Anonimize'):m['verify']({'origem':{'campo':s}})
        self.assertTrue(m['safe'](' =1+1').startswith("'"))
    def test_reproducibilidade_e_adulteracao(self):
        with tempfile.TemporaryDirectory() as d,patch.object(p,'OUT',Path(d)/'dist'),patch.object(p,'ROOT',Path(d)),patch.object(p,'inspect_all',return_value=[('teste.zip',{'a.md':b'ok'})]),contextlib.redirect_stdout(io.StringIO()):
            z=p.OUT/'teste.zip'
            p.build()
            orig=z.read_bytes()
            p.build()
            self.assertEqual(orig,z.read_bytes())
            sums=p.OUT/'SHA256SUMS.txt'
            sums.write_bytes(b'X')
            with self.assertRaises(ValueError):p.build(True)
            p.build()
            with ZipFile(z,'a') as f:f.writestr('extra.md',b'x')
            with self.assertRaises(ValueError):p.build(True)
if __name__=='__main__':unittest.main()
