#!/usr/bin/env python3
"""Validate this package's export contract (stdlib; no network or file mutation).

Structural validation covers only keywords used in the bundled schema; unknown
keywords fail closed. Semantic checks do not prove legal truth or actual access.
"""
import argparse
import copy
import datetime as dt
import json
import re
import sys
from pathlib import Path

SCHEMA = Path(__file__).resolve().parent.parent / "schemas" / "resultado.schema.json"
KEYWORDS = {"$schema", "$id", "$defs", "$ref", "title", "description", "type",
            "properties", "required", "additionalProperties", "items", "minItems",
            "uniqueItems", "enum", "const", "minLength", "pattern", "format",
            "minimum", "maximum"}
DATE_TIME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

def timestamp(value):
    if not DATE_TIME.fullmatch(value):
        raise ValueError("timestamp RFC3339 com fuso obrigatório")
    if not value.endswith("Z"):
        hours, minutes = map(int, value[-5:].split(":"))
        if hours > 23 or minutes > 59:
            raise ValueError("componentes do fuso inválidos")
    return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))

def load_json(path):
    def reject_constant(value):
        raise ValueError("constante JSON inválida: " + value)
    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("chave JSON duplicada: " + key)
            result[key] = value
        return result
    return json.loads(Path(path).read_text(encoding="utf-8-sig"),
                      parse_constant=reject_constant, object_pairs_hook=unique_keys)

def check_schema_keywords(schema):
    unknown = set(schema) - KEYWORDS
    if unknown:
        raise ValueError("schema contém termos não suportados: " + str(sorted(unknown)))
    for group in ("properties", "$defs"):
        for child in schema.get(group, {}).values():
            check_schema_keywords(child)
    if "items" in schema:
        check_schema_keywords(schema["items"])

def structural(value, schema, root, path="$"):
    errors = []
    if "$ref" in schema:
        ref = schema["$ref"]
        if not ref.startswith("#/$defs/"):
            raise ValueError("referência de schema não suportada: " + ref)
        return structural(value, root["$defs"][ref.split("/")[-1]], root, path)
    def fail(message):
        errors.append(path + ": " + message)
    types = schema.get("type")
    if types:
        types = [types] if isinstance(types, str) else types
        matches = {
            "null": value is None, "object": isinstance(value, dict),
            "array": isinstance(value, list), "string": isinstance(value, str),
            "boolean": type(value) is bool, "integer": type(value) is int,
        }
        if not any(matches.get(kind, False) for kind in types):
            fail("tipo inválido; esperado " + str(types))
            return errors
    if "const" in schema and value != schema["const"]:
        fail("valor constante incorreto")
    if "enum" in schema and value not in schema["enum"]:
        fail("valor fora da enumeração")
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                fail("campo obrigatório ausente: " + key)
        if schema.get("additionalProperties") is False:
            for key in set(value) - set(props):
                fail("campo extra: " + key)
        for key in set(value) & set(props):
            errors.extend(structural(value[key], props[key], root, path + "." + key))
    elif isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            fail("itens insuficientes")
        if schema.get("uniqueItems"):
            rendered = [json.dumps(item, sort_keys=True) for item in value]
            if len(rendered) != len(set(rendered)):
                fail("itens duplicados")
        for i, item in enumerate(value):
            errors.extend(structural(item, schema.get("items", {}), root, path + "[" + str(i) + "]"))
    elif isinstance(value, str):
        try:
            value.encode("utf-8", errors="strict")
        except UnicodeEncodeError:
            fail("Unicode inválido: surrogate isolado")
        if len(value) < schema.get("minLength", 0) or (schema.get("minLength", 0) > 0 and not value.strip()):
            fail("texto vazio")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            fail("padrão inválido")
        try:
            if schema.get("format") == "date":
                if not DATE.fullmatch(value):
                    raise ValueError("data ISO esperada")
                dt.date.fromisoformat(value)
            elif schema.get("format") == "date-time":
                timestamp(value)
        except ValueError:
            fail("formato de data/hora inválido")
    elif type(value) is int:
        if "minimum" in schema and value < schema["minimum"]:
            fail("abaixo do mínimo")
        if "maximum" in schema and value > schema["maximum"]:
            fail("acima do máximo")
    return errors

