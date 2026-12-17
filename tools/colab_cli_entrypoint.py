"""Run the local Colab CLI without leaving disconnected kernel threads alive."""

import os
import runpy
import sys
import traceback


CONNECTION_LOST_EXIT = 75


def main():
    sys.argv = sys.argv[1:]
    try:
        runpy.run_path(sys.argv[0], run_name="__main__")
    except RuntimeError as exc:
        origin = exc.__traceback__
        while origin.tb_next is not None:
            origin = origin.tb_next
        frame = origin.tb_frame
        from_kernel_client = (
            frame.f_globals.get("__name__") == "jupyter_kernel_client.wsclient"
            and frame.f_code.co_name == "execute_interactive"
        )
        if type(exc) is not RuntimeError or str(exc) != "Connection was lost." or not from_kernel_client:
            raise
        try:
            traceback.print_exception(exc)
            sys.stdout.flush()
            sys.stderr.flush()
        finally:
            # The validation worker owns the runtime and cleans it up after this exit.
            os._exit(CONNECTION_LOST_EXIT)


if __name__ == "__main__":
    main()
