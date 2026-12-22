"""Triagem local entre duas versões. Não decide equivalência semântica."""
from collections import Counter
import difflib
import json
import re
import sys
from pathlib import Path
from editorial_helper import count_receipt, read_text

PATTERNS = {
    "referencias": r"https?://[^\s<>]+",
    "numeros": r"(?<!\d)\d+(?:[.,:/-]\d+)*(?:\s?(?:%|mg|kg|mcg|µg|g|ml|dias?|horas?|anos?)(?!\w))?",
    "modalidade": r"\b(?:não|nunca|sem|exceto|salvo|até|após|apenas|antes|pode|podem|deve|devem|deverá|deverão|exige|recomenda|proibido|obrigatório|facultativo|permitido|sugere|comprova|associação|causa)\b",
    "atos": r"\b(?:RDC|IN|RE|lei|resolução|portaria|art\.)\s*(?:n[º°o.]?\s*)?\d+(?:[./-]\d+)*",
}

def compare(old, new):
    if any(not isinstance(t,str) or not t.strip() or len(t)>50000 for t in (old,new)):
        raise ValueError("Use dois textos não vazios de até 50 mil caracteres cada.")
    changes={}
    for name,pattern in PATTERNS.items():
        def tokens(text):
            return [x if name=="referencias" else x.casefold() for x in re.findall(pattern,text,re.I)]
        a,b=tokens(old),tokens(new)
        if a==b:
            continue
        remove,add=Counter(a)-Counter(b),Counter(b)-Counter(a)
        # Não divulgue endereços ou parâmetros do material recebido.
        if name=="referencias":
            changes[name]={"retiradas":sum(remove.values()),"adicionadas":sum(add.values())}
        else:
            changes[name]={"retirados":list(remove.elements()),"adicionados":list(add.elements())}
        changes[name]["somente_ordem"]=not remove and not add
    lines=[t.splitlines(keepends=True) for t in (old,new)]
    if max(map(len,lines))>2000:
        raise ValueError("Divida o documento em trechos de até 2 mil linhas.")
    edits=[dict(acao=op,antes=[a,b],depois=[c,d]) for op,a,b,c,d in
           difflib.SequenceMatcher(None,*lines).get_opcodes() if op!="equal"]
    return dict(original=count_receipt(old),revisado=count_receipt(new),
                variacao=len(new)-len(old),alertas=changes,trechos=edits,
                revisao_humana=old!=new)

def read_input(p):
    if p.is_symlink() or not p.is_file() or p.stat().st_size>200004:
        raise ValueError("Arquivo inadequado.")
    return read_text(p)

if __name__=="__main__":
    if len(sys.argv)!=3:
        sys.exit("Uso: diferencas.py original.txt revisado.txt")
    try:
        print(json.dumps(compare(*(read_input(Path(x)) for x in sys.argv[1:])),ensure_ascii=True))
    except (OSError,ValueError):
        sys.exit("Confira os dois textos UTF-8, tamanho e permissões.")
