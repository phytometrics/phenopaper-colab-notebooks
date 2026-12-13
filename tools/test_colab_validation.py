from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from types import ModuleType, SimpleNamespace
import json
import sys
import unittest
from unittest.mock import Mock, patch

import colab_validation as val
import quality_worker as worker


def nb(sources, *, outputs=None):
    return json.dumps({"nbformat":4,"nbformat_minor":5,"metadata":{},"cells":[
        dict(id=f"c{i}",cell_type="code",source=text,metadata={},execution_count=None,
             outputs=(outputs[i] if outputs is not None else [])) for i,text in enumerate(sources)]}).encode()


def events(sources, hardware="NONE"):
    return ("\n".join(json.dumps(row) for row in [
        {"event_type":"session_created","accelerator":hardware},
        *[{"event_type":"execution","cell_id":f"c{i}",
           "cell_index":i if len(sources)>1 else None,"code":code,"outputs":[]} for i,code in enumerate(sources)]
    ])+"\n").encode()


class AllocationWait(RuntimeError): pass
class AllocationUncertain(RuntimeError): pass


class ColabValidationTest(unittest.TestCase):
    def test_statically_allows_science_changes_but_not_new_shell_or_private_credentials(self):
        original = nb(["import numpy as np\nx = np.arange(3)","print(x)"])
        self.assertEqual(val.eligible(original,nb(["import numpy as np\nx = np.arange(4)","print(x)"])),[0])
        self.assertEqual(val.eligible(nb(["%%capture\nx = 2"]),nb(["%%capture\nx = 3"])),[0])
        for spurious in ("!pip install surprise", "import subprocess\nsubprocess.run(['python','a.py'])",
                         "import socket as s\ns.socket()", "eval('1')", "from google.colab import userdata\nuserdata.get('x')",
                         "from os import system as shell\nshell('python external.py')"):
            with self.subTest(spurious=spurious), self.assertRaises(val.ManualValidation):
                val.eligible(original, nb(["import numpy as np\nx = np.arange(4)",spurious]))

    def test_requires_exact_sources_fresh_hardware_history_and_full_cell_completion(self):
        src = ["x = 3","print(x)"]
        image = {"output_type":"display_data","data":{"image/png":"fixture"}}
        self.assertEqual(val.verify_output(nb(src),nb(src,outputs=[[],[image]]),events(src),"CPU",0)["outputs"]["images"],1)
        with self.assertRaisesRegex(val.RuntimeProblem,"source differs"):
            val.verify_output(nb(src),nb(["x = 4","print(x)"]),events(src),"CPU",0)
        with self.assertRaisesRegex(val.RuntimeProblem,"runtime or requested hardware"):
            val.verify_output(nb(src),nb(src),events(src),"T4",0)
        with self.assertRaisesRegex(val.RuntimeProblem,"1/2"):
            val.verify_output(nb(src),nb(src),events(src[:1]),"CPU",0)
        with self.assertRaisesRegex(val.RuntimeProblem,"history does not match"):
            val.verify_output(nb(src),nb(src),events(["x = 4","print(x)"]),"CPU",0)
        with self.assertRaisesRegex(val.BadExecution,"Notebook cell 0: NameError"):
            val.verify_output(nb(src),nb(src,outputs=[[{"output_type":"error","ename":"NameError"}],[]]),
                              events(src),"CPU",0)

    def test_rejects_unescaped_r_braces_in_a_python_format_template_before_allocation(self):
        before = nb(["script = 'repo <- {codename}; cat(p)'.format(codename='noble')"])
        broken = nb(["script = 'repo <- {codename}; for (p in pkgs) {cat(p)}'.format(codename='noble')"])
        fixed = nb(["script = 'repo <- {codename}; for (p in pkgs) {{cat(p)}}'.format(codename='noble')"])
        with self.assertRaisesRegex(val.ManualValidation,"Cell 0.*literal format string"):
            val.eligible(before,broken)
        self.assertEqual(val.eligible(before,fixed),[0])
        self.assertEqual(val.eligible(broken,fixed),[0])

    def test_client_exception_exits_even_when_a_kernel_thread_remains(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            script = path / "colab"
            script.write_text(
                f"#!{sys.executable}\n"
                "import sys\nfrom pathlib import Path\n"
                "sys.path.insert(0, str(Path(__file__).parent))\n"
                "from colab_cli.cli import main\nmain()\n"
            )
            script.chmod(0o755)
            for package in ("colab_cli", "jupyter_kernel_client"):
                (path / package).mkdir()
                (path / package / "__init__.py").touch()
            (path / "jupyter_kernel_client" / "wsclient.py").write_text(
                'def execute_interactive():\n    raise RuntimeError("Connection was lost.")\n'
            )
            (path / "colab_cli" / "cli.py").write_text(
                'import sys\nfrom threading import Event, Thread\n'
                'from jupyter_kernel_client.wsclient import execute_interactive\n\n'
                'def main():\n'
                '    if sys.argv[-1] == "printed":\n'
                '        print("RuntimeError: Connection was lost.")\n        return\n'
                '    if sys.argv[-1] == "unrelated":\n'
                '        raise RuntimeError("Connection was lost.")\n'
                '    Thread(target=Event().wait).start()\n'
                '    execute_interactive()\n'
            )
            log = path / "exec.log"
            env = val.environment(path)
            self.assertEqual(val.cli_run(script, ["exec", "printed"], log, env, 5), 0)
            self.assertEqual(val.cli_run(script, ["exec", "unrelated"], log, env, 5), 1)
            self.assertEqual(val.cli_run(script, ["exec", "disconnect"], log, env, 5),
                             val.CONNECTION_LOST_EXIT)

    def test_execution_failure_exports_history_and_stops_exact_owned_runtime_without_resubmitting(self):
        src = ["print(1)"]
        module = ModuleType("colab_allocation")
        module.AllocationWait, module.AllocationUncertain = AllocationWait, AllocationUncertain
        cli_calls = []
        allocations = []

        @contextmanager
        def gate(_cli, **_opts):
            def allocate(args, **_kwargs):
                allocations.append(args)
                return SimpleNamespace(returncode=0)
            yield [], allocate

        def cli(_path,args,log,_env,_timeout):
            cli_calls.append(args)
            if args[0] == "status":
                log.write_text(f"[{args[2]}] endpoint | Hardware: CPU | Shape: Standard | Variant: DEFAULT")
            if args[0] == "exec":
                return execution_status
            if args[0] == "stop":
                log.write_text("[colab] Session terminated.")
            return 0

        cases = ((None, "timed out"), (val.CONNECTION_LOST_EXIT, "connection was lost"))
        for execution_status, reason in cases:
            cli_calls.clear()
            allocations.clear()
            with (
                self.subTest(execution_status=execution_status), TemporaryDirectory() as folder,
                patch.dict(sys.modules,{"colab_allocation":module}), patch.object(val,"cli_run",side_effect=cli),
            ):
                path = Path(folder)
                before = Mock()
                with self.assertRaisesRegex(val.RuntimeProblem,reason):
                    val.run_runtime(Path("/cli"),"CPU",nb(src),path,gate,before,lambda:True)
                before.assert_called_once_with("CPU")
                name = allocations[0][2]
                self.assertRegex(name,val.SAFE_SESSION)
                self.assertEqual([a[0] for a in cli_calls],["status","exec","log","stop"])
                self.assertTrue(all(a[2] == name for a in cli_calls))
                self.assertEqual(json.loads((path/"attempt.json").read_text())["phase"],"finished")

    def test_allocation_503_defers_only_after_confirming_cleanup(self):
        module = ModuleType("colab_allocation")
        module.AllocationWait, module.AllocationUncertain = AllocationWait, AllocationUncertain
        cases = (
            ("Service Unavailable", 0, AllocationWait, "finished"),
            ("Service Unavailable", 1, val.RuntimeProblem, "cleanup_unconfirmed"),
            ("Bad Gateway", 0, val.RuntimeProblem, "finished"),
        )
        for reason, stop_status, exception, phase in cases:
            allocated = []
            cli_calls = []

            @contextmanager
            def gate(_cli, **_opts):
                def allocate(args, *, stdout, **_kwargs):
                    allocated.append(args[2])
                    stdout.write(f"ColabRequestError: Failed to issue request POST \n"
                                 f"https://colab.example/assign: {reason}\n".encode())
                    return SimpleNamespace(returncode=1)
                yield [], allocate

            def cli(_path, args, log, _env, _timeout):
                cli_calls.append(args)
                if stop_status == 0:
                    log.write_text("Session terminated.")
                return stop_status

            with (
                self.subTest(reason=reason, stop_status=stop_status), TemporaryDirectory() as folder,
                patch.dict(sys.modules, {"colab_allocation":module}), patch.object(val, "cli_run", side_effect=cli),
            ):
                path = Path(folder)
                with self.assertRaises(exception):
                    val.run_runtime(Path("/cli"), "CPU", nb(["print(1)"]), path, gate, lambda _: None, lambda: True)
                self.assertEqual(cli_calls, [["stop", "-s", allocated[0]]])
                self.assertEqual(json.loads((path/"attempt.json").read_text())["phase"], phase)

    def test_validation_claim_does_not_take_other_work_and_budget_is_bounded(self):
        module = ModuleType("colab_allocation")
        module.AllocationWait = AllocationWait
        now = 1796729800
        with TemporaryDirectory() as folder, patch.dict(sys.modules,{"colab_allocation":module}):
            db = worker.connect(Path(folder))
            try:
                worker.sync(db,{"p-"+"a"*32:("1"*40,None,"2026-12-08")},"x"*40,now)
                row_id = db.execute("SELECT id FROM versions").fetchone()[0]
                self.assertIsNone(worker.claim(db,"validation",now))
                with db:
                    db.execute("UPDATE versions SET review='revise', revision='awaiting_validation'")
                self.assertEqual(worker.claim(db,"validation",now)["id"],row_id)
                self.assertIsNone(worker.claim(db,"validation",now))
                self.assertEqual(db.execute("SELECT revision FROM versions").fetchone()[0],"validation_running")
                worker.reserve_validation(db,2,"T4",now)
                with self.assertRaisesRegex(AllocationWait,"Daily T4"):
                    worker.reserve_validation(db,2,"T4",now)
                worker.reserve_validation(db,2,"CPU",now)
                with self.assertRaisesRegex(AllocationWait,"Daily Colab"):
                    worker.reserve_validation(db,2,"CPU",now)
                worker.reserve_validation(db,2,"T4",now+86400)
                worker.pause_validation(db,row_id,"The two Colab runtime slots are occupied",now)
                self.assertIsNone(worker.claim(db,"validation",now+1))
                self.assertEqual(worker.claim(db,"validation",now+1800)["id"],row_id)
            finally:
                db.close()


if __name__ == "__main__":
    unittest.main()
