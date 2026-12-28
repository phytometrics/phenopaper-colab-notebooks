import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
import open_primary as p

XML=b'''<article article-type="research-article" xmlns:xlink="http://www.w3.org/1999/xlink"><front><article-meta>
<article-id pub-id-type="doi">10.1234/test</article-id><article-id pub-id-type="pmcid">PMC1</article-id>
<contrib contrib-type="author"><name><surname>Author</surname></name></contrib>
<permissions><license><ext-link xlink:href="https://creativecommons.org/licenses/by/4.0/"/></license></permissions>
</article-meta></front><body><sec id="s2"><title>Methods</title><p>Resistance scores are assigned to samples on the documented scale.</p></sec></body></article>'''

class TestPrimary(unittest.TestCase):
    def test_identity_license(self):
        for raw in [XML.replace(b"by/",b"by-nc/"),XML.replace(b"PMC1",b"PMC2"),
                    XML.replace(b"10.1234",b"10.9999"),XML.replace(b"research-article",b"preprint")]:
            self.assertEqual(p.passages(raw,"10.1234/test","PMC1"),[])
        with self.assertRaises(ValueError):
            p.passages(b"<!ENTITY "+XML,"10.1234/test","PMC1")
    def test_exact_selection_and_no_overwrite(self):
        rows=p.passages(XML,"10.1234/test","PMC1")
        for ids in ([True],[1],[-1],[],["invented"]):
            self.assertEqual(p.choose(rows,"scale",lambda _:dict(indices=ids)),[])
        selected=p.choose(rows,"scale",lambda _:dict(indices=[0],summary="invented"))
        self.assertTrue(selected[0]["summary"].startswith("Resistance scores"))
        self.assertIn("Methods, paragraph 1",selected[0]["locator"])
        with TemporaryDirectory() as d:
            args=(Path(d),dict(pid="p-test",id="a"*64),"10.1234/test",b"original",selected)
            p.deposit(*args)
            with self.assertRaises(FileExistsError):
                p.deposit(*args)
    def test_identifier(self):
        data=dict(doi="10.1234/test",pmcid="PMC1",source="MED",isOpenAccess="Y")
        with patch.object(p,"fetch",return_value=p.json.dumps(dict(resultList=dict(result=[data])))):
            self.assertEqual(p.find_pmc("10.1234/test"),"PMC1")
            self.assertIsNone(p.find_pmc("10.1234/other"))
