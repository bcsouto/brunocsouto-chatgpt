"""Indicadores 1.0.0. Sem rede, sem escrita na origem. Python >=3.10."""
import argparse, csv, datetime as dt, hashlib, html, json, re, runpy
from pathlib import Path

# O evento de cada linha responde a uma pergunta, sem pontuação composta.
RULES = {
    "sistema": ("Sistemas avaliados", "avaliado pendente"),
    "fornecedor": ("Fornecedores avaliados", "avaliado pendente"),
    "controle": ("Controles com eficácia comprovada", "eficaz ineficaz sem_teste"),
    "risco": ("Riscos acima da tolerância", "acima dentro"),
    "pendencia": ("Pendências vencidas entre as abertas com prazo", "aberta encerrada"),
    "evidencia": ("Alegações com suporte integral entre verificadas", "sustentada parcialmente_sustentada contradita nao_verificada"),
    "reavaliacao": ("Reavaliações concluídas entre as exigíveis", "concluida pendente"),
    "dispositivo": ("Dispositivos analisados", "analisado pendente"),
    "requisito": ("Requisitos aplicáveis", "aplicavel inaplicavel"),
    "remissao": ("Remissões verificadas", "verificada pendente"),
    "anexo": ("Anexos pendentes de conferência", "pendente conferido"),
    "obrigacao": ("Obrigações abertas a vencer na janela", "aberta encerrada"),
    "comprovacao": ("Requisitos aplicáveis sem evidência de cumprimento", "sem_evidencia com_evidencia"),
    "evento": ("Alterações regulatórias confirmadas", "alterado novo retificado retirado mantido triagem"),
}
DATES = {"pendencia","obrigacao"}
EXTRA = "objeto responsavel controle prazo evidencia relacao jurisdicao autoridade instrumento dispositivo versao nota".split()
FIELDS = ["id","tipo","estado","fonte"] + EXTRA
HEAD = ["Corte","Indicador","Eventos","Base","Taxa","Indeterminados","Excluídos","Δ eventos","Δ pp","Tipo"]
DETAIL = ["Corte"] + FIELDS + ["Classe","Dias até prazo","Janela"]
def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def unique(pairs):
    check(len(dict(pairs)) == len(pairs), "Chave JSON repetida")
    return dict(pairs)

def label(x):
    return isinstance(x,str) and bool(x.strip()) and len(x)<=8000 and not re.search(r"[\x00-\x1f]",x)

def date(x):
    day=dt.date.fromisoformat(x)
    check(day.isoformat()==x,"Use AAAA-MM-DD")
    return day

def classify(r,cut,days):
    kind,s=r["tipo"],r["estado"]
    options=RULES[kind][1].split()
    check(s in options+["incerto"], "Estado inválido para "+kind)
    diff=(date(r["prazo"])-cut).days if r.get("prazo") else None
    if s in ("incerto","nao_verificada","triagem"):
        return "indeterminado",diff
    if kind in DATES:
        if s=="encerrada":
            return "excluído",diff
        if diff is None:
            return "indeterminado",diff
        hit=diff<0 if kind=="pendencia" else 0<=diff<=days
    elif kind=="evento":
        hit=s!="mantido"
    else:
        hit=s==options[0]
    return ("evento" if hit else "demais"),diff

def snapshot(d):
    check(type(d) is dict,"Esperado um objeto JSON")
    if d.get("versao")=="2.0.0":
        bridge=runpy.run_path(str(Path(__file__).with_name("bridge.py")))
        conflicts=bridge["verify"](d)
        return dict(versao="1.0.0",caso=d["caso"],escopo=d["universo"],corte=d["data_referencia"],
                    limites=d["limites"]+["Intercâmbio de evidências. Revisar conflitos: "+str(len(conflicts))],
                    completo=False, registros=[dict(id=x["id"],tipo="evidencia",estado=x["suporte"],
                    fonte="Item "+x["id"],evidencia=", ".join(x["evidencias"]),objeto=x["texto"]) for x in d["itens"]])
    check(d.get("versao")=="1.0.0","Versão analítica inválida")
    check(set(d)==set("versao caso escopo corte limites completo registros".split()),"Campos de rodada inválidos")
    check(len(" | ".join(d["limites"]))<=30000,"Resuma os limites")
    return d

