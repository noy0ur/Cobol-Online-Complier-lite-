# COBOL Lab — Online Compiler

A responsive, self-hosted COBOL web application. Write COBOL in a browser, submit it to a Python/Flask backend, compile it with **GnuCOBOL (`cobc`)**, and run the executable. It works in Safari on iPhone, Chrome on Android tablets, and Edge/Chrome on Windows 11.

## Important: what "online" means

This project is a web application, not a compiler that runs inside the phone. The browser is the editor; a server must run Python, Linux and GnuCOBOL. Your phone/tablet/laptop opens the same server URL. You can run it on your Windows 11 laptop and access it from other devices on the same Wi-Fi, or deploy the Docker image to a Linux server.

## Fastest setup — Docker (recommended)

1. Install Docker Desktop on Windows 11 and start it.
2. Extract this ZIP to a folder, for example `C:\cobol-online-compiler`.
3. Open PowerShell in that folder.
4. Run:

```powershell
docker compose up --build
```

5. On the Windows laptop, open `http://localhost:5000`.
6. Find the laptop's local IPv4 address using `ipconfig`. On iPhone/Android connected to the same Wi-Fi, open `http://YOUR-LAPTOP-IP:5000` (example format: `http://192.168.1.20:5000`). Allow the port through Windows Firewall on a private network if prompted.

Stop it with `Ctrl+C`, or run `docker compose down` in another terminal.

## Without Docker (Linux)

Install Python 3.10+ and GnuCOBOL, then:

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install -y python3 python3-venv gnucobol
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open `http://localhost:5000`.

## Test program

The editor starts with this program:

```cobol
       IDENTIFICATION DIVISION.
       PROGRAM-ID. HELLO.
       PROCEDURE DIVISION.
           DISPLAY "Hello, COBOL world!".
           STOP RUN.
```

Expected output:

```text
Hello, COBOL world!
```

The compiler uses GnuCOBOL free-format mode (`cobc -x -free`). You may paste free-format COBOL code. For fixed-format source, remove `-free` from the compiler command in `app.py` and follow fixed-column rules.

## Project structure

```text
cobol-online-compiler/
├── app.py
├── requirements.txt
├── Dockerfile
├── compose.yaml
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── app.js
```

## API

`POST /api/run` with JSON:

```json
{"source":"       IDENTIFICATION DIVISION...","stdin":"optional input"}
```

Returns JSON with `success`, `stage`, `output` and (for execution) `exit_code`.

## Safety and deployment notes

- This is intended for personal learning and a trusted private network.
- Submitted COBOL is compiled and executed on the server. Treat it as **untrusted code**.
- The included Docker Compose profile uses a non-root app user, read-only root filesystem, limited memory/CPU/processes, dropped Linux capabilities, no-new-privileges, temporary storage and execution timeouts.
- Do not expose this basic service directly to the public internet or host it for strangers. GnuCOBOL programs can perform file and system operations. For a public multi-user compiler, add a dedicated per-run sandbox such as gVisor/Firecracker or an isolated worker VM, disable outbound networking, enforce CPU/memory/file/output limits, add authentication, rate limiting and monitoring, and have the sandbox reviewed by a security professional.
- The compiler needs to be installed on the server; installing this ZIP on an iPhone alone will not make it compile COBOL.
