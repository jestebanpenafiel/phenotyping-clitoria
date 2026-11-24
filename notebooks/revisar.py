import json
nb = json.load(open("13_reporte.ipynb", encoding="utf-8"))
for i, c in enumerate(nb["cells"]):
    if c["cell_type"] != "code":
        continue
    sal = [o.get("output_type") for o in c.get("outputs", [])]
    print("celda", i, "| exec =", c.get("execution_count"), "| salidas =", sal)
    for o in c.get("outputs", []):
        if o.get("output_type") == "error":
            print("    ERROR:", o.get("ename"), o.get("evalue"))