def analyze(inputs,days=30):
    check(type(days)==int and 0<=days<=3660 and inputs,"Janela ou série inválida")
    docs=sorted(map(snapshot,inputs),key=lambda d:d["corte"])
    rows,metrics,history,events=[],[],[],[]
    prev={}
    for doc in docs:
        cut=date(doc["corte"])
        stamp=cut.isoformat()
        check(type(doc["completo"]) is bool and type(doc["registros"]) is list,"Cobertura ou lista inválida")
        check(isinstance(doc["limites"],list) and all(map(label,doc["limites"])),"Limites inválidos")
        check(doc["completo"] or doc["limites"],"Declare lacunas da rodada")
        for k in ("caso","escopo"):
            check(label(doc[k]) and doc[k]==docs[0][k],"Séries incompatíveis")
        check(not history or history[-1][0]<stamp,"Corte repetido")
        history.append([stamp,doc["caso"],doc["escopo"],"completa" if doc["completo"] else "parcial",
                        " | ".join(doc["limites"]),days,len(doc["registros"])])
        seen=set()
        groups={}
        for r in doc["registros"]:
            check(set(r)<=set(FIELDS) and all(label(r[k]) for k in FIELDS[:4]),"Campos obrigatórios ou desconhecidos")
            check(all(label(v) or v=="" for v in r.values()),"Texto inválido")
            t=r["tipo"]
            if (t=="controle" and r["estado"] in ("eficaz","ineficaz")) or (t=="risco" and r["estado"] in ("acima","dentro")):
                check(label(r.get("evidencia")),"Referencie o teste ou use incerto")
            if t=="risco" and r["estado"]!="incerto":
                check(label(r.get("nota")),"Documente a escala e a tolerância")
            if t=="evidencia" and r["estado"] not in ("incerto","nao_verificada"):
                check(label(r.get("evidencia")),"Indique evidências de suporte")
            key=(t,r["id"].strip().casefold())
            check(t in RULES and key not in seen,"Tipo inválido ou ID duplicado")
            seen.add(key)
            if t=="evento":
                check(all(label(r.get(k)) for k in ("jurisdicao","autoridade","instrumento","dispositivo","versao")),"Evento incompleto")
                eventkey=tuple(r[k].strip().casefold() for k in ("jurisdicao","autoridade","instrumento","dispositivo","versao","estado"))
                check(eventkey not in seen,"Evento duplicado")
                seen.add(eventkey)
                events.append([stamp]+[r[k] for k in ("jurisdicao","autoridade","instrumento","dispositivo","versao","estado","id","fonte")])
            cls,diff=classify(r,cut,days)
            groups.setdefault(t,[]).append(cls)
            window="" if diff is None or t not in DATES or r["estado"]!="aberta" else ("vencido" if diff<0 else "na janela" if diff<=days else "futuro")
            rows.append([stamp]+[r.get(k,"") for k in FIELDS]+[cls,diff,window])
        current={}
        for t,g in sorted(groups.items()):
            num=g.count("evento")
            den=num+g.count("demais")
            rate=num/den if den else None
            known=doc["completo"] and not g.count("indeterminado") and den>0
            old=prev.get(t) if known else None
            metrics.append([stamp,RULES[t][0],num,den,rate,g.count("indeterminado"),g.count("excluído"),
                            num-old[0] if old else None,round((rate-old[1])*100,6) if old and old[2]==den else None,t])
            if known:
                current[t]=(num,rate,den)
        prev=current
    return {"Indicadores":[HEAD]+metrics,"Registros":[DETAIL]+rows,
            "Rodadas":[["Corte","Caso","Escopo","Cobertura","Limites","Janela em dias","Registros"]]+history,
            "Radar":[["Corte","Jurisdição","Autoridade","Instrumento","Dispositivo","Versão","Evento","ID","Fonte"]]+events}

def audit(data):
    import pandas as pd
    df=pd.DataFrame(data["Registros"][1:],columns=DETAIL)
    counts=df.groupby(["Corte","tipo","Classe"]).size().to_dict()
    for r in data["Indicadores"][1:]:
        n,b,u,e=[counts.get((r[0],r[-1],k),0) for k in ("evento","demais","indeterminado","excluído")]
        check(r[2:7]==[n,n+b,n/(n+b) if n+b else None,u,e],"Divergência na reconciliação")
    check(len(df)==sum(r[3]+r[5]+r[6] for r in data["Indicadores"][1:]),"Total divergente")

