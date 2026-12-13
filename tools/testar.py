"""Executa as suítes nas cópias extraídas. Não usa credenciais nem material de clientes."""
import os,subprocess,sys,tempfile
from pathlib import Path
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
def main():
    from pacotes import build, EXPECTED
    build(verify=True)
    with tempfile.TemporaryDirectory(prefix="teste-") as temp:
        t=Path(temp)
        env={k:v for k,v in os.environ.items() if k.upper() in {'PATH','SYSTEMROOT','WINDIR','COMSPEC','PATHEXT','LANG','LC_ALL','SYSTEMDRIVE'}}
        env.update(HOME=temp,USERPROFILE=temp,TEMP=temp,TMP=temp,TMPDIR=temp,PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',PYTHONNOUSERSITE='1',NO_COLOR='1')
        py=[sys.executable,'-B','-X','utf8']
        def run(p,args):
            print(p.name,args[1:3],flush=True)
            subprocess.run(args,cwd=p,env=env,check=True,timeout=300,stdin=subprocess.DEVNULL)
        for archive in sorted((ROOT/'dist').glob('*.zip')):
            with ZipFile(archive) as z:
                slug=__import__('json').loads(z.read('plugin.json'))['name']
                p=t/slug
                for k in z.namelist():
                    if not (p/k).resolve().is_relative_to(p.resolve()) or '\\' in k:raise ValueError('Caminho de pacote inválido')
                z.extractall(p)
            if slug=='coyote-photos':
                loc=p/'skills/corrigir-fotos-fieis'
                run(loc,py+['scripts/test_detalhes.py'])
                run(loc,py+['-m','unittest','discover','-s','tests'])
            else:
                run(p,py+['-m','unittest','discover','-s','tests'])
        if len(list((ROOT/'dist').glob('*.zip')))!=len(EXPECTED):raise ValueError('Inventário de pacotes divergente')
if __name__=='__main__':main()
