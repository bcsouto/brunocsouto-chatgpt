"""Run optional tools from another working directory using UTF-8 streams."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from test_editorial import SKILL, state, read
from test_022 import sample

HELPER = SKILL / "scripts" / "editorial_helper.py"
METRICS = SKILL / "scripts" / "desempenho.py"


def call(script, args, payload):
    with tempfile.TemporaryDirectory(prefix="outra pasta ") as cwd:
        return subprocess.run([sys.executable, "-B", "-S", str(script), *args],
                              input=payload, capture_output=True, cwd=cwd,
                              env={**os.environ, "PYTHONIOENCODING": "ascii"},
                              timeout=15)


class PortableTests(unittest.TestCase):
    def test_cross_platform_bytes(self):
        for sep in ("\n", "\r\n"):
            post = "Decisão 💡" + sep + "ação" + sep
            proc = call(HELPER, ["count","-"], b"\xef\xbb\xbf" + post.encode())
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(json.loads(proc.stdout)["character_count"], len(post))

    def test_limit(self):
        proc = call(HELPER, ["count","-", "--limit","2"], b"123")
        info = json.loads(proc.stdout)
        self.assertTrue(info["within_default_limit"])
        self.assertFalse(info["within_editorial_limit"])

    def test_no_limit(self):
        proc = call(HELPER, ["count","-","--no-limit"], b"a"*2901)
        info = json.loads(proc.stdout)
        self.assertIsNone(info["within_editorial_limit"])
        self.assertFalse(info["within_default_limit"])

    def test_invalid_limit(self):
        self.assertEqual(call(HELPER, ["count","-","--limit","0"], b"x").returncode, 2)

    def test_no_double_stdin(self):
        proc = call(HELPER, ["validate-audit","-","--post","-"], b"{}")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("entrada padrão", json.loads(proc.stdout)["erro_execucao"])

    def test_transfer_state(self):
        old = {**state(),"schema_version":"2.1.0","ultimo_post":"Ação\n😀"}
        migrated = call(HELPER, ["migrate-state","-"], json.dumps(old).encode())
        self.assertEqual(json.loads(migrated.stdout)["ultimo_post"], old["ultimo_post"])
        proc = call(HELPER, ["validate-state","-"], migrated.stdout)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(json.loads(proc.stdout)["valido"])

    def test_metrics_pipe(self):
        data = [sample(tema="regulação"),sample(tema="regulação")]
        proc = call(METRICS, ["-"], json.dumps(data,ensure_ascii=False).encode())
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["duplicatas"],1)

    def test_same_id_different_dates(self):
        data = [sample(),sample(horas=24,data="2026-01-02")]
        proc = call(METRICS, ["-"], json.dumps(data).encode())
        self.assertNotEqual(proc.returncode,0)
        self.assertIn("datas de publicação",proc.stderr.decode())

    def test_invalid_unicode(self):
        proc = call(METRICS, ["-"], json.dumps([sample(tema="\udfff")]).encode())
        self.assertNotEqual(proc.returncode,0)
        self.assertIn("Unicode inválido",proc.stderr.decode())

    def test_version_and_fallback(self):
        manifest = read("plugin.json")
        core = (SKILL / "SKILL.md").read_text(encoding="utf8")
        cases = read("tests/behavioral-cases.json")["cases"]
        for marker in ("/versao", "/versão", "Sem executor", "Otimiza.In " + manifest["version"]):
            self.assertIn(marker, core)
        self.assertIn(manifest["version"], next(c["expected"] for c in cases if c["id"]=="versao"))
        self.assertEqual(manifest["extensions"]["com.openai"]["interface"]["capabilities"], ["skills"])
        self.assertNotIn("products",read("skills/instructions/agents/openai.yaml")["policy"])