def semantic(data):
    errors = []
    def fail(message):
        errors.append(message)
    groups = ("atos", "fontes", "evidencias", "dispositivos", "relacoes", "conclusoes", "pendencias") + (("eventos",) if "eventos" in data else ())
    maps = {}
    for group in groups:
        maps[group] = {}
        for item in data[group]:
            if item["id"] in maps[group]:
                fail(group + ": ID duplicado " + item["id"])
            maps[group][item["id"]] = item
    def refs(values, group, label):
        for value in values:
            if value not in maps[group]:
                fail(label + ": referência inexistente " + group + "/" + value)
    pending_group = {"dispositivo": "dispositivos", "relacao": "relacoes",
                     "conclusao": "conclusoes", "fonte": "fontes", "evento": "eventos"}
    pending = set()
    for item in data["pendencias"]:
        if item["objeto_tipo"] == "escopo":
            if item["objeto_id"] != "escopo":
                fail(item["id"] + ": pendência geral deve usar objeto_id escopo")
        else:
            refs([item["objeto_id"]], pending_group[item["objeto_tipo"]], item["id"])
        pending.add((item["objeto_tipo"], item["objeto_id"]))
    def require_pending(kind, item_id):
        if (kind, item_id) not in pending:
            fail(item_id + ": pendência vinculada obrigatória")
    consulta = data["consulta"]
    query = timestamp(consulta["data_hora"])
    if consulta["universo"] == "fechado" and consulta["rota"] not in ("documentos", "sem_acesso"):
        fail("universo fechado incompatível com rota externa")
    for source in data["fontes"]:
        if source["sha256"] and not source["arquivo_captura"]:
            fail(source["id"] + ": hash sem cópia identificada")
        if source["tipo"] == "registro_historico" and source["temporalidade"] != "historica":
            fail(source["id"] + ": registro histórico não pode receber selo atual")
        if source["temporalidade"] == "atual" and (
            consulta["universo"] == "fechado" or consulta["rota"] not in ("web", "navegador", "dou")):
            fail(source["id"] + ": fonte atual sem rota externa permitida")
        if source["tipo"] == "documento_fornecido" and source["temporalidade"] == "atual":
            fail(source["id"] + ": documento fornecido não é conferência externa")
        if source["acesso"] == "nenhum":
            require_pending("fonte", source["id"])
        elif not source["acessada_em"]:
            fail(source["id"] + ": acesso sem data/hora")
        if source["acessada_em"] and timestamp(source["acessada_em"]) > query:
            fail(source["id"] + ": acesso posterior ao encerramento da consulta")
    for evidence in data["evidencias"]:
        refs([evidence["fonte_id"]], "fontes", evidence["id"])
        source = maps["fontes"].get(evidence["fonte_id"])
        if source and source["acesso"] == "nenhum":
            fail(evidence["id"] + ": fonte inacessível não sustenta evidência")
        if source and source["temporalidade"] == "historica" and not evidence["data_registro"]:
            fail(evidence["id"] + ": evidência histórica exige data do registro")
    for device in data["dispositivos"]:
        refs([device["ato_id"]], "atos", device["id"])
        refs(device["evidencia_ids"], "evidencias", device["id"])
        if device["estado"] == "pendente":
            require_pending("dispositivo", device["id"])
        elif not device["evidencia_ids"]:
            fail(device["id"] + ": exame ou inaplicabilidade exige evidência")
    for relation in data["relacoes"]:
        refs([relation["origem_ato_id"], relation["alvo_ato_id"]], "atos", relation["id"])
        refs(relation["dispositivo_ids"], "dispositivos", relation["id"])
        refs(relation["evidencia_ids"], "evidencias", relation["id"])
        for device_id in relation["dispositivo_ids"]:
            device = maps["dispositivos"].get(device_id)
            if device and device["ato_id"] != relation["alvo_ato_id"]:
                fail(relation["id"] + ": dispositivo atingido não pertence ao alvo")
            if device and relation["estado"] == "confirmada" and device["estado"] == "pendente":
                fail(relation["id"] + ": relação confirmada sobre dispositivo pendente")
        if relation["estado"] == "pendente":
            require_pending("relacao", relation["id"])
        elif relation["tipo"] != "citacao":
            sources = [maps["fontes"].get(maps["evidencias"][eid]["fonte_id"])
                       for eid in relation["evidencia_ids"] if eid in maps["evidencias"]]
            if not any(s and s["tipo"] in ("texto_normativo", "nota_portal", "documento_fornecido")
                       and s["identidade_conferida"] for s in sources):
                fail(relation["id"] + ": efeito normativo sem suporte documental identificado")
    for conclusion in data["conclusoes"]:
        refs(conclusion["dispositivo_ids"], "dispositivos", conclusion["id"])
        refs(conclusion["evidencia_ids"], "evidencias", conclusion["id"])
        if conclusion["estado"] != "confirmada":
            require_pending("conclusao", conclusion["id"])
        else:
            for device_id in conclusion["dispositivo_ids"]:
                device = maps["dispositivos"].get(device_id)
                if device and device["estado"] == "pendente":
                    fail(conclusion["id"] + ": conclusão confirmada sobre parte não examinada")
        if conclusion["verificacao_atual"]:
            if conclusion["estado"] != "confirmada" or consulta["universo"] != "aberto" or (
                consulta["rota"] not in ("web", "navegador", "dou")) or not data["completude"]["conferencia_temporal"]:
                fail(conclusion["id"] + ": alegação atual sem rota/conferência/estado compatíveis")
            for eid in conclusion["evidencia_ids"]:
                evidence = maps["evidencias"].get(eid)
                source = maps["fontes"].get(evidence["fonte_id"]) if evidence else None
                if not source or source["temporalidade"] != "atual" or not source["identidade_conferida"] or not source["acessada_em"]:
                    fail(conclusion["id"] + ": suporte histórico/fornecido/não identificado para alegação atual")
                elif timestamp(source["acessada_em"]).astimezone(query.tzinfo).date() != query.date():
                    fail(conclusion["id"] + ": suporte não consultado no dia desta consulta")
    coverage = data["completude"]
    refs(coverage["dispositivos_solicitados"], "dispositivos", "completude")
    for device in data["dispositivos"]:
        if device["id"] not in coverage["dispositivos_solicitados"]:
            fail(device["id"] + ": parte examinada não declarada no escopo")
    if coverage["cobertura"] == "integral":
        if data["pendencias"]:
            fail("cobertura integral incompatível com pendências materiais")
        if not coverage["dispositivos_solicitados"]:
            fail("cobertura integral sem dispositivos solicitados")
        if any(d["estado"] == "pendente" for d in data["dispositivos"]):
            fail("cobertura integral contém dispositivo pendente")
        used_sources = {e["fonte_id"] for e in data["evidencias"]}
        if any(s["id"] in used_sources and s["acesso"] != "integral" for s in data["fontes"]):
            fail("cobertura integral sustentada por fonte parcial/trecho")
    if consulta["rota"] == "sem_acesso":
        if coverage["cobertura"] != "sem_acesso" or data["evidencias"] or data["conclusoes"] or any(s["acesso"] != "nenhum" for s in data["fontes"]):
            fail("rota sem acesso incompatível com conteúdo recebido ou conclusão")
        if coverage["conferencia_temporal"]:
            fail("sem acesso não há conferência temporal")
    if coverage["cobertura"] == "sem_acesso" and (data["evidencias"] or data["conclusoes"]):
        fail("cobertura sem acesso contém evidências ou conclusões")
    if coverage["cobertura"] != "integral" and not data["pendencias"]:
        fail("cobertura incompleta exige pendência")
    return errors

