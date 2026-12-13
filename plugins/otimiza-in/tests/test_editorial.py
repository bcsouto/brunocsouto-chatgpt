"""Regression tests: run from plugin root with python -B -m unittest discover -s tests -v."""
import copy
import importlib.util
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "instructions"
spec = importlib.util.spec_from_file_location("helper", SKILL / "scripts" / "editorial_helper.py")
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)

def read(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8-sig"))

def audit():
    return read("skills/instructions/assets/post-audit.example.json")

def state():
    return read("skills/instructions/assets/session-state.example.json")

POST = h.read_text(SKILL / "assets" / "post-exemplo.txt")

class Contracts(unittest.TestCase):
    def test_shipped_examples_and_count(self):
        self.assertEqual(len(POST), 144)
        self.assertTrue(h.validate_export("audit", audit(), POST)["valido"])
        self.assertTrue(h.validate_export("state", state())["valido"])
        self.assertEqual(state()["ultimo_post"], POST)

    def test_essential_pending_cannot_approve(self):
        for verdict in ("APROVADO", "APROVADO_COM_RESSALVAS"):
            a = audit()
            a.update(essential_pending=["Percentual central sem fonte."], verdict=verdict)
            self.assertFalse(h.validate_export("audit", a, POST)["valido"])

    def test_essential_pending_with_one_attention_blocks(self):
        a = audit()
        a["checks"][1]["status"] = "ATENCAO"
        a.update(essential_pending=["Percentual central sem fonte."],
                 editorial_result="AJUSTES_MENORES", publication_readiness="NAO_PRONTO",
                 verdict="REVISAR_ANTES_DE_PUBLICAR", priority_actions=["Obter a fonte do percentual."])
        self.assertTrue(h.validate_export("audit", a, POST)["valido"])

    def test_editorial_quality_can_be_good_while_not_ready(self):
        a = audit()
        a.update(essential_pending=["Falta decisão essencial do autor."],
                 publication_readiness="NAO_PRONTO", verdict="REVISAR_ANTES_DE_PUBLICAR",
                 priority_actions=["Resolver decisão."])
        self.assertTrue(h.validate_export("audit", a, POST)["valido"])
        a["publication_readiness"] = "PRONTO_NO_ESCOPO"
        self.assertFalse(h.validate_export("audit", a, POST)["valido"])

    def test_attention_thresholds(self):
        for n in range(12):
            with self.subTest(attentions=n):
                a = audit()
                for check in a["checks"][:n]:
                    check["status"] = "ATENCAO"
                if n:
                    a["priority_actions"] = ["Resolver as questões identificadas."]
                a["editorial_result"] = "ADEQUADO_NO_ESCOPO" if n == 0 else "AJUSTES_MENORES" if n <= 2 else "REVISAO_NECESSARIA"
                a["verdict"] = "APROVADO" if n == 0 else "APROVADO_COM_RESSALVAS" if n <= 2 else "REVISAR_ANTES_DE_PUBLICAR"
                a["publication_readiness"] = "PRONTO_NO_ESCOPO" if n <= 2 else "NAO_PRONTO"
                self.assertTrue(h.validate_export("audit", a, POST)["valido"])

    def test_partial_never_global_approval(self):
        a = audit()
        a.update(assessment_scope="PARCIAL")
        self.assertFalse(h.validate_export("audit", a, POST)["valido"])
        a.update(verdict="PUBLICACAO_NAO_AVALIADA", publication_readiness="NAO_AVALIADO")
        self.assertTrue(h.validate_export("audit", a, POST)["valido"])

    def test_failure_overrides_partial(self):
        a = audit()
        a["checks"][1]["status"] = "FALHA"
        a.update(assessment_scope="PARCIAL", editorial_result="REVISAO_NECESSARIA",
                 publication_readiness="NAO_PRONTO", verdict="REVISAR_ANTES_DE_PUBLICAR",
                 priority_actions=["Corrigir divergência documentada."])
        self.assertTrue(h.validate_export("audit", a, POST)["valido"])

    def test_length_default_and_user_limit(self):
        a = audit()
        post = "a" * 3100
        a["character_count"] = len(post)
        a["sha256_utf8"] = h.count_receipt(post)["sha256_utf8"]
        self.assertFalse(h.validate_export("audit", a, post)["valido"])
        a["editorial_limit"] = {"max_characters":3500,"source":"PEDIDO_USUARIO","reason":"Usuário pediu até 3500."}
        self.assertTrue(h.validate_export("audit", a, post)["valido"])
        a["editorial_limit"]["max_characters"] = 3000
        self.assertFalse(h.validate_export("audit", a, post)["valido"])
        a["editorial_limit"]["max_characters"] = None
        a["editorial_limit"]["reason"] = "Usuário pediu texto longo sem teto numérico."
        self.assertTrue(h.validate_export("audit", a, post)["valido"])

    def test_user_limit_requires_reason(self):
        a = audit()
        a["editorial_limit"] = {"max_characters":3500,"source":"PEDIDO_USUARIO","reason":None}
        self.assertFalse(h.validate_export("audit", a, POST)["valido"])
        a["editorial_limit"] = {"max_characters":3500,"source":"PADRAO","reason":None}
        self.assertFalse(h.validate_export("audit", a, POST)["valido"])

    def test_duplicate_criterion_and_missing_fields_rejected(self):
        a = audit()
        a["checks"][1] = copy.deepcopy(a["checks"][0])
        self.assertFalse(h.validate_export("audit", a, POST)["valido"])
        a = audit()
        del a["essential_pending"]
        self.assertFalse(h.validate_export("audit", a, POST)["valido"])

    def test_exact_needs_matching_text(self):
        self.assertFalse(h.validate_export("audit", audit())["valido"])
        self.assertFalse(h.validate_export("audit", audit(), POST + "x")["valido"])
        a = audit()
        a["count_mode"] = "ESTIMATED"
        del a["sha256_utf8"]
        self.assertTrue(h.validate_export("audit", a)["valido"])
        self.assertFalse(h.validate_export("audit", a, POST)["valido"])

    def test_draft_pending_long_text_preserved(self):
        s = state()
        text = "Texto com percentual ainda não verificado. " * 200
        s.update(ultimo_post=text, fase="RASCUNHO", estado_editorial="PENDENTE",
                 pendencias_essenciais=["Percentual ainda sem evidência."], status_fontes="PENDENTE",
                 alertas=["FONTE_LIMITADA"])
        self.assertTrue(h.validate_export("state", s)["valido"])
        self.assertEqual(s["ultimo_post"], text)
        s["estado_editorial"] = "PRONTO_NO_ESCOPO"
        self.assertFalse(h.validate_export("state", s)["valido"])

    def test_ready_length_requires_applicable_limit(self):
        s = state()
        s["ultimo_post"] = "x" * 2901
        self.assertFalse(h.validate_export("state", s)["valido"])
        s["limite_editorial"] = {"max_characters":3500,"source":"PEDIDO_USUARIO","reason":"Pedido de texto até 3500."}
        self.assertTrue(h.validate_export("state", s)["valido"])
        s["estado_editorial"] = "RASCUNHO"
        s["fase"] = "RASCUNHO"
        s["limite_editorial"] = {"max_characters":2900,"source":"PADRAO","reason":None}
        self.assertTrue(h.validate_export("state", s)["valido"])

    def test_no_text_pending_and_partial_known_sources(self):
        s = state()
        s.update(ultimo_post=None, fase="FONTES", estado_editorial="SEM_TEXTO",
                 status_fontes="PENDENTE", fontes_nomeadas=[{"nome":"Referência conhecida","data":None}],
                 pendencias_essenciais=["Falta trecho essencial."])
        self.assertTrue(h.validate_export("state", s)["valido"])

    def test_whitespace_and_extra_fields_rejected(self):
        s = state()
        s["ultimo_post"] = " \n\t"
        self.assertFalse(h.validate_export("state", s)["valido"])
        a = audit()
        a["checks"][0]["evidence"] = "  "
        self.assertFalse(h.validate_export("audit", a, POST)["valido"])
        a = audit()
        a["fake"] = 1
        self.assertFalse(h.validate_export("audit", a, POST)["valido"])

    def test_migration_is_lossless_and_not_auto_approved(self):
        old = read("tests/legacy-state.example.json")
        original = copy.deepcopy(old)
        s = h.migrate_state(old)
        self.assertEqual(old, original)
        for key in ("ultimo_post","fontes_nomeadas","preferencias_editoriais","tom","alertas"):
            self.assertEqual(s[key], old[key])
        self.assertEqual(s["estado_editorial"], "RASCUNHO")
        self.assertTrue(h.validate_export("state", s)["valido"])

    def test_legacy_validation_discloses_its_limit(self):
        result = h.validate_export("audit", read("tests/legacy-audit.example.json"), POST)
        self.assertTrue(result["valido"])
        self.assertIn("histórico", result["aviso_compatibilidade"])

    def test_lone_surrogate_rejected(self):
        s = state()
        s["ultimo_post"] = "\ud800"
        self.assertFalse(h.validate_export("state", s)["valido"])

    def test_unicode_receipt_and_line_endings(self):
        text = "é" + "e\u0301" + "😀" + "\r\n"
        self.assertEqual(h.count_receipt(text)["character_count"], 6)
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "sample.txt"
            p.write_bytes(b"\xef\xbb\xbf" + text.encode("utf-8"))
            self.assertEqual(h.read_text(p), text)

    def test_duplicate_json_keys_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "sample.json"
            p.write_text('{"a":1,"a":2}', encoding="utf-8")
            with self.assertRaises(ValueError):
                h.load_json(p)

    def test_cli_real_examples(self):
        commands = [
            ["count", str(SKILL / "assets/post-exemplo.txt")],
            ["validate-state", str(SKILL / "assets/session-state.example.json")],
            ["validate-audit", str(SKILL / "assets/post-audit.example.json"), "--post", str(SKILL / "assets/post-exemplo.txt")],
            ["migrate-state", str(ROOT / "tests/legacy-state.example.json")],
        ]
        for args in commands:
            with self.subTest(command=args[0]):
                result = subprocess.run([sys.executable, "-B", str(SKILL / "scripts/editorial_helper.py"), *args], capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                json.loads(result.stdout)

    def test_partial_scope_ignores_unexamined_and_retains_material_findings(self):
        a = audit()
        a.update(assessment_scope="PARCIAL", verdict="PUBLICACAO_NAO_AVALIADA",
                 publication_readiness="NAO_AVALIADO")
        for check in a["checks"]:
            check.update(status="NAO_AVALIADO", evidence="Fora da revisão da abertura.")
        self.assertFalse(h.validate_export("audit", a, POST)["valido"])
        opening = next(c for c in a["checks"] if c["criterion"] == "Abertura mobile")
        opening.update(status="OK", evidence="A abertura identifica a decisão.")
        self.assertTrue(h.validate_export("audit", a, POST)["valido"])
        a["assessment_scope"] = "COMPLETO"
        self.assertFalse(h.validate_export("audit", a, POST)["valido"])
        a["assessment_scope"] = "PARCIAL"
        a.update(essential_pending=["Falta evidência do percentual na abertura."],
                 priority_actions=["Confirmar a origem."], publication_readiness="NAO_PRONTO",
                 verdict="REVISAR_ANTES_DE_PUBLICAR")
        self.assertTrue(h.validate_export("audit", a, POST)["valido"])
        a["essential_pending"] = []
        opening["status"] = "FALHA"
        a["editorial_result"] = "REVISAO_NECESSARIA"
        self.assertTrue(h.validate_export("audit", a, POST)["valido"])

    def test_opening_only_does_not_judge_unexamined_post_length(self):
        post = "x" * 3000
        receipt = h.count_receipt(post)
        a = audit()
        a.update(assessment_scope="PARCIAL", character_count=len(post),
                 sha256_utf8=receipt["sha256_utf8"], verdict="PUBLICACAO_NAO_AVALIADA",
                 publication_readiness="NAO_AVALIADO")
        for check in a["checks"]:
            if check["criterion"] != "Abertura mobile":
                check.update(status="NAO_AVALIADO", evidence="Apenas a abertura foi avaliada.")
        self.assertTrue(h.validate_export("audit", a, post)["valido"])
        a["checks"][0]["status"] = "OK"
        self.assertFalse(h.validate_export("audit", a, post)["valido"])

    def test_exact_binds_bytes_and_estimated_omits_digest(self):
        a = audit()
        self.assertTrue(h.validate_export("audit", a, POST)["valido"])
        self.assertFalse(h.validate_export("audit", a, "X" * len(POST))["valido"])
        a["count_mode"] = "ESTIMATED"
        self.assertFalse(h.validate_export("audit", a)["valido"])
        del a["sha256_utf8"]
        self.assertTrue(h.validate_export("audit", a)["valido"])
        a["count_mode"] = "EXACT"
        self.assertFalse(h.validate_export("audit", a, POST)["valido"])
        a["sha256_utf8"] = "0" * 64
        self.assertFalse(h.validate_export("audit", a, POST)["valido"])

    def test_sources_survive_export_and_import(self):
        s = state()
        cited = {"nome": "Relatório Alfa", "data": None, "identificador": "ALFA-1",
                 "url": "https://example.org/relatorio-alfa", "localizacao": "p. 4",
                 "data_publicacao": "2025-05-10", "procedencias": ["CITADA_NO_MATERIAL"]}
        consulted = {"nome": "Nota Beta", "data": None, "localizacao": "seção 2",
                     "procedencias": ["CITADA_NO_MATERIAL", "CONSULTADA_DIRETAMENTE"],
                     "data_consulta": "2026-11-30"}
        s.update(status_fontes="FORNECIDAS", fontes_nomeadas=[cited, consulted])
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "retomada.json"
            path.write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
            restored = h.load_json(path)
        self.assertTrue(h.validate_export("state", restored)["valido"])
        self.assertEqual(restored, s)
        self.assertTrue(restored["preferencias_editoriais"]["referencias_sem_links"])
        cited["data_consulta"] = "2026-11-30"
        self.assertFalse(h.validate_export("state", s)["valido"])
        del cited["data_consulta"]
        cited["url"] = "URL desconhecida"
        self.assertFalse(h.validate_export("state", s)["valido"])

    def test_migration_from_200_preserves_limit_pending_and_untyped_date(self):
        old = state()
        old.update(schema_version="2.0.0", status_fontes="PENDENTE",
                   fontes_nomeadas=[{"nome": "Fonte herdada", "data": "maio de 2025"}],
                   estado_editorial="PENDENTE", fase="RASCUNHO",
                   pendencias_essenciais=["Falta conferir a edição."],
                   limite_editorial={"max_characters": 3500, "source": "PEDIDO_USUARIO",
                                     "reason": "Solicitados até 3500 caracteres."})
        result = h.migrate_state(old)
        self.assertEqual(result, {**old, "schema_version": "2.2.0"})
        old.update(fase="POS_GERACAO", estado_editorial="PRONTO_NO_ESCOPO",
                   pendencias_essenciais=[], status_fontes="FORNECIDAS")
        self.assertEqual(h.migrate_state(old)["estado_editorial"], "RASCUNHO")

    def test_historical_audit_has_no_content_identity_guarantee(self):
        a = audit()
        a["schema_version"] = "2.0.0"
        del a["sha256_utf8"]
        result = h.validate_export("audit", a, POST)
        self.assertTrue(result["valido"])
        self.assertIn("identidade", result["aviso_compatibilidade"])

    def test_behavioral_matrix_has_inputs_and_independent_results(self):
        matrix = read("tests/behavioral-cases.json")
        cases = {case["id"]: case for case in matrix["cases"]}
        self.assertEqual(len(cases), len(matrix["cases"]))
        for identifier in ("partial_opening", "compound_debug", "source_roundtrip",
                           "implicit_command", "skill_direct", "essential"):
            self.assertIn(identifier, cases)
        self.assertIn("retomada", cases["source_roundtrip"])
        for case in cases.values():
            self.assertFalse(re.search(r"\[(?:texto|versão|artigo)[^\]]*\]", case["prompt"]))
            self.assertEqual(set(case["resultados"]), set(matrix["hosts"]))
            for record in case["resultados"].values():
                self.assertEqual(record["versao"], matrix["plugin_version"])
                if record["status"] in ("PASSOU", "FALHOU"):
                    self.assertTrue(record["saida_observada"])

    def test_manifests_and_activation_policy(self):
        root = read("plugin.json")
        overlay = read(".codex-plugin/plugin.json")
        self.assertEqual(root["version"], read("tests/behavioral-cases.json")["plugin_version"])
        self.assertEqual(root["version"], overlay["version"])
        self.assertEqual(root["extensions"]["com.openai"]["interface"], overlay["interface"])
        for obj in (root, overlay):
            self.assertNotIn("review", obj["extensions"]["com.openai"])
        policy = (SKILL / "agents/openai.yaml").read_text(encoding="utf-8")
        self.assertIs(json.loads(policy)["policy"]["allow_implicit_invocation"], False)
        front = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[1]
        fields = dict(line.split(": ", 1) for line in front.strip().splitlines())
        self.assertEqual(fields["name"], "instructions")
        self.assertIsInstance(json.loads(fields["description"]), str)
        self.assertIn("ATIVACAO-TESTES.md", (SKILL / "SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual(root["name"], "otimiza-in")

    def test_local_markdown_links_exist(self):
        for file in ROOT.rglob("*.md"):
            for target in re.findall(r"\]\(([^)]+)\)", file.read_text(encoding="utf-8")):
                target = target.split("#")[0]
                if target and not target.startswith(("https://","http://")):
                    self.assertTrue((file.parent / target).is_file(), (file, target))

if __name__ == "__main__":
    unittest.main()
