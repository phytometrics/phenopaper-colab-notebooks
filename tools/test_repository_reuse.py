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
