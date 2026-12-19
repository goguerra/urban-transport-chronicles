"""Comprobar el expediente editorial UTC y, opcionalmente, repetir resultados.
No sustituye revisión de fuentes, derechos, metodología ni revisión visual.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import venv
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
ID = re.compile(r"20\d{2}-\d{3}")
VERSION = re.compile(r"\d+\.\d+\.\d+")
GATES = ("provenance", "reuse", "data_quality", "reproduction", "visuals", "editorial")
CORE = ("index.qmd", "metadata.yml", "README.md", "QAQC.md", "REUSE.md",
        "references.bib", "CITATION.cff", "CHANGELOG.md", "data/README.md", "publication.yml")
ROLES = {"data", "code", "dependencies", "figure", "results", "style"}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def read_yaml(path):
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    require(isinstance(value, dict), f"YAML no es un objeto: {path}")
    return value

def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    require(text.startswith("---\n"), f"Falta front matter: {path}")
    parts = text.split("\n---", 1)
    require(len(parts) == 2, f"Front matter incompleto: {path}")
    value = yaml.safe_load(parts[0][4:])
    require(isinstance(value, dict), f"Front matter inválido: {path}")
    return value

def safe_file(directory, relative):
    require(isinstance(relative, str) and relative and "\\" not in relative, "Ruta no válida")
    p = Path(relative)
    require(not p.is_absolute() and ".." not in p.parts, f"Ruta no permitida: {relative}")
    root = directory.resolve()
    resolved = (directory / p).resolve()
    require(resolved.is_relative_to(root) and resolved.is_file(), f"Archivo ausente o ajeno: {relative}")
    return resolved

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024*1024), b""):
            h.update(block)
    return h.hexdigest()

def present(value):
    return isinstance(value, str) and bool(value.strip())

def inspect_study(directory):
    require(ID.fullmatch(directory.name), f"Identificador inválido: {directory.name}")
    for rel in CORE:
        safe_file(directory, rel)
    meta = read_yaml(directory / "metadata.yml")
    front = frontmatter(directory / "index.qmd")
    manifest = read_yaml(directory / "publication.yml")
    require(meta.get("id") == f"UTC-{directory.name}", "ID no coincide con directorio")
    require(VERSION.fullmatch(str(meta.get("version",""))), "Versión no es X.Y.Z")
    require(present(meta.get("title")) and front.get("title") == meta["title"], "Título desalineado")
    require(isinstance(meta.get("authors"),list) and meta["authors"] and
            all(present(a) for a in meta["authors"]), "Autoría no documentada")
    require(front.get("author") == (meta["authors"][0] if len(meta["authors"]) == 1 else meta["authors"]),
            "Autoría del artículo desalineada")
    require(manifest.get("schema_version")==1, "Esquema de publicación desconocido")
    state = meta.get("status")
    require(state in {"draft", "review", "published"}, f"Estado no válido: {state}")
    if state != "published":
        require(front.get("draft") is True, "Borrador/revisión debe tener draft: true")
        return {"id": meta["id"], "status": state}
    require(front.get("draft") is False, "Publicado debe tener draft: false")
    require(present(front.get("description")), "Falta descripción editorial")
    for k in ("spatial_scope","temporal_scope","cutoff_date","publication_date"):
        require(bool(meta.get(k)), f"Metadato obligatorio: {k}")
    require(str(front.get("date"))==str(meta["publication_date"]), "Fecha desalineada")
    require("@" in (directory/"references.bib").read_text(encoding="utf-8"), "Referencias bibliográficas vacías")
    cff=read_yaml(directory/"CITATION.cff")
    require(cff.get("cff-version")=="1.2.0" and cff.get("title")==meta["title"] and
            str(cff.get("version"))==str(meta["version"]) and
            str(cff.get("date-released"))==str(meta["publication_date"]) and cff.get("authors"),
            "Citación CFF incompleta o desalineada")
    require(present(cff.get("url")), "Citación sin URL de publicación")
    cls=manifest.get("publication_class")
    require(cls in {"complete","descriptive_with_reservations"}, "Clase editorial no declarada")
    require(manifest.get("version")==meta["version"], "Versión de manifiesto desalineada")
    checks=manifest.get("checks")
    require(isinstance(checks,dict) and set(checks)==set(GATES), "Puertas QA/QC incompletas")
    for gate in GATES:
        check=checks[gate]
        require(isinstance(check,dict), f"Control inválido: {gate}")
        status=check.get("status")
        allow_conditional=gate=="data_quality" and cls=="descriptive_with_reservations"
        require(status=="pass" or (status=="conditional" and allow_conditional), f"Control no aprobado: {gate}")
        safe_file(directory,check.get("evidence"))
        require(present(check.get("note")), f"Falta decisión documentada: {gate}")
    if cls=="descriptive_with_reservations":
        require(isinstance(manifest.get("reservations"),list) and manifest["reservations"] and
                all(present(x) for x in manifest["reservations"]), "Publicación condicionada sin reservas")
    files=manifest.get("artifacts")
    require(isinstance(files,list) and files, "Manifiesto sin artefactos")
    known={}
    for spec in files:
        require(isinstance(spec,dict), "Artefacto inválido")
        rel=spec.get("path")
        path=safe_file(directory,rel)
        role=spec.get("role")
        require(role in ROLES and rel not in known, f"Rol o duplicado inválido: {rel}")
        require(spec.get("sha256")==digest(path), f"Huella SHA-256 no coincide: {rel}")
        known[rel]=role
    for role in ("data","code","dependencies","figure","results"):
        require(role in known.values(),f"Falta artefacto: {role}")
    rep=manifest.get("reproduction")
    require(isinstance(rep,dict) and rep.get("runner")=="python", "Runner no habilitado")
    for key,role in (("script","code"),("requirements","dependencies"),("expected_json","results")):
        require(known.get(rep.get(key))==role, f"Reproducción no incluida en manifiesto: {key}")
    require(rep["script"].endswith(".py"), "El runner requiere un script Python")
    outputs=rep.get("expected_figures")
    require(isinstance(outputs,list) and outputs and len(outputs)==len(set(outputs)) and
            all(known.get(p)=="figure" for p in outputs), "Figuras esperadas no declaradas")
    # El archivo de resultados es JSON, y cada nombre de salida debe ser único.
    json.loads(safe_file(directory,rep["expected_json"]).read_text(encoding="utf-8"))
    names=[Path(rep["expected_json"]).name]+[Path(p).name for p in outputs]
    require(len(names)==len(set(names)), "Nombres de salida ambiguos")
    return {"id":meta["id"],"status":state,"class":cls,"manifest":manifest}

def reproduce(directory, manifest, isolated=False):
    rep=manifest["reproduction"]
    with tempfile.TemporaryDirectory(prefix="utc-qaqc-") as td:
        tmp=Path(td)
        python=sys.executable
        if isolated:
            env=tmp/"venv"
            venv.EnvBuilder(with_pip=True).create(env)
            python=str(env/("Scripts/python.exe" if sys.platform=="win32" else "bin/python"))
            subprocess.run([python,"-m","pip","install","-r",str(safe_file(directory,rep["requirements"]))],
                           cwd=directory,check=True,timeout=900)
        out=tmp/"outputs"
        out.mkdir()
        subprocess.run([python,str(safe_file(directory,rep["script"])),"--output-dir",str(out)],
                       cwd=directory,check=True,timeout=900)
        expected=safe_file(directory,rep["expected_json"])
        actual=safe_file(out,expected.name)
        require(json.loads(actual.read_text(encoding="utf-8"))==json.loads(expected.read_text(encoding="utf-8")),
                f"Resultados numéricos no coinciden: {directory.name}")
        for rel in rep["expected_figures"]:
            generated=safe_file(out,Path(rel).name)
            require(generated.stat().st_size>0,f"Figura vacía: {rel}")
        # No comparamos bytes de figuras: fuentes y metadatos SVG pueden variar. Revisión visual es humana.

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=ROOT)
    p.add_argument("--reproduce",action="store_true")
    p.add_argument("--isolated",action="store_true",help="Entorno virtual por estudio, instala requisitos")
    args=p.parse_args()
    root=args.root.resolve()
    require((root/"research").is_dir(),"No se encuentra research/")
    errors=[]
    studies=[d for d in sorted((root/"research").iterdir()) if d.is_dir() and ID.fullmatch(d.name)]
    require(bool(studies),"No se encontraron expedientes de investigación")
    # Impedir que un QMD fuera de un expediente validado se publique por el glob de Quarto.
    allowed={root/"research"/"index.qmd"} | {d/"index.qmd" for d in studies}
    unexpected=set((root/"research").rglob("*.qmd"))-allowed
    require(not unexpected,"QMD fuera de expediente validado: "+", ".join(str(p.relative_to(root)) for p in sorted(unexpected)))

    for directory in studies:
        try:
            result=inspect_study(directory)
            if args.reproduce and result["status"]=="published":
                reproduce(directory,result["manifest"],args.isolated)
            print(f"OK {result['id']} | {result['status']}"+
                  (" | reproducción comprobada" if args.reproduce and result["status"]=="published" else ""))
        except (ValueError, OSError, yaml.YAMLError, subprocess.SubprocessError, TypeError, KeyError) as exc:
            errors.append(f"{directory.name}: {exc}")
    if errors:
        print("\n".join("ERROR "+e for e in errors),file=sys.stderr)
        return 1
    print(f"{len(studies)} expediente(s) verificado(s).")
    return 0

if __name__=="__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError) as exc:
        print(f"ERROR {exc}",file=sys.stderr)
        sys.exit(1)