def safe(v):
    return "'"+v if isinstance(v,str) and v.lstrip().startswith(("=","+","-","@")) else v

def panel(data,path):
    esc=lambda x: html.escape(str(x),quote=True)
    out=['''<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Indicadores por rodada</title>
<style>body{font:16px system-ui;margin:4%;color:#103452}section{overflow:auto}table{border-collapse:collapse;width:100%}
th,td{text-align:left;padding:10px;border-bottom:1px solid #ccdce5}th{background:#143450;color:white}
meter{accent-color:#008577}select{padding:8px}summary{cursor:pointer;margin:18px 0}h2{color:#066c69}</style>
<h1>Indicadores por rodada</h1><p>Taxas sobre a base classificada. Indeterminados aparecem à parte. ND indica dado indisponível. A variação usa a rodada anterior comparável. O filtro seleciona o corte exibido, sem recalcular a série.</p>
<label>Corte <select id="period"><option value="">Todos</option>''']
    out.extend("<option>"+r[0]+"</option>" for r in data["Rodadas"][1:])
    out.append("</select></label>")
    for name in ("Rodadas","Indicadores","Radar","Registros"):
        header,*rows=data[name]
        if not rows:
            continue
        out.append("<section><h2>"+name+"</h2><table><thead><tr>"+"".join("<th>"+esc(x)+"</th>" for x in header)+"</tr></thead><tbody>")
        for r in rows:
            out.append('<tr data-cut="'+r[0]+'">')
            for j,x in enumerate(r):
                value="ND" if x is None else esc(x)
                if j==4 and name=="Indicadores" and x is not None:
                    value=f'<meter value="{x}" max="1"></meter> {x:.1%}'.replace(f" {x:.1%}",f" {x:.1%}".replace(".",","))
                out.append("<td>"+value+"</td>")
            out.append("</tr>")
        out.append("</tbody></table></section>")
    out.append("""<script>document.querySelector('select').onchange=function(){for(const r of document.querySelectorAll('[data-cut]'))r.hidden=!!this.value&&r.dataset.cut!==this.value}</script></html>""")
    path.write_text("".join(out),encoding="utf8")



