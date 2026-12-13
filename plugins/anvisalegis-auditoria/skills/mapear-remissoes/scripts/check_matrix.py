"""Validação semântica de matriz 1.0.0. Com jsonschema, inclui Draft 2020-12."""
import json,sys
from pathlib import Path

GROUPS={'cobertura':'COV','obrigacoes':'OBR','vedacoes':'VED','excecoes':'EXC','prazos':'PRZ',
        'metricas_limites':'MET','alteracoes_outras_normas':'ALT','revogacoes':'REV','sancoes':'SAN',
        'dispositivos_sem_efeito_compliance':'DSP','vinculos_pendentes':'PEND'}
def check(d):
    def test(condition,msg):
        if not condition:
            raise ValueError(msg)
    test(d['schema_versao']=='1.0.0' and d['agente_versao']=='1.0.0','versão')
    docs=set(d['sessao']['documentos_processados'])
    test(docs and docs=={i['documento'] for i in d['identificacao_por_documento']},'documentos')
    ids,covered,links,pend=set(),set(),set(),set()
    for k,prefix in GROUPS.items():
        key={'alteracoes_outras_normas':'alteracoes','dispositivos_sem_efeito_compliance':'dispositivos_sem_efeito'}.get(k,k)
        test(d['sessao']['totalizadores'][key]==len(d[k]),key+' total incorreto')
        for row in d[k]:
            rid=row['id']
            test(rid.startswith(prefix+'-') and rid not in ids,'ID duplicado ou incompatível')
            ids.add(rid)
            links.update(row.get('ids_relacionados',[]))
            if k=='cobertura':
                test(row['documento'] in docs and (row['ids_relacionados'] or row['status']!='classificado'),'cobertura')
                covered.update(row['ids_relacionados'])
                continue
            origin=row.get('documento_origem',row.get('norma_origem'))
            test(origin in docs,'origem')
            ev=row['evidencias']
            test(ev and all(e['documento'] in docs and e['trecho_literal'].strip() for e in ev),'evidência')
            test(any(e['documento']==origin for e in ev),'âncora de origem')
            test(len(ev)>=2 if row['registro']=='INFERENCIA_COMBINATORIA' else len(ev)==1,'quantidade de evidências')
            if prefix=='PEND':
                pair=(origin,row['norma_referenciada_nao_carregada'])
                test(pair not in pend and pair[1] not in docs,'pendência repetida ou destino já carregado')
                pend.add(pair)
    test(d['cobertura'] and docs=={r['documento'] for r in d['cobertura']},'documento sem cobertura')
    test(not (links-ids),'vínculo sem destino na matriz, conferir mapa separado')
    test({x for x in ids if not x.startswith('COV-')}<=covered,'item fora da cobertura')
    return len(ids)

if __name__=='__main__':
    try:
        d=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
        try:
            import jsonschema
        except ImportError:
            print('JSON Schema não executado. Instale jsonschema para validação integral do esquema.')
        else:
            s=json.loads((Path(__file__).resolve().parents[1]/'references/compliance-matrix.schema.json').read_text(encoding='utf8'))
            jsonschema.Draft202012Validator(s,format_checker=jsonschema.FormatChecker()).validate(d)
            print('Schema conferido.')
        print('IDs conferidos na verificação semântica:',check(d))
    except (IndexError,KeyError,ValueError,TypeError,OSError) as exc:
        raise SystemExit('Verificação incompleta ou inconsistência: '+str(exc))

