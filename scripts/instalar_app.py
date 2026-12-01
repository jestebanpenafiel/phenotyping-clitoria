# destino: scripts/instalar_app.py
"""Instala en el proyecto los archivos de la aplicación descargados (flujo de trabajo automático).

Cada archivo que Claude entrega lleva en su primera línea su destino en el repositorio (por ejemplo «# destino: app/Inicio.py» o
«<!-- destino: app/componentes/flor3d.html -->»). Este script:
  1. busca en Descargas los archivos de los últimos días con esa marca (si hay varias copias del mismo destino, toma la más reciente);
  2. compara cada uno con el que ya está en el proyecto;
  3. con --escribir, archiva la versión anterior en _archivo/<fecha>_app/ y la registra en docs/archivo_manifiesto.csv (F-20), y copia la nueva;
  4. con --ejecutar, abre la aplicación (streamlit run app/Inicio.py).
Sin --escribir solo muestra qué haría.

Uso:  python scripts/instalar_app.py                (solo lectura)
      python scripts/instalar_app.py --escribir     (instala)
      python scripts/instalar_app.py --escribir --ejecutar
"""
import argparse
import csv
import hashlib
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
RAIZ = Path(r"D:\phenotyping clitoria")
DESCARGAS = Path.home() / "Downloads"
MARCA = re.compile(r"destino:\s*([\w./\\-]+)")
DIAS = 3


# Archivos que no admiten comentarios (JSON de Archify): su destino se reconoce por el nombre, aunque el navegador añada «(1)».
POR_NOMBRE = {"foto_medida": "app/flujos/foto_medida.json", "diseno_sin_fuga": "app/flujos/diseno_sin_fuga.json",
              "foto_medida_en": "app/flujos/foto_medida_en.json", "diseno_sin_fuga_en": "app/flujos/diseno_sin_fuga_en.json"}


def destino_de(p):
    if p.suffix.lower() == ".json":
        base = re.sub(r"\s*\(\d+\)$", "", p.stem)
        return POR_NOMBRE.get(base)
    try:
        cabeza = p.read_text(encoding="utf-8", errors="ignore").splitlines()[:2]
    except Exception:
        return None
    for linea in cabeza:
        m = MARCA.search(linea)
        if m:
            return m.group(1).replace("\\", "/")
    return None


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def registrar_manifiesto(filas):
    man = RAIZ / "docs" / "archivo_manifiesto.csv"
    if not man.exists():
        print(f"  (no existe {man.relative_to(RAIZ)}: no se registra)")
        return
    with open(man, encoding="utf-8-sig", newline="") as fh:
        cab = next(csv.reader(fh))
    commit = subprocess.run(["git", "-C", str(RAIZ), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    with open(man, "a", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        for f in filas:
            fila = []
            for c in cab:
                k = c.lower()
                if "sha" in k:
                    fila.append(f["sha256"])
                elif "mencionado" in k:
                    fila.append("scripts/instalar_app.py")
                elif "fecha" in k:
                    fila.append(f["fecha"])
                elif any(s in k for s in ("origen", "original", "ruta_previa", "antes")):
                    fila.append(f["origen"])
                elif any(s in k for s in ("destino", "archivo", "ruta")):
                    fila.append(f["destino"])
                elif any(s in k for s in ("motivo", "razon", "razón", "nota", "descripcion", "descripción")):
                    fila.append(f["motivo"])
                elif "commit" in k:
                    fila.append(commit)
                else:
                    fila.append("")
            w.writerow(fila)
    print(f"  manifiesto: {len(filas)} fila(s) en docs/archivo_manifiesto.csv (columnas: {', '.join(cab)})")


def main():
    ap = argparse.ArgumentParser(description="Instala los archivos de la aplicación descargados.")
    ap.add_argument("--escribir", action="store_true", help="instala (sin esto, solo muestra el plan)")
    ap.add_argument("--ejecutar", action="store_true", help="abre la aplicación al terminar")
    a = ap.parse_args()
    limite = time.time() - DIAS * 86400
    candidatos = {}
    for p in DESCARGAS.iterdir():
        if not p.is_file() or p.stat().st_mtime < limite or p.suffix.lower() not in (".py", ".html", ".json", ".toml", ".css", ".js", ".md"):
            continue
        d = destino_de(p)
        if d and (d not in candidatos or p.stat().st_mtime > candidatos[d].stat().st_mtime):
            candidatos[d] = p
    if not candidatos:
        print(f"No hay archivos con marca de destino en {DESCARGAS} de los últimos {DIAS} días.")
        return
    hoy = datetime.now().strftime("%Y-%m-%d")
    carpeta_archivo = RAIZ / "_archivo" / f"{hoy}_app"
    plan, filas = [], []
    for d, p in sorted(candidatos.items()):
        dest = RAIZ / d
        if not dest.exists():
            plan.append(("nuevo", p, dest))
        elif sha(dest) == sha(p):
            plan.append(("igual", p, dest))
        else:
            plan.append(("reemplaza", p, dest))
    print(f"{'acción':10s}  {'descarga':38s}  destino")
    for accion, p, dest in plan:
        print(f"{accion:10s}  {p.name:38s}  {dest.relative_to(RAIZ)}")
    if not a.escribir:
        print("\n(solo lectura: añade --escribir para instalar)")
        return
    for accion, p, dest in plan:
        if accion == "igual":
            continue
        if accion == "reemplaza":
            arch = carpeta_archivo / dest.relative_to(RAIZ)
            if arch.exists():
                arch = arch.with_name(arch.stem + datetime.now().strftime("_%H%M%S") + arch.suffix)
            arch.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dest, arch)
            filas.append({"sha256": sha(arch), "fecha": hoy, "origen": str(dest.relative_to(RAIZ)).replace("\\", "/"), "destino": str(arch.relative_to(RAIZ)).replace("\\", "/"),
                          "motivo": "versión anterior de la aplicación, sustituida por la nueva (instalar_app.py)"})
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dest)
        print(f"  instalado: {dest.relative_to(RAIZ)}")
    if filas:
        registrar_manifiesto(filas)
    print("listo")
    if a.ejecutar:
        print("abriendo la aplicación: streamlit run app/Inicio.py  (Ctrl+C para cerrar)")
        subprocess.run([sys.executable, "-m", "streamlit", "run", str(RAIZ / "app" / "Inicio.py")], cwd=RAIZ)


if __name__ == "__main__":
    main()
