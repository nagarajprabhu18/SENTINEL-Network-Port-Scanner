# Sentinel — Web-based Network Port Scanner

A polished, local web interface for the educational TCP port scanner. Built with Python
(Flask), HTML, CSS and JavaScript.

## Safety

Use only against systems you own or have explicit permission to test. This application
runs its Flask development server on `127.0.0.1` by default, so it is accessible only
from the same computer. Do not expose the development server to the public internet.

The scanner performs TCP connect checks only. It does not perform UDP scanning, stealth
scanning, OS fingerprinting, vulnerability exploitation, or reliable service detection.

## Features

- Dark, responsive security-console interface
- Hostname or IPv4 target field
- Custom ports and ranges, up to 1,000 ports per scan
- Adjustable TCP connection timeout
- Open port and service-name results
- CSV export of open-port results
- Local-only default binding

## Kali Linux installation

Open a terminal:

```bash
sudo apt update
sudo apt install -y python3 python3-venv unzip
```

Extract the ZIP file (assuming it is in Downloads):

```bash
cd ~/Downloads
unzip network-port-scanner-web.zip
cd network-port-scanner-web
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install Flask:

```bash
pip install Flask
```

Run the application:

```bash
python3 app.py
```

Open Firefox in Kali and visit:

```text
http://127.0.0.1:5000
```

To stop the server, return to the terminal and press `Ctrl+C`. To leave the virtual
environment, run `deactivate`.

## First safe test

1. Keep the target as `127.0.0.1`.
2. Open a second terminal and run:

   ```bash
   python3 -m http.server 8000 --bind 127.0.0.1
   ```

3. In the dashboard, enter `8000` in Port Selection.
4. Click **Launch scan**. Port 8000 should appear as open while the server is running.
5. Stop the test web server with `Ctrl+C`.

## Usage examples

In the dashboard, use:

- `22,80,443` for selected ports
- `1-100` for a small range
- `8000-8010` for a local development range

The application accepts hostnames or IPv4 addresses. It rejects URL paths and schemes.
Each scan is limited to 1,000 ports and the timeout is limited to 0.1–3 seconds.

## Project structure

```text
network-port-scanner-web/
├── app.py
├── requirements.txt
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── app.js
```

## Troubleshooting

**`externally-managed-environment` during pip install**

Use the virtual environment commands shown above. Do not use `sudo pip`.

**`Address already in use`**

Another process may be using port 5000. Stop that process or change the port in the
`app.run(..., port=5000)` line in `app.py`, then visit the matching local URL.

**Flask is not installed**

Activate the environment and run:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

**No open ports appear**

Check that a service is listening on the selected port. Use the local HTTP server test
above. A firewall or connection timeout can affect results.

## Technology stack

- Frontend: HTML5, CSS3, JavaScript
- Backend: Python 3 + Flask
- Scanning: Python `socket` and `concurrent.futures`
- Export: Browser-generated CSV

## Possible next upgrades

- Persistent scan history with SQLite/MySQL
- User authentication for a multi-user deployment
- Scan progress reporting
- PDF reports
- React frontend and Node.js API
- Service/version identification in a controlled lab

This is an educational starter project, not a production security assessment platform.
