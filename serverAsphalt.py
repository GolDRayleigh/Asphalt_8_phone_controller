from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import threading
import time
import pydirectinput

pydirectinput.PAUSE = 0

STEER_THRESHOLD = 0.65  # Prevents micro-jitter steering
NITRO_THRESHOLD = 0.70   # High Z tilt -> Nitro ('space')
BRAKE_THRESHOLD = -0.5  # Low Z tilt -> Brake/Drift ('s')

# Adjust rest_coords to match how you hold the phone at neutral
rest_coords = [8.5, 0.0, 2.6]
deadzone = 0.6

# [max_x, max_y, max_z]
max_rot = [0.0, 4.0, 7.7]

latest_controls = {
    "x": 0.0,
    "y": 0.0,
    "z": 0.0,
}

held_keys = set()
controls_lock = threading.Lock()


def set_key(key, should_hold):
    try:
        if should_hold and key not in held_keys:
            pydirectinput.keyDown(key)
            held_keys.add(key)
        elif not should_hold and key in held_keys:
            pydirectinput.keyUp(key)
            held_keys.discard(key)
    except Exception:
        pass


def release_all_keys():
    for key in list(held_keys):
        try:
            pydirectinput.keyUp(key)
        except Exception:
            pass
    held_keys.clear()


def asphalt_controller_loop():
    while True:
        with controls_lock:
            y = latest_controls["y"]
            z = latest_controls["z"]

        # Y axis -> Left / Right steering (flip 'a' and 'd' if reversed)
        set_key("a", y < -STEER_THRESHOLD)
        set_key("d", y > STEER_THRESHOLD)

        # Z axis -> Higher Z = Nitro ('space'), Lower Z = Brake/Drift ('s')
        set_key("space", z > NITRO_THRESHOLD)
        set_key("s", z < BRAKE_THRESHOLD)

        time.sleep(0.02)


def apply_deadzone(value):
    if abs(value) < deadzone:
        return 0.0
    return value


def clamp(value, index):
    limit = max_rot[index]
    if limit == 0:
        return 0.0
    clamped = max(-limit, min(limit, value))
    return max(-1.0, min(1.0, clamped / limit))


class phoneHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            if self.path == "/game":
                html = Path(__file__).with_name("game.html").read_text(encoding="utf-8")
                self.send_response(200)
                self.send_header("Content-type", "text/html")
                self.end_headers()
                self.wfile.write(html.encode("utf-8"))
                return

            if self.path == "/controls":
                with controls_lock:
                    payload = json.dumps(latest_controls).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(payload)
                return

            html = Path(__file__).with_name("webpage.html").read_text(encoding="utf-8")
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(html.encode("utf-8"))
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    def do_POST(self):
        try:
            if self.path != "/message" and self.path != "/telemetry":
                self.send_response(404)
                self.end_headers()
                return

            length = int(self.headers.get("Content-Length", 0))
            post_data = self.rfile.read(length)
            data = json.loads(post_data.decode("utf-8"))

            if self.path == "/message":
                message = data["message"]
                print("\nMessage received from phone:")
                print(data)

            if self.path == "/telemetry":
                delx = apply_deadzone(data["x"] - rest_coords[0])
                dely = apply_deadzone(data["y"] - rest_coords[1])
                delz = apply_deadzone(data["z"] - rest_coords[2])

                norm_x = clamp(delx, 0)
                norm_y = clamp(dely, 1)
                norm_z = clamp(delz, 2)

                print(f"Y (Steer): {norm_y:.2f} | Z (Nitro/Brake): {norm_z:.2f}")

                with controls_lock:
                    latest_controls["x"] = norm_x
                    latest_controls["y"] = norm_y
                    latest_controls["z"] = norm_z

            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Message received!")
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass


threading.Thread(target=asphalt_controller_loop, daemon=True).start()
server = ThreadingHTTPServer(("0.0.0.0", 8000), phoneHandler)

try:
    server.serve_forever()
except KeyboardInterrupt:
    pass
finally:
    release_all_keys()
    server.server_close()