"""Plan stages separately. Local-only and explicit manual requests take precedence."""
def execution(args,custom):
    local=bool(args.shadow_region or args.highlight_region)
    manual=args.manual or (local and not args.adaptive)
    reason=("explicit_manual" if args.manual else "local_only" if manual else
            "adaptive_with_controls" if custom else "adaptive_default")
    request=args.detail or ("off" if manual else "auto")
    return manual,request,reason


def texture_plan(entry,mode,boost):
    p=entry["source"]
    strength={"conservador":.54,"equilibrado":.84,"intenso":1.1}[mode]*boost
    noise=p["flat_residual"]
    size=min(entry["box"][2]-entry["box"][0],entry["box"][3]-entry["box"][1])
    reliable=min(1,size/80)*min(1,p["contrast"]/24)*min(1,p["sobel"]/4)
    gain=strength*reliable/(1+.19*max(0,noise-1))
    if entry["kind"]=="background":
        gain*=.38
    if entry["kind"] in ("fabric","hair"):
        gain*=1.08
    if size<16 or p["contrast"]<5:
        gain=0
    return dict(gain=round(min(gain,1.4),4),cap=max(4,min(20,round(6+11*gain))),
                noise=noise,reason="native_evidence" if gain else "low_signal")