def temporal_semantics(data):
    errors = []
    sources = {s["id"]: s for s in data["fontes"]}
    devices = {d["id"]: d for d in data["dispositivos"]}
    acts = {a["id"] for a in data["atos"]}
    evidences = {e["id"]: e for e in data["evidencias"]}
    pending = {(p["objeto_tipo"],p["objeto_id"]) for p in data["pendencias"]}
    covered = set()
    for source in sources.values():
        if source["temporalidade"] == "atual" and source["origem"] != "web":
            errors.append(source["id"]+": atualidade requer origem web")
        if data["consulta"]["universo"] == "fechado" and source["origem"] == "web":
            errors.append(source["id"]+": origem web em universo fechado")
        if source["origem"] == "registro_plugin" and source["temporalidade"] != "historica":
            errors.append(source["id"]+": registro do plugin conserva temporalidade histórica")
    for event in data["eventos"]:
        label=event["id"]
        if event["ato_id"] not in acts: errors.append(label+": ato inexistente")
        for did in event["dispositivo_ids"]:
            device=devices.get(did)
            if not device or device["ato_id"] != event["ato_id"]:
                errors.append(label+": dispositivo não pertence ao ato do evento")
            elif event["estado"] == "confirmado" and device["estado"] == "pendente":
                errors.append(label+": evento confirmado sobre dispositivo pendente")
        for eid in event["evidencia_ids"]:
            if eid not in evidences: errors.append(label+": evidência inexistente")
        if event["data_inicio"] and event["data_fim"] and event["data_fim"] < event["data_inicio"]:
            errors.append(label+": fim anterior ao início")
        if event["estado"] == "confirmado":
            support = [sources.get(evidences[eid]["fonte_id"]) for eid in event["evidencia_ids"] if eid in evidences]
            if not any(s and s["natureza"] in ("texto_normativo", "nota_portal") and s["identidade_conferida"] for s in support):
                errors.append(label+": evento normativo sem suporte documental identificado")
            if not event["evidencia_ids"] or (not event["data_inicio"] and not event["condicao"]):
                errors.append(label+": confirmação exige evidência e data ou condição expressa")
            covered.update(event["dispositivo_ids"])
        elif ("evento",label) not in pending:
            errors.append(label+": evento pendente exige pendência vinculada")
    if data["completude"]["conferencia_temporal"]:
        needed={d for d in data["completude"]["dispositivos_solicitados"] if d in devices and devices[d]["estado"] != "nao_aplicavel"}
        if not needed or not needed.issubset(covered):
            errors.append("Conferência temporal exige eventos fundamentados para cada dispositivo pertinente")
    return errors


def validate(data):
    version = data.get("schema_version") if isinstance(data, dict) else None
    schema = load_json(SCHEMA.with_name("resultado-1.0.0.schema.json") if version == "1.0.0" else SCHEMA)
    check_schema_keywords(schema)
    errors = structural(data, schema, schema)
    if errors: return errors
    if version == "1.0.0": return semantic(data)
    normalized = copy.deepcopy(data)
    for source in normalized["fontes"]:
        source["tipo"] = source["natureza"]
    errors = semantic(normalized)
    return errors + temporal_semantics(data)

def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("resultado", type=Path)
    args = parser.parse_args()
    try:
        errors = validate(load_json(args.resultado))
        print(json.dumps({"valido": not errors, "erros": errors,
                          "limite": "Não comprova verdade jurídica nem acesso real."}, ensure_ascii=False, indent=2))
        return 1 if errors else 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"valido": False, "erro_execucao": str(exc)}, ensure_ascii=False))
        return 2

if __name__ == "__main__":
    sys.exit(main())
