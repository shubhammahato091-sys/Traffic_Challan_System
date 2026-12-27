"""Traffic speed challan system. Run: python app.py  (standard library only)."""
import csv, io, json, threading, webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).parent
VEHICLES, CHALLANS = ROOT / "vehicles.csv", ROOT / "challan.csv"
V_FIELDS = ["Vehicle_No", "Owner", "Vehicle_Type"]
C_FIELDS = ["Vehicle_No", "Speed", "Speed_Limit", "Fine", "Signal_Jump", "Date"]
SPEED_FINE, SIGNAL_FINE, PORT = 1000, 500, 8001
LOCK = threading.Lock()

def read(path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def append(path, fields, row):
    text = path.read_bytes() if path.exists() else b""
    buf = io.StringIO()
    w = csv.DictWriter(buf, fields)
    if not text:
        w.writeheader()
    elif not text.endswith(b"\n"):
        buf.write("\r\n")  # last line has no line break
    w.writerow(row)
    with path.open("a", newline="", encoding="utf-8") as f:
        f.write(buf.getvalue())

def clean(number):
    return str(number).replace(" ", "").upper()

def add_challan(d):
    number = clean(d["vehicle"])
    owner = next((v for v in read(VEHICLES) if clean(v["Vehicle_No"]) == number), None)
    if not owner:
        raise ValueError("Vehicle not registered. Add it first.")
    speed, limit = int(d["speed"]), int(d["limit"])
    if not (0 <= speed <= 400 and 0 < limit <= 200):
        raise ValueError("Enter a speed of 0 to 400 and a limit of 1 to 200.")
    signal = d.get("signal") is True
    fine = (SPEED_FINE if speed > limit else 0) + (SIGNAL_FINE if signal else 0)
    if not fine:
        raise ValueError("No violation, so no challan was saved.")
    row = dict(zip(C_FIELDS, [number, speed, limit, fine, "yes" if signal else "no",
                              datetime.now().strftime("%d-%m-%Y")]))
    append(CHALLANS, C_FIELDS, row)
    return {**row, "Owner": owner["Owner"]}

def add_vehicle(d):
    values = [clean(d["vehicle"]), str(d["owner"]).strip(), str(d["type"])]
    if not (values[0].isalnum() and 6 <= len(values[0]) <= 12):
        raise ValueError("Vehicle number must be 6 to 12 letters and digits.")
    if not values[1] or values[1][0] in "=+-@":
        raise ValueError("Enter the owner's name.")
    if any(clean(v["Vehicle_No"]) == values[0] for v in read(VEHICLES)):
        raise ValueError("This vehicle is already registered.")
    append(VEHICLES, V_FIELDS, dict(zip(V_FIELDS, values)))
    return {"ok": True}

class Handler(BaseHTTPRequestHandler):
    def reply(self, body, code=200, kind="application/json"):
        if kind == "application/json":
            body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self.reply((ROOT / "index.html").read_bytes(), kind="text/html; charset=utf-8")
        elif self.path == "/api/data":
            self.reply({"vehicles": read(VEHICLES), "challans": read(CHALLANS)})
        else:
            self.reply({"error": "Not found"}, 404)

    def do_POST(self):
        action = {"/api/challan": add_challan, "/api/vehicle": add_vehicle}.get(self.path)
        if not action or self.headers.get("Content-Type") != "application/json":
            return self.reply({"error": "Not allowed"}, 403)
        try:
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            with LOCK:
                self.reply(action(data))
        except PermissionError:
            self.reply({"error": "Close the CSV file in Excel and try again."}, 500)
        except (KeyError, ValueError, TypeError) as e:
            self.reply({"error": str(e)}, 400)

if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Open http://localhost:{PORT}  (Ctrl+C to stop)")
    webbrowser.open(f"http://localhost:{PORT}")
    server.serve_forever()