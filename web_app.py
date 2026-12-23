"""Small web interface for running the Topic 2 assessment locally/on Render.
Uses only Python's standard library; assessment logic remains in the original scripts.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
TASKS = {
    "tests": [sys.executable, "-m", "pytest", "-q"],
    "gridworld": [sys.executable, "gridworld.py"],
    "audit-agent": [sys.executable, "audit.py", "traces/topic1_agent_example.json"],
    "audit-chatbot": [sys.executable, "audit.py", "traces/plain_chatbot.json"],
    "compare": [sys.executable, "compare.py"],
    "experiment": [sys.executable, "experiment.py"],
}

PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Topic 2 | Agentic AI Assessment</title>
<style>
:root{color-scheme:dark;font-family:Inter,system-ui,Arial}*{box-sizing:border-box}body{margin:0;background:#0b1020;color:#e8edf7}
main{max-width:1000px;margin:auto;padding:36px 22px}.tag{color:#8eb7ff;font-weight:700;letter-spacing:.12em;text-transform:uppercase;font-size:12px}
h1{font-size:clamp(30px,5vw,48px);margin:10px 0}p{color:#aebbd0;line-height:1.65}.panel{background:#121b30;border:1px solid #263653;border-radius:16px;padding:20px;margin:18px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}.item{background:#17243b;border:1px solid #2b3d5d;border-radius:12px;padding:16px}
button{border:0;border-radius:9px;background:#3678e5;color:white;font-weight:700;padding:11px 15px;cursor:pointer}button:disabled{opacity:.5}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#070c17;border-radius:10px;padding:16px;min-height:100px;color:#c9e2ff;line-height:1.5}
small{color:#8fa2bf}.status{color:#8de0ae}footer{margin-top:28px;color:#8292aa;font-size:13px}a{color:#91bcff}
</style></head><body><main>
<div class="tag">Topic 2 · Agentic systems</div><h1>What Makes an AI System Agentic?</h1>
<p>A runnable demonstration of the five assessment properties: persistent goal, environment interaction, observation use, action, and autonomy. Select a task to execute the original Python assessment code on this service.</p>
<div class="panel"><strong class="status" id="health">Checking service…</strong><p>Assessment runtime · Python standard library · No external AI API required.</p></div>
<div class="grid">
<div class="item"><h3>Automated tests</h3><p>Run the complete pytest suite.</p><button onclick="run('tests')">Run tests</button></div>
<div class="item"><h3>Gridworld</h3><p>Observe the 5×5 world and navigate to the target.</p><button onclick="run('gridworld')">Run gridworld</button></div>
<div class="item"><h3>Agent trace audit</h3><p>Score the supplied agent-style example trace.</p><button onclick="run('audit-agent')">Audit agent trace</button></div>
<div class="item"><h3>Chatbot audit</h3><p>Compare a response-only chatbot trace.</p><button onclick="run('audit-chatbot')">Audit chatbot</button></div>
<div class="item"><h3>System comparison</h3><p>Run all three trace scorecards and ranking.</p><button onclick="run('compare')">Compare systems</button></div>
<div class="item"><h3>Autonomy experiment</h3><p>Compare supervised, write-gated and unattended modes.</p><button onclick="run('experiment')">Run experiment</button></div>
</div>
<div class="panel"><h3 id="resultTitle">Execution output</h3><small id="resultStatus">Choose a task above. Output appears here.</small><pre id="output">Ready.</pre></div>
<p>Source code: <a href="https://github.com/Shan-2hub/AI-System-Agentic" target="_blank" rel="noreferrer">GitHub repository</a></p>
<footer>Topic 2 assessment demonstration. The supplied Topic 1 candidate is an example trace, not a verified execution of the original Topic 1 agent. Autonomy experiment is deterministic and simulated; it does not benchmark an LLM.</footer>
</main><script>
async function run(task){const out=document.getElementById('output'),s=document.getElementById('resultStatus');out.textContent='Running '+task+'…';s.textContent='Executing';document.querySelectorAll('button').forEach(b=>b.disabled=true);
try{const r=await fetch('/api/run/'+task,{method:'POST'});const d=await r.json();out.textContent=d.output||d.error||'No output';s.textContent='Exit code: '+d.exit_code+(d.timed_out?' · Timed out':'');}
catch(e){out.textContent=String(e);s.textContent='Request failed';}finally{document.querySelectorAll('button').forEach(b=>b.disabled=false);}}
fetch('/api/health').then(r=>r.json()).then(d=>document.getElementById('health').textContent='● Service online · '+d.python).catch(()=>document.getElementById('health').textContent='Service health check unavailable');
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            data = PAGE.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        elif self.path == "/api/health":
            self.send_json(200, {"status": "ok", "python": sys.version.split()[0]})
        else:
            self.send_json(404, {"error": "Not found"})

    def do_POST(self):
        task = self.path.removeprefix("/api/run/")
        command = TASKS.get(task)
        if not command:
            self.send_json(404, {"error": "Unknown task"})
            return
        try:
            result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                                    timeout=45, check=False)
            output = (result.stdout + ("\n" + result.stderr if result.stderr else "")).strip()
            self.send_json(200, {"task": task, "exit_code": result.returncode,
                                 "output": output[-18000:]})
        except subprocess.TimeoutExpired as exc:
            partial = (exc.stdout or b"")
            if isinstance(partial, bytes):
                partial = partial.decode(errors="replace")
            self.send_json(200, {"task": task, "exit_code": 124, "timed_out": True,
                                 "output": str(partial)[-18000:] + "\nTask exceeded 45 seconds."})

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"Topic 2 assessment web app listening on {port}", flush=True)
    server.serve_forever()
