"""Summarize comparable per-post snapshots. Local JSON input only."""
import json
import sys
from datetime import date
from pathlib import Path
from statistics import median

GROUP = ("grupo", "tema", "formato", "distribuicao", "horas")
TEXT = ("id", "data") + GROUP[:-1]


def summarize(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Forneça uma lista não vazia com uma observação por post e janela.")
    seen, groups, published = {}, {}, {}
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict) or set(row) - set(TEXT) - {"horas", "impressoes", "engajamentos"}:
            raise ValueError(f"Linha {i}: estrutura ou campo inesperado.")
        if any(not isinstance(row.get(k), str) or not row[k].strip() for k in TEXT):
            raise ValueError(f"Linha {i}: identificação ou grupo incompleto.")
        row = {k: v.strip() if isinstance(v, str) else v for k, v in row.items()}
        try:
            for field in TEXT:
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
        row.setdefault("engajamentos", None)
        for name in ("horas", "impressoes", "engajamentos"):
            value = row.get(name)
            if name == "engajamentos" and value is None:
                continue
            if type(value) is not int or value < (1 if name == "horas" else 0):
                raise ValueError(f"Linha {i}: valor inválido em {name}.")
        key = row["id"], row["horas"]
        if key in seen:
            if seen[key] != row:
                raise ValueError(f"Linha {i}: mesmo post e janela com informações divergentes.")
            continue
        seen[key] = row
        groups.setdefault(tuple(row[k] for k in GROUP), []).append(row)
    results = []
    for group, items in sorted(groups.items()):
        impressions = [item["impressoes"] for item in items]
        actions = [item["engajamentos"] for item in items]
        total = sum(impressions)
        engaged = sum(actions) if None not in actions else None
        rate = None if not total or engaged is None else round(1000 * engaged / total, 2)
        results.append(dict(zip(GROUP, group), n=len(items), impressoes=total,
                            mediana=median(impressions), minimo=min(impressions),
                            maximo=max(impressions), engajamentos=engaged, por_mil=rate))
    return {"duplicatas": len(rows) - len(seen), "grupos": results}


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
