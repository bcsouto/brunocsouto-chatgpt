"""Validação e construção determinística. Execute na raiz com Python 3.12."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZIP_STORED, ZipFile, ZipInfo
from urllib.parse import urlsplit
import argparse, json, re, ast, sys, struct
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'dist'
EXPECTED={'coyote-photos':8,'pharmaai-governance':13,'anvisalegis-auditoria':12}
SUFFIX={'.md','.txt','.py','.json','.yaml','.svg','.png'}
BAD=[
r'-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----',r'\b(?:gh[pousr]_|github_pat_|sk-(?:proj-)?)[A-Za-z0-9_-]{16,}',
r'\bAKIA[A-Z0-9]{16}\b',r'(?i)\bBearer [a-z0-9._=-]{16,}',r'(?i)https?://[^/\s@"<>]+:[^/@\s]+@',
r'(?i)(?:[a-z]:[\\/]+Users[\\/]|/(?:Users|home|mnt/data)/)[^/\s]+',r'(?i)\b(?:pluginrel[_]|libfile[_]|gpt-[a-f0-9]{32}|plugins_[a-f0-9]{32})',
r'(?i)\b(?:api[_-]?key|client_secret|access_token|password|passwd|refresh_token)\s*["\x27]?\s*[:=]\s*["\x27][^"\x27\s]{8,}["\x27]',
r'(?i)[?&](?:access_token|sessionid|api_key|signature|x-amz-signature)=[^&\s]{6,}',
r'(?i)\b[\w.%+-]+@(?!(?:example\.(?:org|com|net)|example\.invalid)\b)[\w.-]+\.[a-z]{2,}\b',
r'(?i)\b(?:cpf|cnpj|rg|telefone|celular|whatsapp)[\s:=#-]{1,8}(?:\+55\s*)?\d[\d ./()-]{7,17}\d\b',
r'\b\d{3}\.\d{3}\.\d{3}-\d{2}\b',r'(?i)\b(?:skype|file|javascript):\/\/',r'[\u202a-\u202e\u2066-\u2069]']
def insist(test,msg):
    if not test:raise ValueError(msg)
def loads(s):
    def unique(pairs):
        obj=dict(pairs)
        insist(len(pairs)==len(obj),'Chave JSON repetida')
        return obj
    return json.loads(s,object_pairs_hook=unique)
def read(path):return loads(path.read_text(encoding='utf8'))
def clean(s,where):
    for i,pat in enumerate(BAD):
        if re.search(pat,s):raise ValueError(f'Revisão de privacidade {i} em {where}')
def checkpath(k):
    insist(all(x==x.rstrip(' .') and not re.search(r'(?i)^(?:con|nul|prn|aux|com[1-9]|lpt[1-9])(?:\.|$)',x) for x in k.split('/')),'Nome reservado')
    insist(Path(k).name.lower() not in {'hooks.json','mcp.json','apps.json','instructions.md','agents.md'},'Componente fora do escopo')
    insist(k and not k.startswith('/') and '\\' not in k and ':' not in k and not set(k.split('/'))&{'','..','.','.git','__pycache__','node_modules','.env'},'Caminho inseguro')
    insist(not any(x.startswith('.') and x!='.codex-plugin' for x in k.split('/')),'Arquivo oculto fora do contrato')
    insist(k=='LICENSE' or Path(k).suffix in SUFFIX,'Extensão não prevista '+k)
def png(b):
    insist(b.startswith(b'\x89PNG\r\n\x1a\n'),'PNG inválido')
    pos=8
    while pos+12<=len(b):
        sz,kind=struct.unpack('>I4s',b[pos:pos+8])
        insist(kind not in [b'eXIf',b'tEXt',b'iTXt',b'zTXt'],'Metadados no ícone')
        pos+=sz+12
        if kind==b'IEND':break
    insist(pos==len(b) and kind==b'IEND','Dados extras no ícone')
def validate_file(path,k):
    checkpath(k)
    insist(path.stat().st_size<=5*1024*1024,'Arquivo grande demais '+k)
    if path.suffix=='.png':
        png(path.read_bytes())
        return
    s=path.read_text(encoding='utf8')
    clean(s,k)
    if path.suffix in ('.json','.yaml'):loads(s)
    if path.suffix=='.svg':insist(not re.search(r'(?i)<script|onload=|<foreignObject|href=["\x27](?!#)',s),'SVG ativo')
    if path.suffix=='.py':
        for n in ast.walk(ast.parse(s)):
            if isinstance(n,(ast.Import,ast.ImportFrom)):
                mods=[n.module or ''] if isinstance(n,ast.ImportFrom) else [a.name for a in n.names]
                insist(not any(m.split('.')[0] in {'socket','requests','httpx','ftplib','smtplib','paramiko'} or m.startswith(('http.client','urllib.request')) for m in mods),'Revisar rede '+k)
            if isinstance(n,ast.Call):
                insist(not (isinstance(n.func,ast.Name) and n.func.id in {'eval','exec'}),'Execução dinâmica '+k)
                insist(not any(a.arg=='shell' and not (isinstance(a.value,ast.Constant) and a.value.value is False) for a in n.keywords),'Shell dinâmico '+k)
SUPPORT={'LICENSE','LICENSES/MIT.txt','LICENSES/CC-BY-NC-ND-4.0.txt','.agents/plugins/marketplace.json','.github/workflows/catalogo.yml','.gitignore','.gitattributes',
         'tools/pacotes.py','tools/testar.py','tools/test_convivencia.py','tools/test_seguranca.py','requirements.txt',
         'README.md','PRIVACY.md','SECURITY.md','CHANGELOG.md','LICENSES/README.md','docs/INSTALACAO.md','docs/REVISAO.md'}
def support():
    import os,subprocess
    paths=set()
    for parent,dirs,names in os.walk(ROOT):
        at=Path(parent)
        if at==ROOT:
            dirs[:]=[n for n in dirs if n not in {'.git','dist','.venv'}]
        for n in dirs+names:
            p=at/n
            insist(not p.is_symlink() and not p.is_junction(),'Link externo ou atalho')
        for n in names:
            rel=(at/n).relative_to(ROOT).as_posix()
            clean(rel,'nome de arquivo')
            if rel.startswith('plugins/'):continue
            insist(rel in SUPPORT,'Arquivo não revisado na raiz do projeto')
            paths.add(rel)
            clean((at/n).read_text('utf8'),rel)
    insist(paths==SUPPORT,'Documentação ou infraestrutura incompleta')
    if (ROOT/'.git').exists():
        tracked=subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0')
        insist(all(not k or k in SUPPORT or k.startswith('plugins/') for k in tracked),'Arquivo indevido no índice')
def inspect_all():
    support()
    cat=read(ROOT/'.agents/plugins/marketplace.json')
    insist(cat['name']=='brunocsouto-chatgpt','Catálogo')
    rows=cat['plugins']
    insist(len(rows)==len(EXPECTED) and {r['name'] for r in rows}==set(EXPECTED),'Inventário inesperado')
    insist({p.name for p in (ROOT/'plugins').iterdir()}==set(EXPECTED),'Diretório fora do catálogo')
    for row in rows:
        slug=row['name']
        insist(row['source']==dict(source='local',path='./plugins/'+slug),'Origem externa')
        insist(row['policy']==dict(installation='AVAILABLE',authentication='ON_INSTALL'),'Política de instalação')
        base=ROOT/'plugins'/slug
        insist(not base.is_symlink() and base.resolve().is_relative_to(ROOT),'Raiz inválida')
        files={}
        for p in sorted(base.rglob('*')):
            insist(not p.is_symlink() and p.resolve().is_relative_to(base.resolve()),'Link ou caminho inválido')
            if not p.is_file():continue
            key=p.relative_to(base).as_posix()
            validate_file(p,key)
            if p.suffix=='.md':
                for link in re.findall(r'\]\(([^ )]+)\)',p.read_text(encoding='utf8')):
                    if link.startswith(('https://','http://','#')):continue
                    dest=(p.parent/link.split('#')[0]).resolve()
                    insist(dest.is_relative_to(base) and dest.exists(),'Link local inválido '+key)
            files[key]=p.read_bytes()
        insist(len(set(k.casefold() for k in files))==len(files),'Colisão de nomes')
        a=read(base/'plugin.json'); b=read(base/'.codex-plugin/plugin.json')
        allowed={'repository','license','name','description','author','version','keywords','homepage','extensions'}
        insist(set(a)<=allowed|{'$schema'} and set(b)<=allowed|{'interface','skills'},'Campo de manifesto não revisado')
        compat=b.get('extensions',{})
        insist(set(compat)<={'com.openai'} and set(compat.get('com.openai',{}))<={'publication','review'},'Extensão inesperada')
        insist(a['$schema']=='https://agent-plugins.org/schemas/1.0.0/plugin.schema.json','Schema')
        insist(a['name']==b['name']==slug and a['version']==b['version'] and re.fullmatch(r'\d+\.\d+\.\d+',a['version']),'Identidade')
        insist(a['author']==b['author']==dict(name='Bruno Corrêa Souto',url='https://www.linkedin.com/in/brunocsouto'),'Autor')
        ext=a['extensions']['com.openai']; ui=ext['interface']
        insist(set(ext)<={'interface','publication','review'} and set(a['extensions'])=={'com.openai'},'Integração não revisada')
        for obj in (a,b,ext):
            insist(not set(obj)&{'apps','hooks','mcpServers','mcp','servers','onboarding'},'Componente privilegiado')
        insist(b.get('skills','').rstrip('/')=='./skills','Caminho de habilidades')
        insist(a['description']==b['description'] and a['description'].strip(),'Descrição divergente')
        insist(ui==b['interface'] and ui['category']==row['category'],'Interface divergente')
        insist(ui['websiteURL']==a['homepage']==a['author']['url'] and len(ui['shortDescription'])<=30 and len(ui['longDescription'])<=4000,'Página')
        repo='https://github.com/bcsouto/brunocsouto-chatgpt'
        insist(a['repository']==b['repository']==repo and a['license']==b['license']=='MIT AND CC-BY-NC-ND-4.0','Licença ou repositório')
        insist(ui['privacyPolicyURL']==repo+'/blob/main/PRIVACY.md' and ui['termsOfServiceURL']==repo+'/blob/main/plugins/'+slug+'/LICENSE','Termos divergentes')
        insist(a['license'].encode() in files['LICENSE'],'Licença individual ausente')
        for k in ['LICENSES/MIT.txt','LICENSES/CC-BY-NC-ND-4.0.txt','PRIVACY.md']:
            insist(files.get(k)==(ROOT/k).read_bytes(),'Termos divergentes '+k)
        if slug=='pharmaai-governance':
            insist(b'TheJacksonCode' in files['third-party/agent-architecture-designer-LICENSE.txt'] and 'NOTICE.md' in files,'Aviso de terceiro ausente')
        for label in ('logo','logoDark','composerIcon','composerIconDark'):
            if ui.get(label):insist(ui[label].removeprefix('./') in files,'Ícone ausente')
        skills=list(base.glob('skills/*/SKILL.md'))
        insist(len(skills)==EXPECTED[slug]==sum(k.endswith('SKILL.md') for k in files),'Quantidade de habilidades')
        for f in skills:
            s=f.read_text(encoding='utf8')
            front=s.split('---',2)[1]
            insist(re.search(r'(?m)^name: "?'+re.escape(f.parent.name)+r'"?$',front) and re.search('(?m)^description: .+',front),'Cabeçalho de habilidade')
            agent=read(f.parent/'agents/openai.yaml')
            insist(set(agent)=={'interface','policy'} and set(agent['policy'])=={'allow_implicit_invocation'},'Configuração não revisada')
            insist(agent['policy']['allow_implicit_invocation'] is False and not agent.get('dependencies'),'Ativação ou conexão inesperada')
            insist('references/PRIVACIDADE.md' in s and (f.parent/'references/PRIVACIDADE.md').is_file(),'Regras de privacidade ausentes')
        yield slug+'-'+a['version']+'.zip',files
def pack(archive,files):
    with ZipFile(archive,'w',compression=ZIP_STORED) as z:
        for key,data in sorted(files.items()):
            checkpath(key)
            item=ZipInfo(key,(2026,12,13,0,0,0))
            item.create_system=3
            item.external_attr=0o100644<<16
            z.writestr(item,data)
def build(verify=False):
    from io import BytesIO
    inventory=list(inspect_all())
    OUT.mkdir(exist_ok=True)
    insist(not OUT.is_symlink() and not OUT.is_junction() and OUT.resolve().parent==ROOT,'Destino inválido')
    sums=[]
    for name,files in inventory:
        path=OUT/name
        insist(not path.is_symlink(),'Destino inválido')
        if not verify:pack(path,files)
        expected=BytesIO()
        pack(expected,files)
        insist(path.read_bytes()==expected.getvalue(),'Conteúdo ou metadados do ZIP divergentes')
        with ZipFile(path) as z:
            insist(z.testzip() is None and z.namelist()==sorted(files),'Conteúdo inesperado')
            for k,v in files.items():insist(z.read(k)==v,'Arquivo divergente '+k)
        sums.append(sha256(path.read_bytes()).hexdigest()+'  '+name)
        print(name,len(files))
    check=OUT/'SHA256SUMS.txt'
    insist(not check.is_symlink(),'Destino inválido')
    manifest=('\n'.join(sorted(sums))+'\n').encode('ascii')
    if not verify:check.write_bytes(manifest)
    insist(check.read_bytes()==manifest,'Divergência de SHA-256')
    insist({f.name for f in OUT.iterdir()}=={n for n,_ in inventory}|{'SHA256SUMS.txt'},'Saídas extras')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--verificar',action='store_true')
    build(parser.parse_args().verificar)