def workbook(data,path):
    import xlsxwriter, openpyxl
    tabs=dict(data)
    for name,kinds in {"Inventário":["sistema","reavaliacao"],"Fornecedores":["fornecedor"],
            "Matriz de riscos":["risco","controle"],"Requisitos":["requisito","comprovacao","obrigacao"],
            "Relações":["remissao"],"Pendências":["pendencia","anexo"],"Cobertura":["dispositivo","evidencia"]}.items():
        tabs[name]=[DETAIL]+[r for r in data["Registros"][1:] if r[2] in kinds]
    tabs["Fontes"]=[["Corte","ID","Tipo","Fonte","Evidência"]]+[[r[0],r[1],r[2],r[4],r[DETAIL.index("evidencia")]] for r in data["Registros"][1:]]
    with xlsxwriter.Workbook(str(path),{"strings_to_formulas":False,"strings_to_urls":False}) as wb:
        head=wb.add_format({"bg_color":"#153554","font_color":"white","bold":True,"valign":"vcenter"})
        rate=wb.add_format({"num_format":"0.0%"})
        warn=wb.add_format({"bg_color":"#FFEDBF","font_color":"#843300"})
        for name,table in tabs.items():
            sh=wb.add_worksheet(name)
            sh.freeze_panes(1,1)
            sh.hide_gridlines(2)
            sh.set_row(0,28)
            check(len(table)<=1048576,"Divida a planilha")
            for j,h in enumerate(table[0]):
                sh.set_column(j,j,min(60,max(15,len(h)+4,max(len(str(r[j])) for r in table[:101])+2)))
            sh.write_row(0,0,table[0],head)
            if len(table)>1:
                sh.autofilter(0,0,len(table)-1,len(table[0])-1)
            for i,r in enumerate(table[1:],1):
                for j,v in enumerate(r):
                    if name=="Indicadores" and j==4:
                        sh.write_formula(i,j,f'=IF(D{i+1}=0,"ND",C{i+1}/D{i+1})',rate,v if v is not None else "ND")
                    else:
                        check(sh.write(i,j,v)==0,"Valor fora do limite XLSX")
            if name=="Indicadores" and len(table)>1:
                sh.conditional_format(1,5,len(table)-1,5,{"type":"cell","criteria":">","value":0,"format":warn})
                sh.conditional_format(1,4,len(table)-1,4,{"type":"data_bar","min_type":"num","min_value":0,"max_type":"num","max_value":1,"bar_color":"#38AC9E"})
                chart=wb.add_chart({"type":"bar"})
                end=len(table)-1
                start=max(1,end-11)
                sh.set_column(10,10,55)
                sh.write(0,10,"Corte e indicador",head)
                for i,r in enumerate(table[1:],1):
                    sh.write_string(i,10,r[0]+" · "+r[1])
                chart.add_series({"categories":[name,start,10,end,10],"values":[name,start,4,end,4],"fill":{"color":"#16867C"}})
                chart.set_title({"name":"Taxas observadas · até 12 linhas finais (consulte ND)"})
                chart.set_x_axis({"num_format":"0%","min":0,"max":1})
                chart.set_legend({"none":True})
                chart.set_size({"width":860,"height":400})
                sh.insert_chart("M2",chart)
    for cached in (True,False):
        book=openpyxl.load_workbook(path,data_only=cached,read_only=True)
        try:
            check(book.sheetnames==list(tabs),"Abas divergentes")
            for name,table in tabs.items():
                sheet=book[name]
                check(sheet.max_row==len(table),"Contagem divergente")
                for i,line in enumerate(sheet.iter_rows()):
                    for j,v in enumerate(table[i]):
                        cell=line[j]
                        if name=="Indicadores" and i and j==4:
                            if not cached:
                                check(cell.value==f'=IF(D{i+1}=0,"ND",C{i+1}/D{i+1})',"Fórmula inválida")
                            else:
                                check(cell.value=="ND" if v is None else abs(cell.value-v)<1e-10,"Taxa divergente")
                        else:
                            check(cell.data_type!="f" and cell.value==(None if v=="" else v),"Texto ou valor divergente")
        finally:
            book.close()

def build(paths,out,days=30,xlsx=False,extra=False):
    for path in [*paths,out]:
        for part in (path,*path.parents):
            check(not part.is_symlink() and not getattr(part,"is_junction",lambda:False)(),"Link não permitido")
    check(all(p.is_file() and p.stat().st_size<=10*1024*1024 for p in paths),"Arquivo inválido ou acima de 10 MiB")
    raw=[p.read_bytes() for p in paths]
    docs=[json.loads(b.decode("utf-8-sig"),object_pairs_hook=unique) for b in raw]
    data=analyze(docs,days)
    hashes={d.get("corte",d.get("data_referencia")):hashlib.sha256(b).hexdigest() for d,b in zip(docs,raw)}
    data["Rodadas"][0].append("SHA-256 da entrada")
    for r in data["Rodadas"][1:]:
        r.append(hashes[r[0]])
    if extra:
        audit(data)
    out.mkdir(exist_ok=False)
    if xlsx:
        workbook(data,out/"painel.xlsx")
    panel(data,out/"painel.html")
    for name,table in data.items():
        with (out/(name+".csv")).open("w",encoding="utf-8-sig",newline="") as f:
            csv.writer(f,delimiter=";").writerows([safe(x) for x in row] for row in table)
    (out/"resultado.json").write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf8")
    return data

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("arquivos",nargs="+",type=Path)
    p.add_argument("--saida",type=Path,required=True)
    p.add_argument("--dias",type=int,default=30)
    p.add_argument("--xlsx",action="store_true")
    p.add_argument("--reconciliar",action="store_true")
    a=p.parse_args()
    try:
        result=build(a.arquivos,a.saida,a.dias,a.xlsx,a.reconciliar)
        print("Rodadas:",len(result["Rodadas"])-1,"Indicadores:",len(result["Indicadores"])-1)
    except (OSError,TypeError,ValueError,KeyError,ImportError,AttributeError) as err:
        raise SystemExit("Falha. Descarte saídas incompletas. Confira entradas, pasta nova e dependências. "+type(err).__name__)

