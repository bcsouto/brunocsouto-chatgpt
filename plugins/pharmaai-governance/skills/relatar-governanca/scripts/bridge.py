"""Intercâmbio 2.0.0. Biblioteca padrão, sem rede. A origem continua autoritativa."""
import argparse, csv, datetime, hashlib, json
from pathlib import Path

FIELDS = ('id','texto','camada','suporte','evidencias','chave','valor')
LEVELS = ('sustentada','parcialmente_sustentada','contradita','nao_verificada')

def require(ok, message):
    if not ok:
        raise ValueError(message)

def index(rows):
    require(type(rows) is list, 'lista esperada')
    out = {}
    for row in rows:
        key = row['id']
        require(isinstance(key,str) and key.strip() and key not in out,'ID vazio ou repetido')
        out[key] = row
    return out

def minimizado(obj):
    """Barreira adicional. Só use entradas já anonimizadas e revistas."""
    import re
    blocked = re.compile(
        r'(?i)\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b|\b(?:\d[ -]?){13,19}\b|'
        r'\b[\w.%+-]+@[\w.-]+\.[a-z]{2,}\b|-----BEGIN [A-Z ]*PRIVATE KEY|'
        r'\b(?:bearer\s+|sk-|gh[pousr]_|github_pat_)[a-z0-9_.=-]{12,}|'
        r'\b(?:senha|password|access_token|api_key|sessionid|signature|client_secret|otp|prontuário|paciente)\b["\s]*[:=]'
    )
    require(not blocked.search(json.dumps(obj,ensure_ascii=False)), 'Possível dado restrito. Anonimize e revise antes de transferir.')

def verify(d):
    minimizado(d)
    require(d['versao']=='2.0.0' and d['universo'] in ('aberto','fechado'),'versão ou universo')
    datetime.date.fromisoformat(d['data_referencia'])
    require(isinstance(d['limites'],list) and all(isinstance(x,str) for x in d['limites']),'limites')
    require(isinstance(d['caso'],str) and d['caso'].strip(),'caso')
    ev=index(d['evidencias'])
    for e in ev.values():
        for k in ('fonte','localizador','trecho'):
            require(isinstance(e[k],str) and e[k].strip(), k)
    rows=index(d['itens'])
    require(not set(rows).intersection(ev), 'colisão entre IDs')
    groups={}
    for r in rows.values():
        require(all(k in r for k in FIELDS),'campo ausente')
        require(isinstance(r['texto'],str) and r['texto'].strip() and r['suporte'] in LEVELS,'texto ou suporte')
        require(r['camada'] in ('fato','interpretacao','hipotese','recomendacao'),'camada')
        ids=r['evidencias']
        require(type(ids) is list and len(set(ids))==len(ids) and set(ids)<=set(ev),'evidência órfã ou repetida')
        require(ids or r['suporte']=='nao_verificada','faltam evidências')
        require((r['chave'] is None and r['valor'] is None) or all(isinstance(r[k],str) and r[k].strip() for k in ('chave','valor')),'chave e valor')
        if r['chave']:
            groups.setdefault(r['chave'],{}).setdefault(r['valor'],[]).append(r['id'])
    return {k:v for k,v in groups.items() if len(v)>1}

def convert(d,case,sha):
    minimizado([d,case])
    require(d['schema_version']=='1.1.0','validar e migrar o contrato nativo primeiro')
    f=index(d['fontes'])
    ev=[dict(id='E-'+e['id'],fonte=f[e['fonte_id']]['localizacao'],fonte_id=e['fonte_id'],
             localizador=e['localizador'],trecho=e['conteudo_suporte']) for e in d['evidencias']]
    items=[]
    for x in d['conclusoes']:
        layer={'documental':'fato','interpretacao':'interpretacao','recomendacao':'recomendacao'}.get(x['camada'],'hipotese')
        support='nao_verificada'
        if layer=='fato' and x['estado']=='confirmada' and x['evidencia_ids']:
            support='sustentada'
        items.append(dict(id='C-'+x['id'],texto=x['texto'],camada=layer,suporte=support,
            evidencias=['E-'+e for e in x['evidencia_ids']],chave=None,valor=None,original=x))
    result=dict(versao='2.0.0',caso=case,data_referencia=d['data_referencia'],universo=d['consulta']['universo'],
        limites=d['consulta']['limites']+['Suporte documental restrito ao recorte de origem. Reavaliar aplicação e atualidade.'],
        origem_sha256=sha,evidencias=ev,itens=items,origem=d)
    verify(result)
    return result

def compare(a,b):
    verify(a)
    verify(b)
    require(a['caso']==b['caso'],'casos distintos')
    x,y=index(a['itens']),index(b['itens'])
    ea,eb=index(a['evidencias']),index(b['evidencias'])
    return dict(novos=sorted(y.keys()-x.keys()),ausentes=sorted(x.keys()-y.keys()),
        alterados=sorted(k for k in x.keys()&y.keys() if x[k]!=y[k] or any(ea[e]!=eb[e] for e in x[k]['evidencias'])),
        contexto=[k for k in ('data_referencia','universo','limites') if a[k]!=b[k]])

def safe(x):
    s=x if isinstance(x,str) else json.dumps(x,ensure_ascii=False)
    return "'"+s if s.lstrip().startswith(('=','+','-','@')) or s.startswith(('\t','\r','\n')) else s

def sheet(d,path):
    verify(d)
    ev=index(d['evidencias'])
    with path.open('x',encoding='utf-8-sig',newline='') as file:
        w=csv.writer(file,delimiter=';')
        cols=['caso','data_referencia','universo','limites']
        w.writerow(cols+list(FIELDS)+['fontes_e_trechos'])
        for r in d['itens']:
            w.writerow([safe(d[k]) for k in cols]+[safe(r[k]) for k in FIELDS]+[safe([ev[i] for i in r['evidencias']])])

def unique(pairs):
    d=dict(pairs)
    require(len(d)==len(pairs),'chave JSON repetida')
    return d

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('modo',choices=['validar','converter','comparar','csv'])
    p.add_argument('entrada',type=Path)
    p.add_argument('destino',type=Path,nargs='?')
    p.add_argument('--caso')
    a=p.parse_args()
    for path in (a.entrada,a.destino):
        if path is None:continue
        require(not any(x.is_symlink() or x.is_junction() for x in [path,*path.parents]),'Atalho de sistema recusado')
    for path in ([a.entrada,a.destino] if a.modo=='comparar' else [a.entrada]):
        require(path.is_file() and path.stat().st_size<=10*1024*1024,'Entrada inválida ou maior que 10 MiB')
    raw=a.entrada.read_bytes()
    d=json.loads(raw.decode('utf-8-sig'),object_pairs_hook=unique)
    if a.modo!='validar':
        require(a.destino is not None,'informe o segundo caminho')
    if a.modo=='converter':
        r=convert(d,a.caso,hashlib.sha256(raw).hexdigest())
        with a.destino.open('x',encoding='utf8') as f:
            json.dump(r,f,ensure_ascii=False,indent=2)
    elif a.modo=='comparar':
        print(json.dumps(compare(d,json.loads(a.destino.read_text(encoding='utf-8-sig'),object_pairs_hook=unique)),ensure_ascii=False))
    elif a.modo=='csv':
        sheet(d,a.destino)
    else:
        print(json.dumps(dict(divergencias_a_revisar=verify(d)),ensure_ascii=False))

if __name__=='__main__':
    try:
        main()
    except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:
        raise SystemExit('Falha de validação ou leitura. Confira formato, anonimização e caminhos de entrada e saída.')

