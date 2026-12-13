from suporte import Case, Image, ImageChops
from protecao import strict_composite
from hibrida import combine


class Protecao(Case):
    def test_locked(self):
        out,r=self.run_cli("f0","--protect-region","0","0",".5","1","--faces","1")
        self.assertTrue(r["protected_export_verified"])
        self.assertFalse(ImageChops.difference(self.im,out).crop((0,0,64,96)).getbbox())
        self.assertTrue(ImageChops.difference(self.im,out).getbbox())

    def test_wrong_count(self):
        self.run_cli("f","--faces","2","--protect-region","0","0",".5","1",fail=True)

    def test_duplicate(self):
        self.run_cli("f","--faces","2",*(["--detail-region","0","0","1","1"]*2),fail=True)

    def test_f1_f2(self):
        a,_=self.run_cli("a","--tone-only-region","0","0","1","1")
        b,_=self.run_cli("b","--detail-region","0","0","1","1")
        delta=ImageChops.difference(a,b)
        self.assertIsNotNone(delta.getbbox())
        self.assertLessEqual(max(h for l,h in delta.getextrema()),12)

    def test_f3_requires_reconstruction(self):
        self.run_cli("f","--reconstruct-region","0","0",".5","1",fail=True)

    def test_resize(self):
        self.run_cli("f","--protect-region","0","0",".5","1","--upscale","200",fail=True)

    def test_mask(self):
        m=Image.new("L",self.im.size,0)
        m.paste(255,(0,0,60,60))
        out=strict_composite(self.im,Image.new("RGB",m.size,"white"),m,[(0,0,30,60)])
        self.assertEqual(ImageChops.difference(self.im,out).getbbox(),(30,0,60,60))

    def test_hybrid(self):
        base,_=self.run_cli("base","--workflow","hibrida","--protect-region","0","0",".25","1")
        mask=Image.new("L",base.size)
        mask.paste(255,(0,0,80,54))
        mask.save(self.root/"m.png")
        dest=self.root/"edited.png"
        a=(self.root/"base.png",self.src,self.root/"m.png",dest)
        with self.assertRaises(ValueError):
            combine(*a,"reconstruct")
        report=combine(*a,"repair")
        self.assertTrue(report["locked_and_exterior_verified"])
        with Image.open(dest) as result:
            self.assertEqual(ImageChops.difference(base,result).getbbox(),(32,0,80,54))
        self.im.save(a[0])
        with self.assertRaises(ValueError):
            combine(*a[:3],self.root/"second.png","repair")

    def test_color(self):
        self.im.convert("L").save(self.src)
        base,_=self.run_cli("base","--workflow","hibrida")
        self.im.save(self.root/"color.png")
        Image.new("L",base.size,255).save(self.root/"mask.png")
        dest=self.root/"sim.png"
        combine(self.root/"base.png",self.root/"color.png",self.root/"mask.png",dest,"colorize")
        with Image.open(dest) as out:
            self.assertEqual(out.mode,"RGB")
            self.assertLessEqual(ImageChops.difference(out.convert("L"),base).getextrema()[1],2)

    def test_reconstruct(self):
        base,_=self.run_cli("base","--workflow","reconstrutiva","--faces","1","--reconstruct-region","0","0",".5","1")
        m=Image.new("L",base.size)
        m.paste(255,(0,0,32,32))
        m.save(self.root/"mask.png")
        r=combine(self.root/"base.png",self.src,self.root/"mask.png",self.root/"recon.png","reconstruct")
        self.assertTrue(r["generative"])
