"""Triagem local do intercâmbio 2.0.0 do Ecossistema Regulatório. Python 3.12+."""
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

from bridge import FIELDS, require, unique, verify

MAX_BYTES = 10 * 1024 * 1024
AVISO = "Triagem documental. Confirmar a fonte primária antes de alterar a base."
PRIORIDADES = ("P0 preliminar", "P0", "P1", "P2", "P3")


def conferir(ok):
    require(ok, "Registro fora do perfil de triagem.")


def instante(texto):
    valor = datetime.fromisoformat(texto)
    conferir(valor.tzinfo is not None and valor.isoformat() == texto)
    return valor


def validar(d):
    conferir(set(d) == set("versao caso data_referencia universo limites evidencias itens".split()))
    conferir(type(d["itens"]) is list and 1 <= len(d["itens"]) <= 250)
    conferir(type(d["evidencias"]) is list and len(d["itens"]) == len(d["evidencias"]))
    verify(d)
    conferir(d["universo"] == "aberto" and len(d["limites"]) == 2 and d["limites"][0] == AVISO)
    janela = re.fullmatch(r"Publicação \[([^,]+), ([^)]+)\)\. Corte (.+)\.", d["limites"][1])
    conferir(janela)
    inicio, fim, corte = map(instante, janela.groups())
    conferir(inicio < fim <= corte and d["data_referencia"] == corte.date().isoformat())
    fontes = {e["id"]: e for e in d["evidencias"]}
    totais = dict.fromkeys(PRIORIDADES, 0)
    for item in d["itens"]:
        conferir(set(item) == set(FIELDS) | {"publicado", "localizado", "prioridade"})
        conferir(re.fullmatch(r"C-[A-Za-z0-9_-]{1,64}", item["id"]))
        ref = "E-" + item["id"][2:]
        conferir(item["evidencias"] == [ref])
        evidencia = fontes[ref]
        conferir(set(evidencia) == {"id", "fonte", "localizador", "trecho"})
        for texto in (d["caso"], item["texto"], evidencia["fonte"], evidencia["trecho"], evidencia["localizador"]):
            conferir(len(texto) <= 4096 and not re.search(r"(?i)\b(?:token|chave)\s*[:=]|bearer\s|PRIVATE KEY", texto))
            texto.encode("utf-8")
        fonte = evidencia["fonte"]
        conferir(not re.search(r"[\s\x00-\x1f\x7f?#\\]", fonte))
        url = urlsplit(fonte)
        conferir(url.scheme == "https" and url.hostname and "@" not in url.netloc and "%" not in url.netloc)
        conferir(url.port is None or url.port > 0)
        conferir(item["camada"] == "hipotese" and item["suporte"] == "nao_verificada")
        conferir(item["chave"] is None and item["valor"] is None)
        pub, loc = instante(item["publicado"]), instante(item["localizado"])
        conferir(inicio <= pub < fim and pub <= loc <= corte)
        conferir(item["prioridade"] in PRIORIDADES)
        totais[item["prioridade"]] += 1
    return {"estado": "pendente_de_verificacao", "itens": len(d["itens"]), "prioridades": totais}


def receber(path):
    conferir(not any(p.is_symlink() or p.is_junction() for p in (path, *path.parents)))
    conferir(path.is_file() and path.stat().st_size <= MAX_BYTES)
    with path.open("rb") as arquivo:
        dados = arquivo.read(MAX_BYTES + 1)
    conferir(len(dados) <= MAX_BYTES)
    return validar(json.loads(dados.decode("utf-8-sig"), object_pairs_hook=unique))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Uso com Python 3.12 ou superior: receber_ecossistema.py registro.json")
    try:
        print(json.dumps(receber(Path(sys.argv[1])), ensure_ascii=False))
    except (TypeError, ValueError, KeyError, OSError, AttributeError, RecursionError, OverflowError):
        sys.exit("Registro recusado. Confira formato, período, vínculos e anonimização. Mantenha a triagem pendente.")
