import csv,json
from leitura import linhas
from pathlib import Path
root=Path(__file__).resolve().parent
for files,name in [(("sintetico",),"sintetico"),(("bacias","predios"),"replay")]:
    values=[]
    for f in files:
        for l in linhas(root/(f+".jsonl")):
            d=json.loads(l); variants=d.pop("metrics")
            for k,m in variants.items():
                values.append(dict(**d,variant=k,**m))
    with (root/(name+".csv")).open("w",newline="",encoding="utf-8-sig") as out:
        tab=csv.DictWriter(out,fieldnames=list(values[0]))
        tab.writeheader()
        tab.writerows(values)
