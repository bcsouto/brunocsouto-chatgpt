"""Conferência local de um arquivo da coleção 2.0.0. Entrada padrão, somente leitura."""
import sys,json
from collections import Counter
def unique(items):
    data=dict(items)
    if len(data)!=len(items):
        raise ValueError('Chave duplicada')
    return data
def validar(obj):
    if not isinstance(obj,dict) or obj.get('versao')!='2.0.0' or not isinstance(obj.get('registros'),list) or not obj['registros']:
        raise ValueError('Coleção ausente ou incompatível')
    ids=set()
    estados=Counter()
    for row in obj['registros']:
        uid=row['id']
        if not isinstance(uid,str) or not uid.strip() or uid in ids:
            raise ValueError('ID ausente ou duplicado')
        ids.add(uid)
        if not isinstance(row['afirmacao'],str) or not row['afirmacao'].strip():
            raise ValueError('Afirmação ausente')
        if not isinstance(row['referencias_para_consulta'],list) or any(k not in obj['fontes'] for k in row['referencias_para_consulta']):
            raise ValueError('Referência ausente')
        ver=row['verificacao']
        if ver['validacao_integral'] is not False:
            raise ValueError('Pedido de validação integral exige análise individual')
        if ver['estado'] not in ('PENDENTE_DE_COTEJO','PENDENTE_DE_FONTE','COTEJO_PARCIAL','NIST_ID_E_TEXTO','NIST_ID','PROPOSTA_AUTORAL','REVISAO_EDITORIAL','ESCOPO_DE_GOVERNANCA','DIVERGENCIA_DOCUMENTADA'):
            raise ValueError('Estado desconhecido')
        estados[ver['estado']]+=1
    if not set(obj['pendencias_de_verificacao'])<=ids:
        raise ValueError('Pendência sem registro')
    return dict(total=len(ids),estados=dict(estados),atestados=0)
if __name__=='__main__':
    try:
        print(json.dumps(validar(json.load(sys.stdin,object_pairs_hook=unique))))
    except (ValueError,KeyError,TypeError,RecursionError):
        sys.exit('Entrada inválida ou incompatível. Confira a estrutura e a versão.')

