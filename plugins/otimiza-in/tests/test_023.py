"""Release gates for channel, recovery, analytics and the 12-case protocol."""
import json
import copy
import unittest
import re
import subprocess
import sys
from test_editorial import h, state, audit, ROOT, SKILL, read
from test_022 import sample, summarize


def long_state(n=3100, cap=3500, target="feed"):
    return dict(state(), ultimo_post="a"*n, destino=target, limite_editorial={
        "max_characters":cap, "source":"PEDIDO_USUARIO", "reason":"Texto longo solicitado"})


def sourced(**kw):
    source = dict(nome="Alfa", data="maio", procedencias=["CONSULTADA_DIRETAMENTE"])
    source.update(kw)
    return dict(state(), status_fontes="FORNECIDAS", fontes_nomeadas=[source])


def valid(s):
    return h.validate_export("state", s)["valido"]


class Channel(unittest.TestCase):
    def test_boundaries(self):
        for n in (2899,2900,2901,2999,3000,3001,3100):
            for limit in (2900,3500,None):
                s = long_state(n,limit)
                self.assertEqual(valid(s), n<=3000 and (limit is None or n<=limit))
                receipt = h.count_receipt(s["ultimo_post"],limit)
                self.assertEqual(receipt["within_feed_limit"], n<=3000)
                self.assertEqual(receipt["within_default_limit"], n<=2900)

    def test_caption_and_long_copy(self):
        for target in ("feed","legenda"):
            s = long_state(target=target)
            self.assertFalse(valid(s))
            s.update(fase="RASCUNHO",estado_editorial="RASCUNHO")
            self.assertTrue(valid(s))
            self.assertEqual(s["ultimo_post"],"a"*3100)

    def test_default_destination(self):
        s=long_state()
        del s["destino"]
        self.assertFalse(valid(s))

    def test_non_feed(self):
        for target in ("artigo","roteiro","outro"):
            self.assertTrue(valid(long_state(target=target)))
            self.assertIsNone(h.count_receipt("a"*3100,3500,target)["within_feed_limit"])
        self.assertFalse(valid(long_state(target="erro")))

    def test_audit_3100_regression(self):
        post="a"*3100
        for cap in (3500,None):
            a=audit()
            a.update(sha256_utf8=h.count_receipt(post)["sha256_utf8"],character_count=len(post),
                     editorial_limit=long_state(cap=cap)["limite_editorial"])
            self.assertFalse(h.validate_export("audit",a,post)["valido"])
            a["checks"][0]["status"]="FALHA"
            a.update(editorial_result="REVISAO_NECESSARIA",verdict="REVISAR_ANTES_DE_PUBLICAR",
                     publication_readiness="NAO_PRONTO",priority_actions=["Ajustar para o canal"])
            self.assertTrue(h.validate_export("audit",a,post)["valido"])

    def test_cli_channel(self):
        result=json.loads(subprocess.check_output([sys.executable,"-B",str(SKILL/"scripts/editorial_helper.py"),
            "count","-","--no-limit","--destino","legenda"],input=b"a"*3100))
        self.assertIsNone(result["within_editorial_limit"])
        self.assertFalse(result["within_feed_limit"])


class Continuity(unittest.TestCase):
    def test_real_dates(self):
        for field in ("data_publicacao","data_consulta"):
            self.assertTrue(valid(sourced(**{field:"2024-02-29"})))
            for v in ("2026-02-29","2026-02-31","20260201","31/02/2026"):
                self.assertFalse(valid(sourced(**{field:v})))

    def test_private_links(self):
        for link in ("https://{}@{}".format("demo", "example.org"),"https://example.org/?token=demo",
                     "https://example.org/?X-Amz-Signature=s",
                     "https://example.org/#access_token=s",
                     "https://example.org/?%73ig=demo","https://example.org/?api_key=x"):
            self.assertFalse(valid(sourced(url=link)))
        self.assertTrue(valid(sourced(url="https://example.org/?id=7#p4")))

    def test_context_roundtrip(self):
        s=dict(state(),publico="Farmacêuticos",objetivo="Relatar meu método",versao_base="B",
               versao_plugin="0.23.0",formato_editorial="opiniao",destino="feed")
        s["preferencias_editoriais"]["tracos_autorais"]=["Períodos curtos"]
        restored=json.loads(json.dumps(s))
        self.assertTrue(valid(restored))
        self.assertEqual(restored,s)
        self.assertFalse(valid(dict(s, publico=" ")))
        self.assertFalse(valid(dict(s, formato_editorial="inválido")))

    def test_old_220_draft(self):
        s=long_state()
        del s["destino"]
        s.update(schema_version="2.2.0")
        before=copy.deepcopy(s)
        self.assertTrue(valid(s))
        out=h.migrate_state(s)
        self.assertEqual(out["estado_editorial"],"RASCUNHO")
        self.assertEqual(out["ultimo_post"],s["ultimo_post"])
        self.assertEqual(out["schema_version"],"2.3.0")
        self.assertEqual(before,s)
        self.assertTrue(valid(out))

    def test_legacy_source_review(self):
        s=sourced(data_consulta="2026-02-31")
        s.update(schema_version="2.2.0")
        self.assertTrue(valid(s))
        with self.assertRaises(ValueError):
            h.migrate_state(s)
        self.assertEqual(s["fontes_nomeadas"][0]["data"],"maio")

    def test_all_contract_keywords(self):
        schemas=list(SKILL.rglob("*.schema.json"))
        self.assertEqual(len(schemas),8)
        for p in schemas:
            h.check_schema(h.load_json(p))


