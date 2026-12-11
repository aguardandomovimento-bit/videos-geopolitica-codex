"""Gerenciador leve dos servidores Termux (cel1, cel2, cel3) via SSH/SCP."""
import json
import subprocess
import sys
import time
from pathlib import Path

WORKER_PY = r'''import json, os, shutil, subprocess, time
from pathlib import Path

BASE = Path.home() / "srv"
INBOX, OUTBOX, LOGS = BASE / "inbox", BASE / "outbox", BASE / "logs"
for d in (INBOX, OUTBOX, LOGS):
    d.mkdir(parents=True, exist_ok=True)

def log(msg):
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n"
    with open(LOGS / "worker.log", "a", encoding="utf-8") as f:
        f.write(line)

def run_job(p: Path):
    job = json.loads(p.read_text(encoding="utf-8"))
    op = job.get("op")
    res = {"id": p.stem, "op": op, "ok": False}
    try:
        if op == "ytdlp":
            out = OUTBOX / job.get("out", f"{p.stem}.mp4")
            cmd = ["yt-dlp", "-f", "bv*+ba/b", "--merge-output-format", "mp4", "-o", str(out), job["url"]]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            res["ok"] = r.returncode == 0
            res["out"] = str(out)
            res["err"] = r.stderr[-500:] if r.returncode else ""
        elif op == "cut":
            out = OUTBOX / job.get("out", f"{p.stem}_cut.mp4")
            cmd = ["ffmpeg", "-y", "-ss", str(job.get("start", "0")), "-i", job["src"], "-t", str(job["duration"])]
            cmd += ["-c:v", "libx264", "-preset", "fast", "-c:a", "aac"] if job.get("reencode") else ["-c", "copy"]
            cmd.append(str(out))
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            res["ok"] = r.returncode == 0
            res["out"] = str(out)
            res["err"] = r.stderr[-500:] if r.returncode else ""
        elif op == "cmd":
            r = subprocess.run(job["cmd"], shell=True, cwd=str(BASE), capture_output=True, text=True, timeout=600)
            res["ok"] = r.returncode == 0
            res["stdout"] = r.stdout[-1000:]
            res["err"] = r.stderr[-500:]
        else:
            res["err"] = f"op desconhecida: {op}"
    except Exception as e:
        res["err"] = str(e)
    (OUTBOX / f"{p.stem}.done.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    shutil.move(str(p), str(LOGS / p.name))
    log(f"job={p.stem} op={op} ok={res['ok']}")

log("worker iniciado")
while True:
    for p in sorted(INBOX.glob("*.json")):
        run_job(p)
    time.sleep(2)
'''


def ssh(host: str, cmd: str) -> str:
    r = subprocess.run(["ssh", host, cmd], capture_output=True, text=True)
    if r.returncode != 0 and r.stderr:
        print(r.stderr.strip(), file=sys.stderr)
    return r.stdout.strip()


def deploy(host: str):
    tmp = Path(__file__).parent / "_worker_tmp.py"
    tmp.write_text(WORKER_PY, encoding="utf-8")
    subprocess.run(["scp", str(tmp), f"{host}:~/srv/worker.py"], check=True)
    tmp.write_text(
        "import os, subprocess\n"
        "subprocess.Popen(['python','-u',os.path.expanduser('~/srv/worker.py')], "
        "stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)\n",
        encoding="utf-8",
    )
    subprocess.run(["scp", str(tmp), f"{host}:~/srv/start.py"], check=True)
    tmp.unlink(missing_ok=True)
    out = ssh(host, "pkill -f '[s]rv/worker.py' 2>/dev/null; termux-wake-lock; python ~/srv/start.py; sleep 1; pgrep -af '[s]rv/worker.py'")
    print(f"{host}: {out}")


def status(host: str):
    out = ssh(host, "pgrep -af '[s]rv/worker.py' || echo STOPPED; ls -1 ~/srv/inbox | wc -l; ls -1 ~/srv/outbox | wc -l")
    print(out)


def enqueue(host: str, op: str, payload: dict):
    job_id = f"job_{int(time.time())}"
    payload["op"] = op
    tmp = Path(__file__).parent / f"_{job_id}.json"
    tmp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    subprocess.run(["scp", str(tmp), f"{host}:~/srv/inbox/{job_id}.json"], check=True)
    tmp.unlink(missing_ok=True)
    print(f"ENQUEUED {host} {job_id}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    host = sys.argv[2] if len(sys.argv) > 2 else "cel1"
    if cmd == "deploy":
        deploy(host)
    elif cmd == "status":
        status(host)
    elif cmd == "enqueue":
        enqueue(host, sys.argv[3], json.loads(sys.argv[4]))
    else:
        print("Uso: termux_srv.py [deploy|status|enqueue] <host> ...")
