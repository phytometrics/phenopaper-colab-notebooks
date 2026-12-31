import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import quality_worker as w
import review_records as rr
from test_quality_review import PID, record


class Limited(unittest.TestCase):
    def test_budget_includes_historical_charges_and_excludes_initial(self):
        with TemporaryDirectory() as tmp:
            db = w.connect(Path(tmp))
            row = dict(id="test",fresh=1,record="/state/review-runs/test/file")
            args = (db,row,1,50,50,50,1000)
            w.reserve(*args)
            w.reserve(*args)
            w.reserve(*args,rereview=True)
            with self.assertRaisesRegex(ValueError,"limit"):
                w.reserve(*args,rereview=True)
            self.assertEqual(w.paid_rereviews(db,row),2)
            db.close()

    def test_executed_bytes_and_warning_are_bound(self):
        old = b'{"cells":[{},{}]}'
        raw = b'{"cells": [{}, {"source":"ok"}]}'
        before = record(old,None,True)
        after = record(raw,b"png",True,old)
        result = after["result"]
        before["result"]["axes"]["visualization"] = "revise"
        result["axes"].update(execution="pass", visualization="revise")
        finding = result["findings"][0]
        finding.update(axis="visualization",priority="normal",evidence="Small axis labels")
        self.assertTrue(rr.improved(before,after))
        data = rr.annotate(raw,result)
        self.assertEqual(json.loads(data)["cells"][1:],json.loads(raw)["cells"])
        after.update(executed_sha256=rr.digest(raw),notebook_sha256=rr.digest(data),prior_review_sha256="a"*64)
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"record.json"
            rr.dump(path,after)
            self.assertEqual(rr.load_record(path,PID,data),after)
            for bad in (data.replace(b"Small",b"Large"),data.replace(b"ok",b"no")):
                after["notebook_sha256"] = rr.digest(bad)
                rr.dump(path,after)
                with self.assertRaises(ValueError):
                    rr.load_record(path,PID,bad)
        finding["priority"]="high"
        self.assertFalse(rr.improved(before,after))
        finding["priority"]="normal"
        result["axes"]["training"]="insufficient_evidence"
        self.assertFalse(rr.improved(before,after))
