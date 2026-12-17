"""Local tests for state compatibility, editorial controls and grouped observations."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from test_editorial import h, state, audit, POST, SKILL, read

sys.path.insert(0, str(SKILL / "scripts"))
from desempenho import summarize
sys.path.pop(0)


def sample(**kw):
    return {**dict(id="a", grupo="A", data="2026-01-01", horas=168, tema="normas",
                   formato="texto", distribuicao="original organico",
                   impressoes=150, engajamentos=3), **kw}


class UpdateTests(unittest.TestCase):
    def test_preferences_roundtrip(self):
        s = state()
        for intensity in ("conservadora", "ampla", "reescrita"):
            s["preferencias_editoriais"].update(quantidade_hashtags=3,
                idiomas_hashtags=["pt-BR","pt-BR","en"], intensidade_revisao=intensity,
                explicacao_siglas="primeira_ocorrencia_pt_br")
            restored = json.loads(json.dumps(s))
            self.assertEqual(restored, s)
            self.assertTrue(h.validate_export("state", restored)["valido"])

    def test_mismatched_languages(self):
        s = state()
        s["preferencias_editoriais"]["idiomas_hashtags"] = ["en"]
        self.assertFalse(h.validate_export("state", s)["valido"])
        s["preferencias_editoriais"]["idiomas_hashtags"] = []
        self.assertTrue(h.validate_export("state", s)["valido"])

    def test_invalid_preferences(self):
        for prefs in (dict(idiomas_hashtags=["xx!"]), dict(explicacao_siglas="yes"),
                      dict(intensidade_revisao="total"), dict(idiomas_hashtags="en")):
            self.assertFalse(h.validate_export("state", {**state(), "preferencias_editoriais":prefs})["valido"])

    def test_210_migration_preserves_sources_draft_and_preferences(self):
        old = {**state(), "schema_version":"2.1.0","fase":"RASCUNHO",
               "estado_editorial":"PENDENTE","pendencias_essenciais":["Checar escopo."],
               "status_fontes":"PENDENTE","fontes_nomeadas":[{"nome":"Alfa","data":None,
               "procedencias":["CITADA_NO_MATERIAL"],"identificador":"a"}]}
        self.assertTrue(h.validate_export("state", old)["aviso_compatibilidade"])
        self.assertEqual(h.migrate_state(old), {**old,"schema_version":"2.3.0"})

    def test_210_no_inherited_approval(self):
        old = {**state(),"schema_version":"2.1.0"}
        self.assertEqual(h.migrate_state(old)["estado_editorial"],"RASCUNHO")
        self.assertEqual(old["estado_editorial"],"PRONTO_NO_ESCOPO")

    def test_audit_remains_210(self):
        self.assertTrue(h.validate_export("audit",audit(),POST)["valido"])
        self.assertFalse(h.validate_export("audit",{**audit(),"schema_version":"2.2.0"},POST)["valido"])

    def test_deduplication(self):
        out = summarize([sample(),sample(),sample(id="b",impressoes=50,engajamentos=1)])
        self.assertEqual(out["duplicatas"],1)
        g = out["grupos"][0]
        self.assertEqual((g["impressoes"],g["n"],g["mediana"],g["por_mil"]),(200,2,100,20))

    def test_conflict(self):
        with self.assertRaises(ValueError):
            summarize([sample(),sample(impressoes=10)])

    def test_separate_groups(self):
        rows = [sample(),sample(horas=24),sample(id="b",tema="estudo"),
                sample(id="c",formato="pdf"),sample(id="d",distribuicao="promovido"),
                sample(id="e",grupo="B")]
        self.assertEqual(len(summarize(rows)["grupos"]),6)

    def test_missing_not_zero(self):
        self.assertIsNone(summarize([sample(),sample(id="b",engajamentos=None)])["grupos"][0]["por_mil"])
        self.assertIsNone(summarize([sample(impressoes=0,engajamentos=0)])["grupos"][0]["por_mil"])
        self.assertEqual(summarize([sample(engajamentos=0)])["grupos"][0]["por_mil"],0)

    def test_reject_bad_observations(self):
        for rows in ([],[{}],[sample(horas=0)],[sample(impressoes=True)],
                     [sample(impressoes=-1)],[sample(data="2026-02-31")],[sample(id=" ")],
                     [sample(campo_desconhecido=200)],[sample(alcance=-1)],[sample(engajamentos=-1)]):
            with self.assertRaises(ValueError):
                summarize(rows)

    def test_observations_cli(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "data.json"
            path.write_text(json.dumps([sample()]), encoding="utf8")
            value = subprocess.check_output([sys.executable,"-B",str(SKILL/"scripts/desempenho.py"),str(path)])
            self.assertEqual(json.loads(value)["grupos"][0]["por_mil"],20)

    def test_current_scenarios(self):
        matrix = read("tests/behavioral-cases.json")
        ids = {item["id"] for item in matrix["cases"]}
        self.assertTrue({"noticia","abertura_preservada","voz","conservadora","densidade",
                         "formato_comparacao","serie","pesquisa_seletiva","preferencias",
                         "ranking","janelas","pares"} <= ids)
        self.assertEqual(matrix["plugin_version"], read("plugin.json")["version"])
