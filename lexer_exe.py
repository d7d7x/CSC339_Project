import os
import sys

import lexer


def run_by_double_click():
    if getattr(sys, "frozen", False):
        folder = os.path.dirname(sys.executable)
    else:
        folder = os.path.dirname(os.path.abspath(__file__))
    os.chdir(folder)
    tests = sorted(os.listdir("tests")) if os.path.isdir("tests") else []
    for name in tests:
        path = os.path.join("tests", name)
        print("=" * 50)
        print("tokens.spec  +  " + path)
        print("=" * 50)
        sys.argv = [sys.argv[0], "tokens.spec", path]
        try:
            lexer.main()
        except SystemExit:
            pass
        sys.stdout.flush()
        sys.stderr.flush()
        print()
    if not tests:
        print("The tests folder was not found next to lexer.exe")
    input("Press Enter to close")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.exit(lexer.main())
    run_by_double_click()
