def audit(args,manual,reason,detail,regional,grid,blocked,clarity,roll):
    return dict(curve="off" if manual else "adaptive",reason=reason,
                noise=("manual" if args.denoise else "adaptive" if detail.get("denoise_enabled") else "off"),
                edges=("manual" if args.sharpen else "adaptive" if detail.get("profile")!="off"
                       and detail.get("automatic_edges",True) else "off"),
                profile=detail["profile"],profile_reason=detail.get("reason",
                    "explicit or local" if detail["profile"]=="off" else "profile selected"),
                grid_evidence=grid,deblock=blocked,clarity=clarity,highlight_rolloff=roll,
                regional_filters=regional,face_detection=False,
                review="Inspect every region; no identity assertion")
