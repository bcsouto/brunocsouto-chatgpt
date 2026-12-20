"""Regressão do recebimento. Registros sintéticos e nenhum acesso externo."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/auditar-evidencias/scripts"
RECEBER = SCRIPTS / "receber_ecossistema.py"
MARCA = "TEXTO-NAO-REPRODUZIR"


def amostra():
    return dict(versao="2.0.0", caso="FICTICIO", universo="aberto", data_referencia="2026-12-14",
                limites=["Triagem documental. Confirmar a fonte primária antes de alterar a base.",
                         "Publicação [2026-12-07T00:00:00-03:00, 2026-12-14T00:00:00-03:00). Corte 2026-12-14T09:00:00-03:00."],
                evidencias=[dict(id="E-A1", fonte="https://example.org/aviso", localizador="item 2", trecho=MARCA)],
                itens=[dict(id="C-A1", texto="Consulta simulada", publicado="2026-12-07T00:00:00-03:00",
                            localizado="2026-12-14T09:00:00-03:00", prioridade="P0 preliminar", camada="hipotese",
                            suporte="nao_verificada", evidencias=["E-A1"], chave=None, valor=None)])


class Recepcao(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.path = Path(t.name).resolve() / "registro.json"
        self.d = amostra()
        self.item = self.d["itens"][0]
        self.ev = self.d["evidencias"][0]

    def gravar(self):
        self.path.write_text(json.dumps(self.d), encoding="utf-8-sig")

    def executar(self, ok=False, path=None):
        p = subprocess.run([sys.executable, "-B", RECEBER, path or self.path], capture_output=True, timeout=15)
        self.assertEqual(p.returncode, 0 if ok else 1, p.stderr)
        self.assertNotIn(MARCA.encode(), p.stdout + p.stderr)
        self.assertNotIn(b"Traceback", p.stderr)
        if ok:
            return json.loads(p.stdout)
        self.assertIn(b"recusado", p.stderr)
        self.assertFalse(p.stdout)

    def mudar(self, obj, campo, valores):
        anterior = obj.get(campo)
        for v in valores:
            with self.subTest(campo=campo, valor=v):
                obj[campo] = v
                self.gravar()
                self.executar()
        obj[campo] = anterior

    def test_prioridades_e_limites_inclusivos(self):
        for prioridade in ("P0 preliminar", "P0", "P1", "P2", "P3"):
            self.item["prioridade"] = prioridade
            self.gravar()
            antes = self.path.read_bytes()
            r = self.executar(True)
            self.assertEqual(r["estado"], "pendente_de_verificacao")
            self.assertEqual(r["itens"], r["prioridades"][prioridade])
            self.assertEqual(sum(r["prioridades"].values()), 1)
            self.assertEqual(antes, self.path.read_bytes())
            self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_sem_promocao(self):
        self.mudar(self.item, "suporte", ["sustentada", "parcialmente_sustentada"])
        self.mudar(self.item, "camada", ["fato", "recomendacao"])
        self.mudar(self.item, "prioridade", ["urgente", None])

    def test_janela(self):
        self.mudar(self.item, "publicado", ["2026-12-14T00:00:00-03:00", "2026-12-06T23:59:59-03:00", "2026-12-10T12:00:00"])
        self.mudar(self.item, "localizado", ["2026-12-14T09:00:01-03:00", "2026-12-06T23:59:59-03:00"])
        self.mudar(self.d, "data_referencia", ["2026-12-15"])
        self.mudar(self.d, "limites", [[], ["outro", "sem corte"]])

    def test_vinculos(self):
        self.mudar(self.item, "evidencias", [[], ["E-A2"], ["E-A1", "E-A1"]])
        self.mudar(self.item, "id", ["C-A2", "C- ", "E-A1"])
        self.mudar(self.d, "evidencias", [[self.ev, dict(self.ev, id="E-A2")]])

    def test_fontes(self):
        self.mudar(self.ev, "fonte", ["http://example.org", "https://example.org?a=1", "https://example.org/#a",
                                      "https://@example.org", "https://example.org:99999", "https://example.org/ a"])

    def test_minimizacao(self):
        self.mudar(self.ev, "trecho", ["teste@example.org", "token=X", "senha=X", "A"*4097])

    def test_perfil(self):
        self.mudar(self.d, "versao", ["1.1.0", "2.2.1"])
        self.mudar(self.d, "universo", ["fechado"])
        self.mudar(self.d, "itens", [[], [self.item]*251])
        self.mudar(self.d, "desconhecido", [True])

    def test_chave_duplicada(self):
        self.path.write_text('{"caso":"outro",'+json.dumps(self.d)[1:], encoding="utf8")
        self.executar()

    def test_arquivo_excessivo(self):
        with self.path.open("wb") as f:
            f.truncate(10*1024*1024+1)
        self.executar()

    def test_link(self):
        self.gravar()
        link = self.path.with_suffix(".link")
        try:
            link.symlink_to(self.path)
        except OSError:
            self.skipTest("Links indisponíveis")
        self.executar(path=link)

    def test_ponte_compartilhada(self):
        self.gravar()
        files = list(ROOT.glob("skills/*/scripts/bridge.py"))
        self.assertEqual(len(files), 3)
        self.assertEqual(len({f.read_bytes() for f in files}), 1)
        for f in files:
            subprocess.run([sys.executable, "-B", f, "validar", self.path], capture_output=True, check=True, timeout=15)
