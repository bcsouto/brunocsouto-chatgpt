"""Coyote Photos 0.8.1. Plan, run and review native candidates from one source."""
from pathlib import Path
import sys,json,argparse,subprocess
from ampliacao_inteligente import recommend
from selecao_candidatos import shortlist

COMMANDS=("auto","maximo","fiel","natural","avancado","hibrido","reconstruir",
          "contraluz","noturna","retrato","grupo","ampliar","comparar","diagnostico","debug")
S=Path(__file__).resolve().parent


def invoke(script,*args):
    r=subprocess.run([sys.executable,str(S/script),*map(str,args)],capture_output=True)
    if r.returncode:
        raise ValueError((r.stderr.decode("utf8","replace").strip().splitlines() or ["Processor failed"])[-1])
    return r.stdout.decode("utf8","replace")


def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("command",type=lambda a:a.lstrip("/"),choices=COMMANDS)
    p.add_argument("source",type=Path)
    p.add_argument("folder",type=Path,nargs="?")
    p.add_argument("--images",type=Path,nargs="+")
    p.add_argument("--faces",type=int)
    p.add_argument("--mode",choices=("conservador","equilibrado","intenso"),default="equilibrado")
    p.add_argument("--edge",type=int)
    p.add_argument("--cm",type=float)
    p.add_argument("--ppi",type=int,default=300)
    p.add_argument("--resample",choices=("adaptive","lanczos"),default="adaptive")
    p.add_argument("--face-ai-authorized",action="store_true")
    p.add_argument("--face",nargs=4,type=float,action="append",default=[])
    tags=("protect","tone-only","detail","plus","guided","reconstruct","subject","fabric","hair","background")
    for tag in tags:
        p.add_argument("--"+tag+"-region",nargs=4,type=float,action="append",default=[])
    a=p.parse_args()
    cmd=a.command
    if cmd=="debug":
        if not a.source.name.endswith(".report.json"):
            p.error("Use an existing .report.json")
        r=json.loads(a.source.read_text(encoding="utf8"))
        if not (str(r.get("processor","")).startswith("coyote-photos") or "mask_sha256" in r):
            p.error("Coyote report required")
        print(json.dumps({k:r.get(k) for k in ("processor","version","workflow","method","audit",
              "controls","backlight","detail","quality","regional","size_pixels","generative","visual_review")},indent=2))
        return
    if not a.folder:
        p.error("Provide a new output folder")
    if cmd=="comparar":
        if not a.images:
            p.error("Use --images to add at least one candidate")
        invoke("comparacao.py",a.folder,a.source,*a.images)
        return
    if a.images or (cmd!="ampliar" and (a.edge is not None or a.cm is not None)):
        p.error("Images or enlargement target outside requested operation")
    if cmd=="ampliar" and (a.face or a.faces or any(getattr(a,t.replace("-","_")+"_region") for t in tags)):
        p.error("Enlarge an approved base separately, without marked regions")
    if cmd in ("grupo","retrato") and not a.faces:
        p.error("Count and mark faces first")
    if a.face_ai_authorized and cmd!="hibrido":
        p.error("Use hibrido with explicit guided rectangles")
    if cmd=="contraluz":
        if a.faces is None or not (a.face or a.tone_only_region or a.subject_region):
            p.error("Count faces and mark an F1 face or subject")
        if a.detail_region or a.plus_region or a.guided_region or a.reconstruct_region or a.fabric_region:
            p.error("Use F0, F1 and subject only for backlight")
    default_tag={"contraluz":"tone-only","fiel":"protect","natural":"tone-only"}.get(cmd,"plus")
    rects=[]
    for t in tags:
        for box in getattr(a,t.replace("-","_")+"_region")+(a.face if default_tag==t else []):
            rects+=["--"+t+"-region",*map(str,box)]
    if cmd=="contraluz":
        rects.append("--backlight")
    if a.faces is not None:
        rects+=["--faces",str(a.faces)]
    if a.face_ai_authorized:
        rects+=["--face-ai-authorized"]
    flow={"fiel":"documental","natural":"natural","hibrido":"hibrida","reconstruir":"reconstrutiva"}.get(cmd,"avancada")
    a.folder.mkdir(exist_ok=False)
    script="correcao_convencional.py"
    diag=a.folder/"diagnostico.json"
    invoke(script,a.source,diag,"--diagnose-only","--workflow",flow,*rects)
    result=json.loads(diag.read_text(encoding="utf8"))
    if cmd=="diagnostico":
        print(diag)
        return
    plan=recommend(result["size"],a.edge,a.cm,a.ppi)
    if cmd=="ampliar":
        if plan["action"]=="review_before_enlarging":
            print(invoke(script,a.source,a.folder/"derivada.png","--manual","--upscale",plan["edge"],"--resample",a.resample))
        else:
            print(json.dumps(plan))
        return
    paths=[]
    failures=[]
    summary={}
    def run(name,workflow,mode,extra):
        out=a.folder/(name+".png")
        try:
            invoke(script,a.source,out,"--workflow",workflow,"--mode",mode,*rects,*extra)
        except ValueError as exc:
            failures.append(dict(candidate=name,error=str(exc)))
            if "clipping exceeds" not in str(exc):
                raise
            return False
        paths.append(out)
        return True
    multi=cmd in ("maximo","hibrido")
    if multi and not a.guided_region:
        run("A-natural","natural","conservador" if a.mode=="conservador" else "equilibrado",[])
    extra=["--detail","night"] if cmd=="noturna" else []
    ok=run("B-base" if multi else "base",flow,a.mode,extra)
    if paths:
        summary=shortlist(a.source,paths)
    retry=not ok or not summary.get("suggested") or any(
         x["weak"] or x["risk"] for x in summary.get("candidates",[])[-1:])
    if cmd!="contraluz" and retry and flow in ("avancada","hibrida") and len(paths)<(2 if cmd=="hibrido" else 3):
        risky=not ok or any(x["risk"] for x in summary.get("candidates",[])[-1:])
        adjust=["--regional-strength",".62","--clarity",".34","--adaptive"] if risky else [
                  "--regional-strength","1.18","--clarity",".72","--adaptive"]
        if a.mode=="conservador":
            adjust=["--regional-strength",".75","--clarity",".30","--adaptive"]
        run("revisao",flow,"conservador" if risky else a.mode,extra+adjust)
        if paths:
            summary=shortlist(a.source,paths)
    summary.update(command=cmd,failures=failures,enlargement_advice=plan,
                   next_stage=("external_editor_if_authorized" if cmd in ("hibrido","reconstruir") else "visual_review"),
                   bases=[f.name for f in paths if json.loads(f.with_suffix(".report.json").read_text(encoding="utf8"))["stage"]=="conventional_base"])
    with (a.folder/"selecao.json").open("x",encoding="utf8") as f:
        json.dump(summary,f,ensure_ascii=False,indent=2)
    if not paths:
        raise ValueError("No valid native candidate")
    print(json.dumps(summary,ensure_ascii=False))


if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError) as e:
        sys.exit(str(e))
