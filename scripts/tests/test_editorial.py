import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
import yaml

ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"scripts"))
from check_research import inspect_study,read_yaml
from build_catalog import render

class EditorialTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=pathlib.Path(self.tmp.name)
        (self.root/"research").mkdir()
        (self.root/"data").mkdir()
        self.study=self.root/"research"/"2026-001"
        shutil.copytree(ROOT/"research"/"2026-001",self.study)
    def tearDown(self):
        self.tmp.cleanup()
    def run_creator(self):
        return subprocess.run([sys.executable,str(ROOT/"scripts"/"new_research.py"),"2027-001",
                               "--title","Investigación de prueba","--root",str(self.root)],
                              check=True,capture_output=True,text=True)
    def edit_yaml(self,name,fn):
        p=self.study/name
        d=read_yaml(p);fn(d)
        p.write_text(yaml.safe_dump(d,sort_keys=False,allow_unicode=True),encoding="utf-8")
    def test_published_original(self):
        self.assertEqual(inspect_study(self.study)["status"],"published")
    def test_creator_and_catalog_exclude_draft(self):
        self.run_creator()
        d=self.root/"research"/"2027-001"
        self.assertEqual(inspect_study(d)["status"],"draft")
        self.assertNotIn("Investigación de prueba",render(self.root))
        self.assertIn("observaciones.csv",render(self.root))
    def test_creator_refuses_overwrite(self):
        self.run_creator()
        with self.assertRaises(subprocess.CalledProcessError):
            self.run_creator()
    def test_tampered_data(self):
        with (self.study/"data"/"observaciones.csv").open("a",encoding="utf-8") as f:f.write("\n")
        with self.assertRaisesRegex(ValueError,"SHA-256"):
            inspect_study(self.study)
    def test_missing_gate(self):
        self.edit_yaml("publication.yml",lambda x:x["checks"].pop("editorial"))
        with self.assertRaisesRegex(ValueError,"Puertas"):
            inspect_study(self.study)
    def test_pending_quality(self):
        self.edit_yaml("publication.yml",lambda x:x["checks"]["data_quality"].update(status="pending"))
        with self.assertRaisesRegex(ValueError,"Control no aprobado"):
            inspect_study(self.study)
    def test_conditional_not_complete(self):
        self.edit_yaml("publication.yml",lambda x:(x.update(publication_class="complete"),x["checks"]["data_quality"].update(status="conditional")))
        with self.assertRaisesRegex(ValueError,"Control no aprobado"):
            inspect_study(self.study)
    def test_unapproved_draft_cannot_be_visible(self):
        self.edit_yaml("metadata.yml",lambda x:x.update(status="draft"))
        with self.assertRaisesRegex(ValueError,"draft: true"):
            inspect_study(self.study)
    def test_missing_citation(self):
        (self.study/"CITATION.cff").unlink()
        with self.assertRaisesRegex(ValueError,"CITATION"):
            inspect_study(self.study)
    def test_path_escape(self):
        self.edit_yaml("publication.yml",lambda x:x["artifacts"][0].update(path="../outside.csv"))
        with self.assertRaisesRegex(ValueError,"Ruta no permitida"):
            inspect_study(self.study)
    def test_untracked_qmd(self):
        (self.root/"research"/"surprise.qmd").write_text("provisional",encoding="utf-8")
        r=subprocess.run([sys.executable,str(ROOT/"scripts"/"check_research.py"),"--root",str(self.root)],
                         capture_output=True,text=True)
        self.assertNotEqual(r.returncode,0)
        self.assertIn("QMD fuera de expediente",r.stderr)
if __name__=="__main__":
    unittest.main()
