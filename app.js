const source = document.getElementById("source");
const gutter = document.getElementById("gutter");
const output = document.getElementById("output");
const state = document.getElementById("resultState");
const runBtn = document.getElementById("runBtn");
const defaultProgram = `       IDENTIFICATION DIVISION.
       PROGRAM-ID. HELLO.
       PROCEDURE DIVISION.
           DISPLAY "Hello, COBOL world!".
           STOP RUN.
`;

function updateLines() {
  const count = source.value.split("\n").length;
  gutter.textContent = Array.from({length: count}, (_, i) => i + 1).join("\n");
  document.getElementById("lineCount").textContent = `${count} LINE${count === 1 ? "" : "S"}`;
}
source.addEventListener("input", updateLines);
source.addEventListener("scroll", () => { gutter.scrollTop = source.scrollTop; });
source.addEventListener("keydown", (e) => {
  if (e.key === "Tab") {
    e.preventDefault();
    const a = source.selectionStart, b = source.selectionEnd;
    source.setRangeText("    ", a, b, "end");
    updateLines();
  }
});
document.getElementById("sampleBtn").addEventListener("click", () => {
  source.value = defaultProgram; updateLines(); source.focus();
});
document.getElementById("clearInput").addEventListener("click", () => {
  document.getElementById("stdin").value = "";
});
runBtn.addEventListener("click", async () => {
  runBtn.disabled = true; runBtn.textContent = "Compiling…";
  state.textContent = "WORKING"; state.className = "state";
  output.textContent = "Compiling and running your program…";
  try {
    const response = await fetch("/api/run", {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({source: source.value, stdin: document.getElementById("stdin").value})
    });
    const data = await response.json();
    if (!response.ok) {
      state.textContent = "ERROR"; state.className = "state err";
      output.textContent = data.error || "Request failed.";
    } else {
      state.textContent = data.success ? "SUCCESS" : "ERROR";
      state.className = data.success ? "state ok" : "state err";
      output.textContent = data.output || "(No output)";
      if (data.stage === "compile") output.textContent = "Compilation failed:\n\n" + data.output;
      if (data.exit_code !== undefined) output.textContent += `\n\n[Exit code: ${data.exit_code}]`;
    }
  } catch (err) {
    state.textContent = "OFFLINE"; state.className = "state err";
    output.textContent = "Could not reach the compiler server. Check your connection and try again.";
  } finally {
    runBtn.disabled = false; runBtn.innerHTML = "<span>▶</span> Run program";
  }
});
updateLines();
