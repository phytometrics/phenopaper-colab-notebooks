import json
import unittest
from repository_reuse import check_source


class RepositoryReuseTest(unittest.TestCase):
    def test_repository_provenance(self):
        sha = "a"*40
        source = "https://github.com/example/plant @ " + sha
        def notebook(text):
            return json.dumps({"cells":[{"source":[text]}]})
        check_source(notebook(source), "example/plant", sha)
        for bad in (source.replace("plant", "plant-extra"), source[:-1], source+"\nimport fitz",
                    source+" article.pdf", "https://github.com/example/plant"):
            with self.assertRaises(ValueError):
                check_source(notebook(bad), "example/plant", sha)

class ReuseScreenTest(unittest.TestCase):
    def test_unknown_or_partial_evidence_cannot_authorize(self):
        import reuse_screen as screen
        info=dict(png_cells=[4,7],preview_cell=7)
        answer=dict(repository_only=True,no_restrictions=True,old=[4,7],new=[4,7],paths=["img/a.png"],caption="Detected objects.")
        self.assertIn("img/a.png",screen.validate(answer,answer["paths"],info,info)[0])
        for change in (dict(repository_only=False),dict(no_restrictions=1),dict(old=[4]),dict(new=[]),
                       dict(paths=["b.jpg"]),dict(caption="https://untrusted"),dict(paths=[])):
            with self.assertRaises(ValueError):
                screen.validate(dict(answer,**change),answer["paths"],info,info)

    def test_external_inputs_and_terms_are_held(self):
        import reuse_screen as screen
        source="https://github.com/org/repo " + "a"*40
        for extra in (" https://external.invalid/photo"," paper.pdf"," do not redistribute",
                      " https://github.com/org/other"," no derivatives"," "+ "b"*40):
            raw=json.dumps(dict(nbformat=4,cells=[dict(source=source+extra)])).encode()
            with self.assertRaisesRegex(ValueError,"Ambiguous|External|restriction"):
                screen.packet(raw,b"x")

    def test_table_is_not_a_generic_html_exception(self):
        import reuse_screen as screen
        table='<table border="1" class="dataframe"><tr><td>4</td></tr></table>'
        self.assertFalse(screen.standard_table(table+'<script>anything</script>'))
        self.assertFalse(screen.standard_table(table.replace("4","<img src=x>")))

    def test_archive_inputs_bound_to_open_record_and_both_drafts(self):
        import reuse_screen as screen
        digest="a"*32
        meta=dict(id=123,metadata=dict(license=dict(id="cc-by-4.0"),access_right="open"),
                  files=[dict(key="data.zip",checksum="md5:"+digest)])
        data=dict(cells=["CC-BY-4.0 data.zip "+digest+"\nassert md5sum(path)==md5"])
        self.assertEqual(screen.archive_files("123",meta,data,data),["data.zip"])
        for bad in [dict(meta,id=124),dict(meta,files=[]),dict(meta,metadata=dict(license=dict(id="cc-by-nc-4.0")))]:
            with self.assertRaises(ValueError):
                screen.archive_files("123",bad,data,data)
        with self.assertRaises(ValueError):
            screen.archive_files("123",meta,data,dict(cells=["CC-BY-4.0 data.zip"]))
