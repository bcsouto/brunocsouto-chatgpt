from suporte import Case,S,Image,ImageChops,ImageDraw,subprocess,sys,json
from PIL import ImageFilter
from hibrida import combine
from metricas import ssim,grid_evidence
from ampliacao_inteligente import recommend
from selecao_candidatos import shortlist,rank
from pipeline import COMMANDS


class Release07(Case):
    def pipe(self,*args,fail=False):
        r=subprocess.run([sys.executable,str(S/"pipeline.py"),*map(str,args)],
                         stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        if fail:
            self.assertNotEqual(r.returncode,0)
        else:
            self.assertEqual(r.returncode,0,r.stderr)
        return r.stdout.decode("utf8","replace")

    def test_adaptive_controls(self):
        _,r=self.run_cli("controlled","--mode","intenso","--clarity",".55","--rolloff",".55",
                         "--denoise",".245","--gamma",".9","--shadows",".19","--deblur",".32")
        self.assertEqual(r["audit"]["curve"],"adaptive")
        self.assertEqual(r["audit"]["noise"],"manual")
        self.assertEqual(r["audit"]["edges"],"adaptive")
        self.assertNotEqual(r["detail"]["profile"],"off")

    def test_local(self):
        o,r=self.run_cli("local","--shadows",".25","--shadow-region","0","0",".25",".25")
        self.assertEqual(r["audit"]["reason"],"local_only")
        self.assertFalse(ImageChops.difference(o,self.im).crop((64,0,128,96)).getbbox())

    def test_regional(self):
        out,r=self.run_cli("plus","--faces","1","--plus-region","0","0","1","1",
                           "--hair-region","0","0",".4",".4","--fabric-region",".3",".4",".8",".9",
                           "--background-region",".8",".1","1",".9")
        self.assertEqual(len(r["regional"]),4)
        self.assertTrue(r["audit"]["regional_filters"])
        self.assertEqual(r["regional"][0]["kind"],"F2+")
        self.assertGreater(r["regional"][0]["plan"]["cap"],0)
        self.assertIn("laplacian_variance",r["regional"][0]["output"])

    def test_overlap(self):
        out,r=self.run_cli("both","--protect-region",".25",".25",".75",".75","--plus-region","0","0","1","1")
        self.assertFalse(ImageChops.difference(out,self.im).crop((32,24,96,72)).getbbox())

    def test_reject_unauthorized(self):
        self.run_cli("g","--workflow","hibrida","--guided-region","0","0","1","1",fail=True)
        self.run_cli("g","--face-ai-authorized","--guided-region","0","0","1","1",fail=True)

    def guided(self):
        base,_=self.run_cli("base","--workflow","hibrida","--guided-region","0","0",".75","1",
                            "--face-ai-authorized")
        m=Image.new("L",base.size)
        m.paste(255,(0,0,96,96))
        m.save(self.root/"mask.png")
        c=base.filter(ImageFilter.UnsharpMask(radius=1.4,percent=130,threshold=1))
        c.save(self.root/"candidate.png")
        return base,[self.root/(n+".png") for n in ("base","candidate","mask","result")]

    def test_guided_bounds(self):
        base,paths=self.guided()
        r=combine(*paths,"facial-detail")
        with Image.open(paths[-1]) as edited:
            diff=ImageChops.difference(base,edited)
            self.assertIsNotNone(diff.getbbox())
            self.assertLessEqual(max(h for l,h in diff.getextrema()),5)
            self.assertFalse(diff.crop((96,0,128,96)).getbbox())
        self.assertTrue(r["generative"])

    def test_guided_escapes(self):
        base,paths=self.guided()
        Image.new("L",base.size,255).save(paths[2])
        with self.assertRaises(ValueError):
            combine(*paths,"facial-detail")

    def test_guided_drift(self):
        base,paths=self.guided()
        Image.new("RGB",base.size,"white").save(paths[1])
        with self.assertRaises(ValueError):
            combine(*paths,"facial-detail")

    def test_guided_locked_other_operations(self):
        base,paths=self.guided()
        with self.assertRaises(ValueError):
            combine(*paths,"repair")

    def test_ssim_and_grid(self):
        self.assertEqual(ssim(self.im,self.im),1)
        self.assertLess(ssim(self.im,Image.new("RGB",self.im.size,"white")),.8)
        self.assertEqual(grid_evidence(Image.new("L",(80,90),50)),0)

    def test_plan(self):
        self.assertEqual(recommend((960,1280))["size"],[1920,2560])
        self.assertEqual(recommend((2400,3200),cm=25.4,ppi=300)["action"],"native")
        self.assertEqual(recommend((100,100),8192)["action"],"unsupported")

    def test_veto(self):
        self.run_cli("candidate","--plus-region","0","0","1","1")
        self.assertIsNone(shortlist(self.src,[self.root/"candidate.png"],["candidate.png"])["suggested"])

    def test_diagnosis(self):
        self.pipe("/diagnostico",self.src,self.root/"d")
        self.assertEqual([p.name for p in (self.root/"d").iterdir()],["diagnostico.json"])

    def test_pipeline(self):
        out=self.root/"m"
        r=json.loads(self.pipe("/maximo",self.src,out,"--faces",1,"--face",0,0,1,1))
        self.assertTrue(2<=len(r["candidates"])<=3)
        self.assertTrue(all(x["priority"]=="people" for x in r["candidates"]))
        log=json.loads(self.pipe("debug",out/"B-base.report.json"))
        self.assertEqual(log["workflow"],"avancada")
        self.pipe("comparar",self.src,self.root/"c","--images",out/"B-base.png")
        self.assertTrue((self.root/"c"/"painel.png").exists())

    def test_workflows(self):
        for cmd in ("auto","fiel","natural","avancado","hibrido","reconstruir","noturna","retrato","grupo"):
            r=json.loads(self.pipe(cmd,self.src,self.root/cmd,"--faces",1,"--face",0,0,1,1))
            self.assertTrue(r["candidates"])
            if cmd in ("hibrido","reconstruir"):
                self.assertTrue(r["bases"])
        self.pipe("grupo",self.src,self.root/"incomplete",fail=True)
        self.assertEqual(len(set(COMMANDS)),15)
        self.assertIn("contraluz",COMMANDS)

    def test_derivative(self):
        self.pipe("ampliar",self.src,self.root/"a","--edge",256)
        with Image.open(self.root/"a"/"derivada.png") as f:
            self.assertEqual(f.size,(256,192))
