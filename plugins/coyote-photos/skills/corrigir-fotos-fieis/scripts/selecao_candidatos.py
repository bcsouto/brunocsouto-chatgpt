from arquivos import regular, open_image, report, MIB
"""Shortlist by regional evidence. The person inspecting the files can veto any candidate."""
from PIL import Image,ImageOps
from metricas import measure
from avaliacao_regional import evaluate
from validacao import channel_clip
from pathlib import Path
import json,hashlib


RISK={"hair_lift","local_clipping","check_structure","check_color","possible_halo","texture_loss","noise_increase"}
WEAK={"weak_lift","weak_detail","unchanged_target"}


def regional_score(r):
    a,b=r["source"],r["output"]
    score=0.
    if "shadow" in r["targets"]:
        score+=min(.7,(abs(112-a["mean"])-abs(112-b["mean"]))/24)
    if "highlight" in r["targets"]:
        score+=min(.35,(a["highlights"]-b["highlights"])*4)
    if "edge" in r["targets"]:
        score+=max(-.6,min(.5,(b["sobel"]/max(.1,a["sobel"])-1)*2))
    if "noise" in r["targets"]:
        score+=max(-.6,min(.45,(a["flat_residual"]-b["flat_residual"])*.2))
    score-=len(RISK.intersection(r["flags"]))*1.5
    score-=max(0,.955-r["ssim"])*5
    return score


def rank(rows):
    people=[e for e in rows if e["kind"] in ("F1","F2","F2+","F2G","F3","subject")]
    other=[e for e in rows if e["kind"] not in ("F0","frame") and e not in people]
    frame=[e for e in rows if e["kind"]=="frame"]
    primary=people or other or frame
    mean=lambda items:sum(regional_score(r) for r in items)/max(1,len(items))
    flags=[f for e in primary for f in e["flags"]]
    score=.85*mean(primary)+.10*mean(other)+.05*mean(frame)
    if people:
        score-=.3*max(0,-min(regional_score(e) for e in people))
    risks={f for row in rows for f in row["flags"] if f in RISK}
    return dict(index=round(score,5),risk=sorted(risks),
                weak=sorted(set(flags)&WEAK),priority="people" if people else "scene",
                unchanged_priority=all(e["mean_absolute_difference"]==0 for e in primary))


def shortlist(original,paths,veto=()):
    # Read only the corresponding fresh reports in the local run directory.
    regular(original, 50*MIB)
    src_hash=hashlib.sha256(original.read_bytes()).hexdigest()
    with open_image(original, maximum=50*MIB) as raw:
        src=ImageOps.exif_transpose(raw)
        if src.mode in ("RGBA","LA"):
            src=src.convert("RGB" if src.mode=="RGBA" else "L")
    overview=src.copy()
    overview.thumbnail((768,768))
    m=measure(overview)
    targets=[tag for tag,condition in (("shadow",m["mean"]<106),("edge",m["sobel"]>1),
             ("noise",m["flat_residual"]>2),("highlight",m["highlights"]>.05)) if condition]
    data=[]
    locked=None
    for f in paths:
        regular(f, 160*MIB)
        rec=report(f.with_suffix(".report.json"))
        if src_hash!=rec["source_sha256"] or hashlib.sha256(f.read_bytes()).hexdigest()!=rec["output_sha256"]:
            raise ValueError("Wrong source or stale candidate")
        with open_image(f, png_only=True) as im:
            if im.size!=src.size or im.mode!=src.mode:
                raise ValueError("Use native size and same color mode")
            groups=[(e["kind"],e["box"]) for e in rec["regional"]]
            if locked is not None and groups!=locked:
                raise ValueError("Compare identical region sets only")
            locked=groups
            entries=[]
            from diagnostico_regional import diagnose_regions
            for kind,box in groups:
                entries+=diagnose_regions(src,{kind:[box]})
            rows=evaluate(src,im,entries)
            small=im.copy()
            small.thumbnail((768,768))
            frame=evaluate(overview,small,[dict(kind="frame",index=1,box=(0,0,*small.size),source=m,targets=targets)])
            result=rank(rows+frame)
            if any(v-u>.02 for p,q in zip(channel_clip(src),channel_clip(im)) for u,v in zip(p,q)):
                result["risk"].append("global_clipping")
            result.update(candidate=f.name,veto=f.name in veto)
            data.append(result)
    eligible=[r for r in data if not r["veto"] and not r["risk"] and not r["unchanged_priority"]]
    best=max(eligible,key=lambda v:v["index"],default=None)
    if best and (best["unchanged_priority"] or best["index"]<=0):
        best=None
    return {"candidates":data,"suggested":best["candidate"] if best else None,
            "review_required":True,"meaning":"Heuristic shortlist, not identity or visual approval"}


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("original",type=Path)
    p.add_argument("images",nargs="+",type=Path)
    p.add_argument("--veto",action="append",default=[])
    args=p.parse_args()
    print(json.dumps(shortlist(args.original,args.images,args.veto),indent=2))
