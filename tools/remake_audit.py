"""Throwaway: run the fixed plan check on 18 Dec's plans as first planned, and on the remade Kannathil."""
import os, subprocess, pathlib
out = pathlib.Path("audit-out"); out.mkdir(exist_ok=True)
subprocess.run("git fetch -q origin main claude/plan-picture-check-1218 && git checkout -q origin/claude/plan-picture-check-1218 -- engine config", shell=True, check=True)
subprocess.run("mkdir -p /tmp/orig && git archive 4b3ccc3 plans/2026-12-18 | tar -x -C /tmp/orig", shell=True, check=True)
subprocess.run("git checkout -q origin/main -- plans/2026-12-18", shell=True, check=True)
log = []
for d, tag in (("/tmp/orig/plans/2026-12-18", "first"), ("plans/2026-12-18", "now")):
    for f in sorted(pathlib.Path(d).glob("*.json")):
        r = subprocess.run(["python", "-m", "engine.plancheck", str(f)], capture_output=True, text=True, timeout=600)
        lines = [l for l in (r.stdout + r.stderr).splitlines() if "logo" in l.lower() or "Picture" in l or ": OK" in l or "ERROR" in l or "error" in l.lower()]
        log.append(f"== {tag} {f.name} rc={r.returncode}\n" + "\n".join(lines[:12]))
(out / "check.txt").write_text("\n\n".join(log))
print("\n\n".join(log))
