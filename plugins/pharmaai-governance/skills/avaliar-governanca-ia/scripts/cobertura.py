"""Confere um perfil de evidências. Não lê anexos nem acessa serviços."""
import json
from pathlib import Path
import sys

def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("Chave repetida.")
        result[k] = v
    return result

def coverage(rows):
    guide = Path(__file__).resolve().parents[1] / 'references' / 'RMF.md'
    ids = [s.split('|')[1].strip() for s in guide.read_text(encoding='utf-8').splitlines()
           if s.startswith('| ') and s.split('|')[1].strip() != 'ID']
    if len(ids) != 72 or len(set(ids)) != 72:
        raise ValueError("Índice incompleto ou duplicado.")
    counts = dict.fromkeys(('documentado','parcial','pendente','excluido'), 0)
    seen = set()
    if not isinstance(rows, list):
        raise ValueError("Use uma lista de registros.")
    for i, row in enumerate(rows,1):
        if not isinstance(row, dict) or set(row) - {'id','estado','referencia'}:
            raise ValueError(f'Campos indevidos na linha {i}.')
        key, state, ref = row.get('id'), row.get('estado'), row.get('referencia','')
        if key not in ids or key in seen or not isinstance(state,str) or state not in counts:
            raise ValueError(f'ID repetido, desconhecido ou estado inválido na linha {i}.')
        if not isinstance(ref,str) or (state != 'pendente' and not ref.strip()):
            raise ValueError(f'Confira a referência ou justificativa na linha {i}.')
        seen.add(key)
        counts[state] += 1
    n = len(rows) - counts['excluido']
    return dict(total=len(ids), examinados=len(rows), aplicaveis_examinados=n,
                nao_examinados=[k for k in ids if k not in seen], estados=counts,
                percentual_documentado_no_recorte=round(100*counts['documentado']/n,2) if n else None)

if __name__ == '__main__':
    try:
        print(json.dumps(coverage(json.load(sys.stdin,object_pairs_hook=unique)),ensure_ascii=True))
    except (ValueError,RecursionError):
        sys.exit("Entrada inválida. Confira o índice, estados e referências.")
