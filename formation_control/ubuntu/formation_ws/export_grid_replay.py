"""Export actual Gazebo logs and initial/final scan maps into an offline replay."""
import csv,json
from pathlib import Path
root=Path(__file__).resolve().parent
def load(pointer,title):
    run=Path((root/pointer).read_text().strip())
    def read(n):
        with (run/n).open() as f:return list(csv.DictReader(f))
    o=read("formation.csv");g=read("truth.csv")
    if not o or not g:raise ValueError("Empty run "+pointer)
    t0=float(o[0]["stamp"])-float(o[0]["t"]);end=float(o[-1]["stamp"])
    rows=[]
    for r in g:
        stamp=float(r["stamp"])
        if t0<=stamp<=end:
            rows.append([round(stamp-t0,3),round(float(r["min_separation"]),4)]+[round(float(r[f"car{i}_{v}"]),4) for i in (1,2,3) for v in ("x","y","yaw")])
    phases=[]
    for r in o:
        if not phases or phases[-1][1]!=r["phase"]:phases.append([float(r["t"]),r["phase"]])
    def js(n):return json.loads((run/n).read_text())
    return dict(title=title,rows=rows,phases=phases,map=js("shared_map.json"),route=js("route.json"),finalMap=js("shared_map_latest.json") if (run/"shared_map_latest.json").exists() else None,completed="done t=" in (run/"controller.log").read_text())
data=[]
for p,n in (("latest_grid_multi","多障碍物绕行"),("latest_grid_full_corridor","狭窄通道"),("latest_grid_full_open","开阔场地")):
    if (root/p).exists():
        run=Path((root/p).read_text().strip())
        if "done t=" in (run/"controller.log").read_text():data.append(load(p,n))
if not data:raise SystemExit("No completed runs")
(root/"grid_replay_data.js").write_text("const DATA = "+json.dumps(data,ensure_ascii=False,separators=(",",":"))+";",encoding="utf-8")
print([(d["title"],len(d["rows"])) for d in data])
