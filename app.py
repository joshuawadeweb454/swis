import struct
from flask import Flask, jsonify, render_template_string, request
import pymem

app = Flask(__name__)
pm = None
found_addresses = []

# Uses the HTML template (simplified with fetch API calls)
HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>PyMem Web UI</title>
    <style>
        body { background: #191c24; color: #fff; font-family: sans-serif; display: flex; flex-direction: column; align-items: center; padding: 40px; }
        .card { background: #242936; padding: 25px; border-radius: 10px; width: 420px; }
        input, button { width: 100%; padding: 10px; margin: 8px 0; border-radius: 5px; border: none; box-sizing: border-box; }
        input { background: #191c24; color: #fff; border: 1px solid #3a4254; }
        button { font-weight: bold; cursor: pointer; }
        .scan { background: #00d282; color: #191c24; }
        .write { background: #3b82f6; color: #fff; }
        #log { background: #191c24; padding: 10px; margin-top: 10px; font-family: monospace; color: #00d282; min-height: 50px; }
    </style>
</head>
<body>
    <h2>PyMem Web Scanner</h2>
    <div class="card">
        <input type="text" id="proc" placeholder="Process name (e.g., Tutorial-x86_64.exe)">
        <input type="number" id="val" placeholder="4-Byte Integer Value">
        <button class="scan" onclick="sendAction('/scan')">First / Next Scan</button>
        <button class="write" onclick="sendAction('/write')">Write New Value</button>
        <button onclick="sendAction('/reset')">Reset Scan</button>
        <div id="log">Ready.</div>
    </div>
    <script>
        async function sendAction(endpoint) {
            const proc = document.getElementById('proc').value;
            const val = document.getElementById('val').value;
            const res = await fetch(endpoint, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ process: proc, value: parseInt(val) })
            });
            const data = await res.json();
            document.getElementById('log').innerText = data.message;
        }
    </script>
</body>
</html>"""


@app.route("/")
def index():
    return render_template_string(HTML_PAGE)


@app.route("/scan", methods=["POST"])
def scan():
    global pm, found_addresses
    data = request.json
    try:
        if pm is None:
            pm = pymem.Pymem(data["process"])
        val = data["value"]
        target_bytes = struct.pack("<i", val)

        if found_addresses:
            found_addresses = [
                a for a in found_addresses if pm.read_int(a) == val
            ]
        else:
            for mbi in pymem.memory.virtual_query_ex(pm.process_handle):
                if mbi.State == 0x1000 and mbi.Protect == 0x04:
                    try:
                        chunk = pm.read_bytes(mbi.BaseAddress, mbi.RegionSize)
                        offset = 0
                        while True:
                            idx = chunk.find(target_bytes, offset)
                            if idx == -1:
                                break
                            found_addresses.append(mbi.BaseAddress + idx)
                            offset = idx + 4
                    except pymem.exception.MemoryReadError:
                        continue
        return jsonify({"message": f"Found {len(found_addresses)} addresses."})
    except Exception as e:
        return jsonify({"message": f"Error: {str(e)}"})


@app.route("/write", methods=["POST"])
def write():
    global pm, found_addresses
    data = request.json
    if not pm or not found_addresses:
        return jsonify({"message": "Run a scan first."})
    val = data["value"]
    count = 0
    for addr in found_addresses:
        try:
            pm.write_int(addr, val)
            count += 1
        except pymem.exception.MemoryWriteError:
            pass
    return jsonify({"message": f"Wrote {val} to {count} addresses."})


@app.route("/reset", methods=["POST"])
def reset():
    global pm, found_addresses
    pm = None
    found_addresses = []
    return jsonify({"message": "Scan reset."})


if __name__ == "__main__":
    app.run(port=5000)
project_folder/
├── app.py
├── templates/
│   └── index.html
└── static/
    └── app.js
