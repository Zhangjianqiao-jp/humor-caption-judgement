"""Generate synchronized JSON/CSV/Markdown/BibTeX from curated research records."""
import csv
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
base=json.loads((ROOT/"web/literature.json").read_text(encoding="utf-8"))
supp=json.loads((ROOT/"research/supplements.json").read_text(encoding="utf-8"))
records={p["id"]:p for p in base["papers"]}
for paper in supp["papers"]:records[paper["id"]]=paper
for key,update in supp["updates"].items():records[key].update(update)
base["papers"]=sorted(records.values(),key=lambda p:(-p["year"],p["id"]))
(ROOT/"web/literature.json").write_text(json.dumps(base,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
fields=list(base["papers"][0])
with (ROOT/"research/evaluation_matrix.csv").open("w",encoding="utf-8-sig",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=fields,lineterminator="\n");writer.writeheader();writer.writerows(base["papers"])
md=["# 图像幽默 Caption 文献评估对比", "", "检索截至："+base["as_of"], "", base["scope"], "",
    "此表记录协议，不转录不具可比性的历史分数。extracted只表示已找到评估证据，不表示每个实现细节均已复现。", ""]
bib=[]
for p in base["papers"]:
    md.extend(["## "+p["title"],"",f"{p['year']} · {p['venue']} · {p['status']}","",f"[原始来源]({p['url']}) · 定位：{p['locator']}","",
               "| 项目 | 记录 |","|---|---|"])
    for key,label in [("dataset","数据"),("metrics","评估"),("judge","评审者"),("statistics","统计"),("limitations","可比性限制")]:
        md.append("| "+label+" | "+p[key].replace("|"," / ")+" |")
    md.append("")
    title=p["title"].replace("{","").replace("}","")
    bib.append("@misc{hcj_"+p["id"]+",\n  title = {{"+title+"}},\n  year = {"+str(p["year"])+"},\n  howpublished = {"+p["venue"]+"},\n  url = {"+p["url"]+"},\n  note = {Evaluation extraction status: "+p["status"]+"}\n}")
(ROOT/"research/EVALUATION_MATRIX_ZH.md").write_text("\n".join(md),encoding="utf-8")
(ROOT/"research/references.bib").write_text("\n\n".join(bib)+"\n",encoding="utf-8")
print("Exported",len(records),"records;",sum(p["status"]=="partial" for p in records.values()),"require further extraction.")
