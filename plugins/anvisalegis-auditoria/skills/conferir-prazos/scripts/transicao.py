"""Compara três datas civis, sem validar receita nem calcular prazo legal."""
from datetime import date
import json
import sys

def compare(limit, issued, presented):
    dates = [date.fromisoformat(s) for s in (limit, issued, presented)]
    if [d.isoformat() for d in dates] != [limit, issued, presented]:
        raise ValueError('Use AAAA-MM-DD.')
    t, first, last = dates
    if last < first:
        raise ValueError('Apresentação anterior à emissão.')
    def position(d):
        return 'antes' if d < t else 'no_limite' if d == t else 'depois'
    return dict(emissao=position(first), apresentacao=position(last),
                cruza_limite_inclusivo=first <= t < last, decisao_regulatoria=None)

if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit("Informe limite, emissão e apresentação.")
    try:
        print(json.dumps(compare(*sys.argv[1:])))
    except ValueError:
        sys.exit("Confira formato, datas e ordem dos eventos.")