class Analytics(unittest.TestCase):
    def test_actions(self):
        b=sample(impressoes=100,alcance=80,salvamentos=2,envios=4,visitas_perfil=3,
                 seguidores_ganhos=1,cliques_links=8,impressoes_fora_da_rede=10)
        g=summarize([b,b])["grupos"][0]
        self.assertEqual(g["n"],1)
        self.assertEqual(g["mediana_alcance"],80)
        self.assertEqual(g["acoes_por_mil"]["envios"],40)
        self.assertEqual(g["rede"]["percentual_fora_da_rede"],10)
        self.assertFalse(g["rede"]["percentual_fora_da_rede_estimado"])

    def test_partial_missing(self):
        g=summarize([sample(alcance=78,salvamentos=2),sample(id="b")])["grupos"][0]
        self.assertIsNone(g["acoes_por_mil"]["salvamentos"])
        self.assertEqual(g["n_alcance"],1)
        self.assertEqual(g["mediana_alcance"],78)

    def test_network_weight(self):
        g=summarize([sample(impressoes=100,percentual_fora_da_rede=10),
                     sample(id="b",impressoes=300,percentual_fora_da_rede=30)])["grupos"][0]
        self.assertEqual(g["rede"]["percentual_fora_da_rede"],25)
        self.assertTrue(g["rede"]["percentual_fora_da_rede_estimado"])
        self.assertIsNone(g["rede"]["impressoes_fora_da_rede"])

    def test_inconsistent_network(self):
        for kw in (dict(impressoes_na_rede=140,percentual_fora_da_rede=50),dict(percentual_fora_da_rede=110),dict(impressoes_fora_da_rede=151),
                   dict(impressoes_na_rede=99,impressoes_fora_da_rede=100),
                   dict(percentual_fora_da_rede=51,percentual_na_rede=80),
                   dict(impressoes_na_rede=1,percentual_na_rede=50),dict(envios=-1),
                   dict(salvamentos=True),dict(alcance=1.5)):
            with self.assertRaises(ValueError):
                summarize([sample(**kw)])

    def test_change_aware(self):
        for reason in (None,"Revisão da classificação"):
            result=summarize([sample(),sample(horas=24,formato="video",grupo="B",motivo_reclassificacao=reason)])
            issue=result["avisos"][0]
            self.assertEqual(set(issue["campos"]),{"grupo","formato"})
            self.assertEqual(issue["motivo"],reason)
            self.assertEqual(result["comparacao_pendente"],reason is None)

    def test_separate_definitions(self):
        rows=[sample(definicao_engajamentos="ações"),sample(id="b",definicao_engajamentos="reações"),
              sample(id="c",versao_plugin="0.22.3"),sample(id="d",versao_plugin="0.23.0")]
        self.assertEqual(len(summarize(rows)["grupos"]),4)

    def test_no_denominator(self):
        g=summarize([sample(impressoes=0,engajamentos=0,salvamentos=0)])["grupos"][0]
        self.assertIsNone(g["por_mil"])
        self.assertIsNone(g["acoes_por_mil"]["salvamentos"])

    def test_scenario_metrics(self):
        a=sample(impressoes=100,salvamentos=2,percentual_fora_da_rede=10,horas=24)
        b=sample(id="b",grupo="B",impressoes=80,salvamentos=4,percentual_fora_da_rede=25,horas=24)
        c=sample(id="c",grupo="C",impressoes=200)
        result=summarize([a,a,b,c])
        self.assertEqual(result["duplicatas"],1)
        self.assertEqual([x["acoes_por_mil"]["salvamentos"] for x in result["grupos"]],[20,50,None])


class Release(unittest.TestCase):
    def test_inventory(self):
        for p in ROOT.rglob("*.json"):
            h.load_json(p)
        a=read("plugin.json")
        b=read(".codex-plugin/plugin.json")
        for k in ("name","version","description","author","homepage"):
            self.assertEqual(a[k],b[k])
        self.assertEqual(a["extensions"]["com.openai"]["publication"],b["extensions"]["com.openai"]["publication"])
        self.assertEqual(len(list(ROOT.glob("skills/*/SKILL.md"))),1)
        for field in ("logo","composerIcon"):
            self.assertTrue((ROOT/b["interface"][field]).is_file())

    def test_each_command(self):
        matrix=read("tests/behavioral-cases.json")
        self.assertEqual(len(set(matrix["compact"])),12)
        for c in matrix["cases"]:
            self.assertNotIn("2.2.0",c["expected"])
        self.assertTrue(set(matrix["compact"]) <= {c["id"] for c in matrix["cases"]})
        for cmd in ("revisar","debug","variar","comparar","estilo","autenticidade",
                    "fontes","atualizar","carrossel","desempenho","versao","versão"):
            for body in ((SKILL/"SKILL.md").read_text(encoding="utf8"),
                         (ROOT/"README.md").read_text(encoding="utf8"),
                         read(".codex-plugin/plugin.json")["interface"]["longDescription"],
                         " ".join(c["prompt"] for c in matrix["cases"])):
                self.assertIn("/"+cmd,body)

    def test_boundaries_of_package(self):
        for p in ROOT.rglob("*.md"):
            for ref in re.findall(r"\]\(([^)]+)\)",p.read_text(encoding="utf8")):
                if ref.startswith("https://"):
                    continue
                target,_,anchor=ref.partition("#")
                q=(p.parent/target).resolve()
                self.assertIn(ROOT.resolve(),q.parents)
                self.assertTrue(q.is_file(),ref)
                if anchor:
                    headings=re.findall(r"^#+ (.+)$",q.read_text(encoding="utf8"),re.M)
                    self.assertIn(anchor,[re.sub(r"[^\w -]","",x.lower()).replace(" ","-") for x in headings])
