"""Generar el catálogo de datos a partir de expedientes publicados y validados."""
from __future__ import annotations
import argparse
from pathlib import Path
from urllib.parse import quote
from check_research import ROOT, ID, inspect_study, read_yaml

def render(root):
    entries=[]
    for directory in (root/"research").iterdir():
        if directory.is_dir() and ID.fullmatch(directory.name):
            result=inspect_study(directory)
            if result["status"]=="published":
                entries.append((read_yaml(directory/"metadata.yml"),directory,result["manifest"]))
    entries.sort(key=lambda e:(str(e[0]["publication_date"]),e[0]["id"]),reverse=True)
    lines=["<!-- Generado por scripts/build_catalog.py. No editar a mano. -->",""]
    for meta,d,manifest in entries:
        rel=f"research/{d.name}"
        base=f"https://github.com/goguerra/urban-transport-chronicles/tree/main/{rel}"
        lines.extend([f"## {meta['title']}","",
                      f"**{meta['id']} · v{meta['version']}** — {meta['spatial_scope']}, {meta['temporal_scope']}.","",
                      str(meta.get("data_availability") or "Consultar documentación de cobertura y fuentes."),""])
        for spec in manifest["artifacts"]:
            if spec["role"]=="data":
                file=spec["path"]
                lines.append(f"- [Descargar {Path(file).name}](https://raw.githubusercontent.com/goguerra/urban-transport-chronicles/main/{rel}/{quote(file)})")
        lines.extend([f"- [Diccionario y fuentes]({base}/data)",
                      f"- [Código y auditoría]({base})",
                      f"- [Condiciones de reutilización](https://github.com/goguerra/urban-transport-chronicles/blob/main/{rel}/REUSE.md)",
                      f"- [Investigación asociada](../{rel}/index.qmd)",""])
    if not entries:
        lines.append("Aún no hay investigaciones publicadas.")
    return "\n".join(lines)+"\n"

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=ROOT)
    p.add_argument("--check",action="store_true",help="Falla si el archivo versionado no coincide")
    args=p.parse_args()
    dest=args.root/"data"/"_catalog.qmd"
    content=render(args.root)
    if args.check:
        if not dest.is_file() or dest.read_text(encoding="utf-8")!=content:
            raise SystemExit("Catálogo desactualizado: ejecutar python scripts/build_catalog.py")
    else:
        dest.write_text(content,encoding="utf-8")
    print("Catálogo de datos actualizado." if not args.check else "Catálogo de datos verificado.")

if __name__=="__main__":
    main()
