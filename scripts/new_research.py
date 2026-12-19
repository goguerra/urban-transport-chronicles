"""Crear un expediente borrador UTC; no sobrescribe ni publica nada."""
from __future__ import annotations
import argparse
from pathlib import Path
import re
import shutil
import yaml

ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("identifier",help="AAAA-NNN, por ejemplo 2027-001")
    p.add_argument("--title",required=True)
    p.add_argument("--author",default="Gonzalo Guerra Penagos")
    p.add_argument("--root",type=Path,default=ROOT)
    args=p.parse_args()
    if not re.fullmatch(r"20\d{2}-\d{3}",args.identifier):
        p.error("Identificador inválido: use AAAA-NNN")
    if not args.title.strip() or not args.author.strip():
        p.error("Título y autor no pueden estar vacíos")
    if not (args.root/"research").is_dir():
        p.error("El repositorio objetivo no contiene research/")
    dest=args.root/"research"/args.identifier
    if dest.exists():
        p.error(f"Ya existe: {dest}")
    shutil.copytree(ROOT/"templates"/"research",dest)
    yaml_file=dest/"metadata.yml"
    meta=yaml.safe_load(yaml_file.read_text(encoding="utf-8"))
    meta.update(id=f"UTC-{args.identifier}",title=args.title,authors=[args.author])
    yaml_file.write_text(yaml.safe_dump(meta,allow_unicode=True,sort_keys=False),encoding="utf-8")
    index=dest/"index.qmd"
    body=index.read_text(encoding="utf-8").split("\n---",1)[1]
    front={"title":args.title,"author":args.author,"draft":True,"description":""}
    index.write_text("---\n"+yaml.safe_dump(front,allow_unicode=True,sort_keys=False)+"---"+body,encoding="utf-8")
    cff=dest/"CITATION.cff"
    c=yaml.safe_load(cff.read_text(encoding="utf-8"))
    c["title"]=args.title
    names=args.author.strip().split(maxsplit=1)
    c["authors"]=[{"given-names":names[0], "family-names":names[1]}] if len(names)>1 else [{"name":args.author}]
    cff.write_text(yaml.safe_dump(c,allow_unicode=True,sort_keys=False),encoding="utf-8")
    (dest/"assets").mkdir(exist_ok=True)
    print(f"Creado {dest}: borrador local, sin resultados ni publicación.")
    print("Antes de versionar en GitHub, compruebe que no contiene material privado.")

if __name__=="__main__":
    main()
