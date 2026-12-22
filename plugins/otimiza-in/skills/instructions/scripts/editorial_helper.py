#!/usr/bin/env python3
"""Otimiza.In helper: deterministic local count and bundled-contract validation.

Standard library only. No network, mutations, inference of truth or generic
JSON Schema support. Only keywords used by the bundled schemas are supported.
"""
import argparse
from datetime import date
from urllib.parse import urlsplit, parse_qsl, unquote
import hashlib
import json
import math
import re
import sys
from pathlib import Path

VERSION = "2.3.0"
STATE_VERSION = "2.3.0"
FEED_LIMIT = 3000
AUDIT_VERSION = "2.1.0"
HISTORICAL_VERSIONS = ("1.3.0", "2.0.0")
SKILL = Path(__file__).resolve().parent.parent
UNIT = "unicode_code_points_no_normalization"
KEYWORDS = {"$schema", "$id", "title", "description", "type", "properties",
            "required", "additionalProperties", "enum", "const", "minimum",
            "maximum", "exclusiveMinimum", "minLength", "maxLength", "items",
            "minItems", "maxItems", "uniqueItems", "contains", "minContains",
            "maxContains", "pattern", "allOf", "anyOf", "if", "then", "else"}

OLD_STATES = HISTORICAL_VERSIONS + ("2.1.0", "2.2.0")

def read_text(path):
    # Decode bytes directly: Path.read_text would normalize CRLF on Windows.
    raw = sys.stdin.buffer.read() if str(path) == "-" else Path(path).read_bytes()
    return raw.decode("utf-8-sig")

def load_json(path):
    def reject_constant(value):
        raise ValueError("Constante JSON inválida: " + value)
    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Chave JSON duplicada: " + key)
            result[key] = value
        return result
    return json.loads(read_text(path), parse_constant=reject_constant,
                      object_pairs_hook=unique_keys)

def is_integer(value):
    return type(value) is int or (type(value) is float and math.isfinite(value) and value.is_integer())

