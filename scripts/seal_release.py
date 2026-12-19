"""Actualizar huellas SHA-256 de los archivos declarados, sin aprobar puertas."""
import argparse
from pathlib import Path
import yaml
from check_research import ROOT, ID, read_yaml, safe_file, digest, require

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("identifier")
    p.add_argument("--root",type=Path,default=ROOT)
    args=p.parse_args()
    require(ID.fullmatch(args.identifier),"Identificador no válido")
    directory=args.root/"research"/args.identifier
    manifest=directory/"publication.yml"
    data=read_yaml(manifest)
    require(isinstance(data.get("artifacts"),list) and data["artifacts"],"Declarar artefactos primero")
    for item in data["artifacts"]:
        item["sha256"]=digest(safe_file(directory,item["path"]))
    manifest.write_text(yaml.safe_dump(data,sort_keys=False,allow_unicode=True),encoding="utf-8")
    print("Huellas actualizadas. Revisar evidencias, versión y autorización; no se aprobó ninguna puerta ni se publicó.")

if __name__=="__main__":
    main()
