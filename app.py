import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024  # 64 KB source/input request limit

COMPILE_TIMEOUT = int(os.getenv("COMPILE_TIMEOUT", "10"))
RUN_TIMEOUT = int(os.getenv("RUN_TIMEOUT", "3"))
MAX_OUTPUT = 20000

DEFAULT_SOURCE = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. HELLO.
       PROCEDURE DIVISION.
           DISPLAY "Hello, COBOL world!".
           STOP RUN.
"""

@app.get("/")
def index():
    return render_template("index.html", default_source=DEFAULT_SOURCE)

@app.get("/health")
def health():
    return jsonify({"ok": True, "compiler": shutil.which("cobc") is not None})

@app.post("/api/run")
def run_program():
    data = request.get_json(silent=True) or {}
    source = data.get("source", "")
    stdin_text = data.get("stdin", "")
    if not isinstance(source, str) or not source.strip():
        return jsonify(error="Enter a COBOL program first."), 400
    if len(source.encode("utf-8")) > 48 * 1024:
        return jsonify(error="Source is too large (maximum 48 KB)."), 413
    if not isinstance(stdin_text, str) or len(stdin_text) > 8000:
        return jsonify(error="Input is too large."), 400
    compiler = shutil.which("cobc")
    if not compiler:
        return jsonify(error="GnuCOBOL (cobc) is not installed on the server. See README.md."), 503

    with tempfile.TemporaryDirectory(prefix="cobol-") as temp:
        work = Path(temp)
        source_path = work / "main.cob"
        binary_path = work / "program"
        source_path.write_text(source, encoding="utf-8")
        try:
            compile_result = subprocess.run(
                [compiler, "-x", "-free", str(source_path), "-o", str(binary_path)],
                cwd=work, capture_output=True, text=True, timeout=COMPILE_TIMEOUT,
                env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(work)}
            )
        except subprocess.TimeoutExpired:
            return jsonify(error=f"Compilation exceeded {COMPILE_TIMEOUT} seconds."), 408

        if compile_result.returncode != 0:
            return jsonify(
                success=False, stage="compile",
                output=(compile_result.stdout + compile_result.stderr)[-MAX_OUTPUT:]
            )

        try:
            run_result = subprocess.run(
                [str(binary_path)], cwd=work, input=stdin_text, capture_output=True,
                text=True, timeout=RUN_TIMEOUT,
                env={"PATH": "/usr/bin:/bin", "HOME": str(work)}
            )
            output = run_result.stdout + run_result.stderr
            return jsonify(
                success=(run_result.returncode == 0), stage="run",
                output=output[-MAX_OUTPUT:] or "(Program finished with no output.)",
                exit_code=run_result.returncode
            )
        except subprocess.TimeoutExpired as exc:
            partial = (exc.stdout or "") + (exc.stderr or "")
            if isinstance(partial, bytes):
                partial = partial.decode("utf-8", errors="replace")
            return jsonify(success=False, stage="run",
                           output=(partial + f"\nStopped: execution exceeded {RUN_TIMEOUT} seconds." )[-MAX_OUTPUT:])

@app.errorhandler(413)
def too_large(_):
    return jsonify(error="Request too large."), 413

if __name__ == "__main__":
    # For local development only. Use a production WSGI server for deployment.
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