def equal(a, b):
    if type(a) is bool or type(b) is bool:
        return type(a) is type(b) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(equal(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(equal(x, y) for x, y in zip(a, b))
    return a == b

def check_schema(schema):
    unknown = set(schema) - KEYWORDS
    if unknown:
        raise ValueError("Termos não suportados no schema: " + str(sorted(unknown)))
    for child in schema.get("properties", {}).values():
        check_schema(child)
    for key in ("items", "contains", "if", "then", "else"):
        if key in schema:
            check_schema(schema[key])
    for key in ("allOf", "anyOf"):
        for child in schema.get(key, []):
            check_schema(child)

def validate_schema(value, schema, path="$"):
    errors = []
    def fail(message):
        errors.append(path + ": " + message)
    types = schema.get("type")
    if types:
        types = [types] if isinstance(types, str) else types
        matches = {"null": value is None, "string": isinstance(value, str),
                   "integer": is_integer(value), "boolean": type(value) is bool,
                   "object": isinstance(value, dict), "array": isinstance(value, list)}
        if not any(matches.get(kind, False) for kind in types):
            fail("tipo inválido; esperado " + str(types))
            return errors
    if "const" in schema and not equal(value, schema["const"]):
        fail("valor constante incorreto")
    if "enum" in schema and not any(equal(value, item) for item in schema["enum"]):
        fail("valor fora da enumeração")
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                fail("campo obrigatório ausente: " + key)
        if schema.get("additionalProperties") is False:
            for key in set(value) - set(props):
                fail("campo extra: " + key)
        for key in value.keys() & props.keys():
            errors.extend(validate_schema(value[key], props[key], path + "." + key))
    elif isinstance(value, str):
        if "pattern" in schema and re.search(schema["pattern"], value) is None:
            fail("texto não atende ao padrão")
        if len(value) < schema.get("minLength", 0) or (schema.get("minLength", 0) > 0 and not value.strip()):
            fail("texto curto demais")
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            fail("texto acima do limite")
    elif isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            fail("itens insuficientes")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            fail("itens excedentes")
        if schema.get("uniqueItems") and any(
            equal(value[i], value[j]) for i in range(len(value)) for j in range(i)):
            fail("itens duplicados")
        if "items" in schema:
            for i, item in enumerate(value):
                errors.extend(validate_schema(item, schema["items"], path + "[" + str(i) + "]"))
        if "contains" in schema:
            count = sum(not validate_schema(item, schema["contains"]) for item in value)
            if count < schema.get("minContains", 1):
                fail("elementos correspondentes insuficientes")
            if "maxContains" in schema and count > schema["maxContains"]:
                fail("elementos correspondentes excedentes")
    elif type(value) in (int, float):
        for key, predicate in (("minimum", lambda a, b: a >= b),
                               ("maximum", lambda a, b: a <= b),
                               ("exclusiveMinimum", lambda a, b: a > b)):
            if key in schema and not predicate(value, schema[key]):
                fail("violação de " + key)
    for child in schema.get("allOf", []):
        errors.extend(validate_schema(value, child, path))
    if "anyOf" in schema and not any(not validate_schema(value, child) for child in schema["anyOf"]):
        fail("nenhuma alternativa válida")
    if "if" in schema:
        branch = "then" if not validate_schema(value, schema["if"]) else "else"
        if branch in schema:
            errors.extend(validate_schema(value, schema[branch], path))
    return errors

def check_source(source, index):
    errors = []
    for key in ("data_consulta", "data_publicacao"):
        if key not in source:
            continue
        try:
            if date.fromisoformat(source[key]).isoformat() != source[key]:
                raise ValueError
        except ValueError:
            errors.append(f"Fonte {index}: {key} exige data real AAAA-MM-DD. Preserve data literal em data.")
    if "url" in source:
        try:
            raw = source["url"]
            parts = urlsplit(raw)
            _ = parts.port
            params = parse_qsl(parts.query, keep_blank_values=True) + parse_qsl(parts.fragment, keep_blank_values=True)
            sensitive = {"access_token","refresh_token","token","auth","authorization","api_key","apikey",
                         "key","secret","signature","sig","expires","exp","se","sas","password","sessionid",
                         "jwt","policy","key_pair_id","code_verifier","credential","security_token"}
            keys = [unquote(k).lower().replace("-", "_") for k, v in params]
            if (parts.scheme not in ("https","http") or any(ch.isspace() for ch in raw) or not parts.hostname or parts.username is not None or "\\" in raw
                    or any(ord(c) < 32 for c in raw)
                    or any(k in sensitive or k.startswith(("x_amz_", "x_goog_"))
                           or k.endswith(("_token","_signature")) for k in keys)):
                raise ValueError
        except ValueError:
            errors.append(f"Fonte {index}: revise URL inválida, credenciais ou possível acesso temporário. Use endereço público ou omita a URL.")
    return errors


def count_receipt(text, max_characters=2900, destination="feed"):
    # Surrogates are not Unicode scalar values and cannot be encoded as UTF-8.
    encoded = text.encode("utf-8", errors="strict")
    return {"destination": destination,
            "feed_limit": FEED_LIMIT if destination in ("feed", "legenda") else None,
            "within_feed_limit": len(text) <= FEED_LIMIT if destination in ("feed","legenda") else None,
            "helper_version": VERSION, "character_count": len(text),
            "count_mode": "EXACT", "unit": UNIT,
            "sha256_utf8": hashlib.sha256(encoded).hexdigest(),
            "within_editorial_limit": None if max_characters is None else len(text) <= max_characters,
            "within_default_limit": len(text) <= 2900,
            "max_characters": max_characters,
            "limit": "Contagem local; não homologada com o contador LinkedIn."}

def validate_export(kind, data, post=None):
    name = "post-audit.schema.json" if kind == "audit" else "session-state.schema.json"
    version = data.get("schema_version") if isinstance(data, dict) else None
    historical = OLD_STATES if kind == "state" else HISTORICAL_VERSIONS
    if version in historical:
        name = "legacy/" + name.replace(".schema.json", f"-{version}.schema.json")
    elif version != (STATE_VERSION if kind == "state" else AUDIT_VERSION):
        return {"valido": False, "erros": ["schema_version não suportada"],
                "escopo": "contrato"}
    schema = load_json(SKILL / "references" / name)
    check_schema(schema)
    errors = validate_schema(data, schema)
    receipt = None
    if errors:
        return {"valido": False, "erros": errors, "escopo": "contrato"}
    # Reject escaped lone surrogates anywhere, including nested JSON strings.
    def check_strings(value, path="$"):
        if isinstance(value, str):
            try:
                value.encode("utf-8", errors="strict")
            except UnicodeEncodeError:
                errors.append(path + ": surrogate isolado não é texto Unicode válido")
        elif isinstance(value, dict):
            for key, item in value.items():
                check_strings(item, path + "." + key)
        elif isinstance(value, list):
            for i, item in enumerate(value):
                check_strings(item, path + "[" + str(i) + "]")
    check_strings(data)
    if errors:
        return {"valido": False, "erros": errors, "escopo": "contrato"}
    if kind == "audit":
        if data["count_mode"] == "EXACT" and post is None:
            errors.append("EXACT exige texto auditado em --post para conferir correspondência")
        if post is not None:
            receipt = count_receipt(post, data["editorial_limit"]["max_characters"] if version != "1.3.0" else 2900)
            if data["count_mode"] != "EXACT":
                errors.append("Texto disponível: reconte e use EXACT, sem manter estimativa")
            if data["character_count"] != receipt["character_count"]:
                errors.append("character_count não corresponde ao texto auditado")
            if version == "2.1.0" and data["count_mode"] == "EXACT" and data["sha256_utf8"] != receipt["sha256_utf8"]:
                errors.append("sha256_utf8 não corresponde ao texto auditado")
        scope = "contrato_e_texto" if post is not None else "contrato_da_estimativa"
    else:
        if version == STATE_VERSION:
            for index, source in enumerate(data["fontes_nomeadas"], 1):
                errors.extend(check_source(source, index))
        prefs = data.get("preferencias_editoriais", {})
        languages = prefs.get("idiomas_hashtags")
        quantity = prefs.get("quantidade_hashtags")
        if languages is not None and quantity is not None and len(languages) != quantity:
            errors.append("idiomas_hashtags exige um idioma por hashtag solicitada")
        if isinstance(data["ultimo_post"], str):
            receipt = count_receipt(data["ultimo_post"], data["limite_editorial"]["max_characters"] if version != "1.3.0" else 2900, data.get("destino","feed"))
            if not data["ultimo_post"].strip():
                errors.append("ultimo_post não pode conter apenas espaços")
        scope = "contrato_e_ultimo_post"
    if version != "1.3.0":
        if kind == "audit":
            maximum = data["editorial_limit"]["max_characters"]
            length_check = next(x for x in data["checks"] if x["criterion"] == "Limite de caracteres")
            length_assessed = length_check["status"] != "NAO_AVALIADO"
            if version == AUDIT_VERSION and length_assessed and data["character_count"] > FEED_LIMIT and length_check["status"] != "FALHA":
                errors.append("Auditoria interna do feed: acima de 3000 exige FALHA no canal")
            if length_assessed and maximum is not None and data["character_count"] > maximum and length_check["status"] != "FALHA":
                errors.append("Contagem acima do limite aplicável exige FALHA no limite de caracteres")
        elif data["estado_editorial"] == "PRONTO_NO_ESCOPO":
            maximum = data["limite_editorial"]["max_characters"]
            if version == STATE_VERSION and receipt["within_feed_limit"] is False:
                errors.append("Acima de 3000 para o feed ou legenda. Preserve o rascunho integral e prepare versão compatível.")
            if maximum is not None and len(data["ultimo_post"]) > maximum:
                errors.append("Texto acima do limite aplicável deve permanecer rascunho, sem perda do conteúdo")
    warning = (f"Contrato histórico {version}: não comprova prontidão atual nem identidade do texto auditado."
               if version in historical else None)
    return {"valido": not errors, "erros": errors, "escopo": scope,
            "aviso_compatibilidade": warning,
            "recibo": receipt,
            "limite": "Não verifica fatos, fontes, preferência editorial ou contagem da plataforma."}

def migrate_state(data):
    """Preserve legacy content without manufacturing a new editorial assessment."""
    if not isinstance(data, dict) or data.get("schema_version") not in OLD_STATES:
        raise ValueError("migrate-state aceita estados 1.3.0, 2.0.0, 2.1.0 ou 2.2.0")
    result = validate_export("state", data)
    if not result["valido"]:
        raise ValueError("Estado legado inválido: " + "; ".join(result["erros"]))
    migrated = json.loads(json.dumps(data))
    migrated["schema_version"] = STATE_VERSION
    if data["schema_version"] == "1.3.0":
        migrated["limite_editorial"] = {"max_characters": 2900, "source": "PADRAO", "reason": None}
        migrated["pendencias_essenciais"] = [
            "Reavaliar alerta herdado: " + alert
            for alert in data["alertas"] if alert in ("SENSIBILIDADE", "QUALIDADE", "FONTE_LIMITADA")
        ]
    if data["ultimo_post"] is None:
        migrated["estado_editorial"] = "SEM_TEXTO"
    else:
        migrated["fase"] = "RASCUNHO"
        migrated["estado_editorial"] = "PENDENTE" if migrated["pendencias_essenciais"] else "RASCUNHO"
    checked = validate_export("state", migrated)
    if not checked["valido"]:
        raise ValueError("Falha na migração: " + "; ".join(checked["erros"]))
    return migrated

def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    count = sub.add_parser("count")
    count.add_argument("post", type=Path)
    count.add_argument("--destino", choices=("feed","legenda","artigo","roteiro","outro"), default="feed")
    limits = count.add_mutually_exclusive_group()
    limits.add_argument("--limit", type=int, default=2900)
    limits.add_argument("--no-limit", action="store_true")
    audit = sub.add_parser("validate-audit")
    audit.add_argument("export", type=Path)
    audit.add_argument("--post", type=Path)
    state = sub.add_parser("validate-state")
    state.add_argument("export", type=Path)
    migration = sub.add_parser("migrate-state")
    migration.add_argument("export", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "validate-audit" and str(args.export) == str(args.post) == "-":
            raise ValueError("Use a entrada padrão para apenas um dos dois documentos.")
        if args.command == "migrate-state":
            result = migrate_state(load_json(args.export))
            code = 0
        elif args.command == "count":
            if args.limit < 1:
                raise ValueError("O limite editorial deve ser um inteiro positivo.")
            result = count_receipt(read_text(args.post), None if args.no_limit else args.limit, args.destino)
            code = 0
        else:
            kind = "audit" if args.command == "validate-audit" else "state"
            post_path = getattr(args, "post", None)
            result = validate_export(kind, load_json(args.export),
                                     read_text(post_path) if post_path else None)
            code = 0 if result["valido"] else 1
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return code
    except (OSError, ValueError, KeyError, TypeError, OverflowError, RecursionError) as exc:
        print(json.dumps({"valido": False, "erro_execucao": str(exc)}, ensure_ascii=False))
        return 2

if __name__ == "__main__":
    sys.exit(main())
