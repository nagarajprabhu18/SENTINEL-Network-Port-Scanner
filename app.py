#!/usr/bin/env python3
"""Local web interface for an educational TCP port scanner."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from flask import Flask, jsonify, render_template, request
import ipaddress
import re
import socket

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

COMMON_PORTS = [21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 443,
                445, 3306, 3389, 5432, 5900, 6379, 8080, 8443]


def parse_ports(raw):
    ports = set()
    for part in raw.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            pieces = part.split("-", 1)
            if len(pieces) != 2 or not all(x.isdigit() for x in pieces):
                raise ValueError("Use ports like 22,80,443 or a range like 1-100.")
            start, end = map(int, pieces)
            if start > end:
                raise ValueError("Range start must be less than or equal to range end.")
            if end - start > 999:
                raise ValueError("A single range may contain at most 1,000 ports.")
            ports.update(range(start, end + 1))
        else:
            if not part.isdigit():
                raise ValueError("Ports must be numbers.")
            ports.add(int(part))
    if not ports:
        raise ValueError("Enter at least one port.")
    if min(ports) < 1 or max(ports) > 65535:
        raise ValueError("Ports must be between 1 and 65535.")
    if len(ports) > 1000:
        raise ValueError("Please scan no more than 1,000 ports per run.")
    return sorted(ports)


def resolve_target(target):
    target = target.strip()
    if not target or len(target) > 253:
        raise ValueError("Enter a valid hostname or IP address.")
    # Accept literal IPs or DNS hostnames; do not accept URL schemes/paths.
    if any(ch in target for ch in "/\\ @"):
        raise ValueError("Enter only a hostname or IP address, not a URL.")
    try:
        ip = ipaddress.ip_address(target)
        if ip.version != 4:
            raise ValueError("This learning version currently supports IPv4 only.")
        return str(ip)
    except ValueError as ip_error:
        if "supports IPv4" in str(ip_error):
            raise
    if not re.fullmatch(r"(?=.{1,253}$)[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?", target):
        raise ValueError("Enter a valid hostname or IPv4 address.")
    try:
        return socket.gethostbyname(target)
    except socket.gaierror as exc:
        raise ValueError("The hostname could not be resolved.") from exc


def scan_one(host, port, timeout):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(timeout)
            if sock.connect_ex((host, port)) == 0:
                try:
                    service = socket.getservbyport(port, "tcp")
                except OSError:
                    service = "unknown"
                return {"port": port, "state": "open", "service": service}
    except OSError:
        pass
    return None


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/scan")
def scan():
    data = request.get_json(silent=True) or {}
    target_input = str(data.get("target", "127.0.0.1"))
    port_input = str(data.get("ports", "22,80,443,8000"))
    try:
        host = resolve_target(target_input)
        ports = parse_ports(port_input)
        timeout = float(data.get("timeout", 0.6))
        if not 0.1 <= timeout <= 3:
            raise ValueError("Timeout must be between 0.1 and 3 seconds.")
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400

    results = []
    with ThreadPoolExecutor(max_workers=min(100, len(ports))) as pool:
        futures = [pool.submit(scan_one, host, port, timeout) for port in ports]
        for future in as_completed(futures):
            item = future.result()
            if item:
                results.append(item)

    results.sort(key=lambda item: item["port"])
    return jsonify({
        "target": target_input,
        "resolved_ip": host,
        "scanned": len(ports),
        "open_count": len(results),
        "results": results,
        "scan_type": "TCP connect"
    })


if __name__ == "__main__":
    # Local-only by default. Do not expose this development server to the internet.
    app.run(host="127.0.0.1", port=5000, debug=False)
