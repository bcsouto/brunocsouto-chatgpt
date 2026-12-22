"""Summarize comparable per-post snapshots. Local JSON input only."""
import json
import sys
from datetime import date
from pathlib import Path
from statistics import median

GROUP = ("grupo", "tema", "formato", "distribuicao", "horas")
TEXT = ("id", "data") + GROUP[:-1]


ACTIONS = ("salvamentos", "envios", "visitas_perfil", "seguidores_ganhos",
           "cliques_links", "reacoes", "comentarios", "republicacoes")
NETWORK = ("impressoes_fora_da_rede", "impressoes_na_rede")
PERCENT = ("percentual_fora_da_rede", "percentual_na_rede")
META = ("definicao_engajamentos", "versao_plugin", "motivo_reclassificacao")
FIELDS = set(TEXT + ACTIONS + NETWORK + PERCENT + META + ("horas", "impressoes", "engajamentos", "alcance"))


def aggregate(items, field):
    values = [item.get(field) for item in items]
    return sum(values) if None not in values else None


def per_thousand(value, total):
    return round(1000 * value / total, 2) if total and value is not None else None


def summarize(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Forneça uma lista não vazia com uma observação por post e janela.")
    seen, groups, published, classes, warnings = {}, {}, {}, {}, []
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict) or set(row) - FIELDS:
            raise ValueError(f"Linha {i}: estrutura ou campo inesperado.")
        if any(not isinstance(row.get(k), str) or not row[k].strip() for k in TEXT):
            raise ValueError(f"Linha {i}: identificação ou grupo incompleto.")
        row = {k: v.strip() if isinstance(v, str) else v for k, v in row.items()}
        try:
            for field in TEXT + META:
                if field in META and row.get(field) is None:
                    continue
                if not isinstance(row[field], str) or not row[field]:
                    raise ValueError(f"Linha {i}: {field} vazio ou inválido.")
                row[field].encode("utf-8")
        except UnicodeEncodeError:
            raise ValueError(f"Linha {i}: texto Unicode inválido.") from None
        try:
            day = date.fromisoformat(row["data"])
        except ValueError:
            raise ValueError(f"Linha {i}: data inválida. Use AAAA-MM-DD.") from None
        if day.isoformat() != row["data"]:
            raise ValueError(f"Linha {i}: use AAAA-MM-DD.")
        if published.setdefault(row["id"], day) != day:
            raise ValueError(f"Linha {i}: mesmo post com datas de publicação diferentes.")
        for name in ACTIONS + NETWORK + PERCENT + META + ("alcance","engajamentos"):
            row.setdefault(name, None)
        for name in ("horas", "impressoes", "engajamentos", "alcance") + ACTIONS + NETWORK:
            value = row.get(name)
            if name not in ("horas","impressoes") and value is None:
                continue
            if type(value) is not int or value < (1 if name == "horas" else 0):
                raise ValueError(f"Linha {i}: valor inválido em {name}.")
        for field in PERCENT:
            v = row[field]
            if v is not None and (type(v) not in (float,int) or not 0 <= v <= 100):
                raise ValueError(f"Linha {i}: percentual inválido em {field}.")
        total = row["impressoes"]
        if any(row[k] is not None and row[k] > total for k in NETWORK):
            raise ValueError(f"Linha {i}: impressões de rede acima do total.")
        if all(row[k] is not None for k in NETWORK) and sum(row[k] for k in NETWORK) != total:
            raise ValueError(f"Linha {i}: distribuição de rede incompatível com o total.")
        if all(row[k] is not None for k in PERCENT) and abs(sum(row[k] for k in PERCENT)-100) > 1:
            raise ValueError(f"Linha {i}: percentuais incompatíveis.")
        for k, pct in zip(NETWORK, PERCENT):
            count, share = row[k], row[pct]
            if count is not None and share is not None and total and abs(100*count/total-share) > 0.51:
                raise ValueError(f"Linha {i}: percentual e total de rede divergentes.")
        for k, pct in zip(NETWORK, reversed(PERCENT)):
            count, share = row[k], row[pct]
            if count is not None and share is not None and total and abs(100*count/total+share-100) > 0.51:
                raise ValueError(f"Linha {i}: percentual e total complementares divergentes.")
        key = row["id"], row["horas"]
        if key in seen:
            if seen[key] != row:
                raise ValueError(f"Linha {i}: mesmo post e janela com informações divergentes.")
            continue
        fixed = GROUP[:-1] + ("versao_plugin",)
        original = classes.setdefault(row["id"], {})
        changes = [k for k in fixed if k in original and row[k] is not None and row[k] != original[k]]
        if changes:
            reason = row["motivo_reclassificacao"] or original.get("motivo_reclassificacao")
            warnings.append({"id":row["id"],"campos":changes,"motivo":reason,
                             "situacao":"reclassificação declarada" if reason else "conferir antes de comparar"})
        for k in fixed + ("motivo_reclassificacao",):
            if row[k] is not None:
                original.setdefault(k,row[k])
        if row["alcance"] is not None and row["alcance"] > total:
            warnings.append({"id":row["id"],"situacao":"conferir janela e alcance estimado acima das impressões"})
        seen[key] = row
        group = tuple(row[k] for k in GROUP) + (row["versao_plugin"] or "", row["definicao_engajamentos"] or "")
        groups.setdefault(group, []).append(row)
    results = []
    for group, items in sorted(groups.items()):
        impressions = [item["impressoes"] for item in items]
        total = sum(impressions)
        engaged = aggregate(items,"engajamentos")
        reach = [item["alcance"] for item in items if item["alcance"] is not None]
        metrics = {k: aggregate(items,k) for k in ACTIONS}
        network = {}
        for k, pct in zip(NETWORK,PERCENT):
            exact = aggregate(items,k)
            shares = [item[k]*100 if item[k] is not None else
                      item[pct]*item["impressoes"] if item[pct] is not None else
                      0 if not item["impressoes"] else None for item in items]
            network[k] = exact
            network[pct] = round(sum(shares)/total, 2) if total and None not in shares else None
            network[pct+"_estimado"] = exact is None and network[pct] is not None
        if engaged is not None and not group[-1]:
            warnings.append({"grupo":group[0],"situacao":"confirmar composição dos engajamentos antes de comparar"})
        coverage = {k:sum(item[k] is not None for item in items) for k in ACTIONS + ("alcance","engajamentos")}
        missing = [k for k,n in coverage.items() if n<len(items)]
        comparable = bool(group[-1] and total and engaged is not None)
        results.append(dict(zip(GROUP, group), n=len(items), impressoes=total,
                            cobertura=coverage, metricas_incompletas=missing,
                            engajamento_com_definicao_e_base=comparable,
                            mediana=median(impressions), minimo=min(impressions),
                            maximo=max(impressions), engajamentos=engaged, por_mil=per_thousand(engaged,total),
                            versao_plugin=group[-2] or None, definicao_engajamentos=group[-1] or None,
                            n_alcance=len(reach), mediana_alcance=median(reach) if reach else None,
                            acoes=metrics, acoes_por_mil={k:per_thousand(v,total) for k,v in metrics.items()},
                            rede=network))
    return {"engajamento_pendente":any(not x["engajamento_com_definicao_e_base"] for x in results),
            "duplicatas": len(rows) - len(seen), "grupos": results, "avisos":warnings,
            "comparacao_pendente": any(w["situacao"].startswith("conferir") for w in warnings)}


if __name__ == "__main__":
    from editorial_helper import load_json
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    if len(sys.argv) != 2:
        sys.exit("Uso: desempenho.py dados.json ou desempenho.py -")
    try:
        print(json.dumps(summarize(load_json(Path(sys.argv[1]))), ensure_ascii=True, indent=2))
    except (ValueError, OSError, OverflowError, RecursionError) as exc:
        sys.exit(str(exc))
