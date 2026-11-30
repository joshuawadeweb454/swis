import struct
from flask import Flask, jsonify, render_template, request
import pymem

app = Flask(__name__)
pm = None
found_addresses = []


@app.route("/")
def index():
    return render_template("index.html")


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

        # Return up to the first 10 hex addresses to display in the UI
        preview = [hex(a) for a in found_addresses[:10]]
        return jsonify({
            "message": f"Found {len(found_addresses)} matching addresses.",
            "addresses": preview,
        })
    except Exception as e:
        return jsonify({"message": f"Error: {str(e)}", "addresses": []})


@app.route("/write", methods=["POST"])
def write():
    global pm, found_addresses
    data = request.json
    if not pm or not found_addresses:
        return jsonify({"message": "Run a scan first.", "addresses": []})
    val = data["value"]
    count = 0
    for addr in found_addresses:
        try:
            pm.write_int(addr, val)
            count += 1
        except pymem.exception.MemoryWriteError:
            pass
    return jsonify({
        "message": f"Wrote {val} to {count} addresses.",
        "addresses": [hex(a) for a in found_addresses[:10]],
    })


@app.route("/reset", methods=["POST"])
def reset():
    global pm, found_addresses
    pm = None
    found_addresses = []
    return jsonify({"message": "Scan reset.", "addresses": []})


if __name__ == "__main__":
    app.run(port=5000)
