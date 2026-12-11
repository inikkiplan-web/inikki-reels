"""The Control Room page itself: builds it, then draws every page and every sheet in a pretend browser and presses the
main buttons (tests/control_room_page.js). Nothing is sent: the pretend browser has no Drive.
Run: python -m tests.test_control_room_page   (needs node; without node it says so and passes)"""
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main():
    node = shutil.which("node")
    if not node:
        print("skip: node is not installed here, so the page was not drawn")
        return
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "page.html"
        b = subprocess.run([sys.executable, str(ROOT / "control-room" / "build.py"), "--out", str(out)], capture_output=True, text=True, check=False)
        print(b.stdout.strip())
        if b.returncode or not out.exists():
            print("FAIL the page did not build\n" + b.stderr[-2000:])
            sys.exit(1)
        page = out.read_text(encoding="utf-8")
        print(("ok   " if "__PREVIEW__" not in page and "const PREVIEW = false" in page else "FAIL ") + "the page is built as the live page (buttons send)")
        r = subprocess.run([node, str(ROOT / "tests" / "control_room_page.js"), str(out)], capture_output=True, text=True, check=False)
        print(r.stdout + r.stderr[-2000:])
        sys.exit(r.returncode or ("const PREVIEW = false" not in page))


if __name__ == "__main__":
    main()
