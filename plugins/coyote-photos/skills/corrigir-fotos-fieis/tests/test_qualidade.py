from suporte import Case,Image,json
from comparacao import blind,score
from validacao import quality_report,difference_stats


class Qualidade(Case):
    def test_noop(self):
        out,r=self.run_cli("copy","--manual")
        self.assertIn("small_or_local_check_target",r["quality"]["flags"])
        self.assertFalse(r["quality"]["visual_approval"])

    def test_lost_texture(self):
        flat=Image.new("RGB",self.im.size,"gray")
        result=quality_report(self.im,flat,difference_stats(self.im,flat))
        self.assertIn("check_lost_texture",result["flags"])

    def test_score(self):
        self.assertEqual(score([10,0,0,0,0,0]),3)
        self.assertIsNone(score([10]*6,True))

    def test_compare(self):
        self.run_cli("two")
        folder=self.root/"blind"
        blind([self.src,self.root/"two.png"],folder)
        key=json.loads((folder/"chave.json").read_text("utf8"))
        self.assertEqual(set(key),{"A","B"})
        with Image.open(folder/"painel.png") as p:
            self.assertFalse(p.getexif())

    def test_aspect(self):
        self.im.transpose(Image.Transpose.ROTATE_90).save(self.root/"r.png")
        with self.assertRaises(ValueError):
            blind([self.src,self.root/"r.png"],self.root/"blind")
