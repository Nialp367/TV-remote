import os, json, shutil, socket, subprocess, urllib.request
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from wakeonlan import send_magic_packet

app = Flask(__name__, static_folder="app")
CORS(app)
CONFIG_FILE = "config.json"

DEFAULT_CONFIG = {
    "tv_mode": "auto",
    "tv_ip": "192.168.0.20",
    "tv_mac": "AA:BB:CC:DD:EE:FF",
    "light_names": ["Light 1", "Light 2", "Light 3", "Light 4", "Light 5", "Light 6"],
    "webhooks": {
        "all_on": "", "all_off": "",
        "light1_on": "", "light1_off": "",
        "light2_on": "", "light2_off": "",
        "light3_on": "", "light3_off": "",
        "light4_on": "", "light4_off": "",
        "light5_on": "", "light5_off": "",
        "light6_on": "", "light6_off": ""
    }
}

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            data = json.load(f)
            merged = {**DEFAULT_CONFIG, **data}
            merged["webhooks"] = {**DEFAULT_CONFIG["webhooks"], **data.get("webhooks", {})}
            return merged
    save_config(DEFAULT_CONFIG)
    return DEFAULT_CONFIG.copy()

def save_config(cfg):
    with open(CONFIG_FILE, "w") as f:
        json.dump(cfg, f, indent=2)

def has_cec():
    return shutil.which("cec-client") is not None

def run_cec(cmd: str) -> str:
    res = subprocess.run(["cec-client", "-s", "-d", "1"], input=cmd + "\n", text=True, capture_output=True)
    return res.stdout.strip()

def check_network_tv(ip: str) -> bool:
    for port in (8001, 8002, 8008, 8060, 3000, 55000):
        s = socket.socket()
        s.settimeout(0.3)
        ok = s.connect_ex((ip, port)) == 0
        s.close()
        if ok:
            return True
    return False

@app.route("/")
def root():
    return send_from_directory("app", "index.html")

@app.route("/config", methods=["GET", "POST"])
def config_route():
    cfg = load_config()
    if request.method == "POST":
        incoming = request.get_json(silent=True) or {}
        if "tv_ip" in incoming:
            cfg["tv_ip"] = incoming["tv_ip"]
        if "tv_mac" in incoming:
            cfg["tv_mac"] = incoming["tv_mac"]
        if "light_names" in incoming:
            cfg["light_names"] = incoming["light_names"]
        if "webhooks" in incoming:
            cfg["webhooks"].update(incoming["webhooks"])
        save_config(cfg)
        return jsonify({"status": "saved"})
    return jsonify(cfg)

@app.route("/tv/status")
def tv_status():
    cfg = load_config()
    use_cec = (cfg["tv_mode"] == "cec") or (cfg["tv_mode"] == "auto" and has_cec())
    if use_cec:
        return "ON" if "power status: on" in run_cec("pow 0").lower() else "OFF"
    return "ON" if check_network_tv(cfg["tv_ip"]) else "OFF"

@app.route("/tv/on")
def tv_on():
    cfg = load_config()
    use_cec = (cfg["tv_mode"] == "cec") or (cfg["tv_mode"] == "auto" and has_cec())
    if use_cec:
        run_cec("on 0")
        return "TV ON (HDMI-CEC)"
    send_magic_packet(cfg["tv_mac"])
    return "Wake-on-LAN sent"

@app.route("/tv/off")
def tv_off():
    cfg = load_config()
    use_cec = (cfg["tv_mode"] == "cec") or (cfg["tv_mode"] == "auto" and has_cec())
    if use_cec:
        run_cec("standby 0")
        return "TV OFF (HDMI-CEC)"
    return "Network Power Off requires TV API/IR"

@app.route("/lights/<action>")
def lights(action):
    cfg = load_config()
    url = cfg["webhooks"].get(action, "")
    if not url.startswith("http"):
        return f"Set '{action}' URL in Settings (⚙️)"
    urllib.request.urlopen(url, timeout=4)
    return f"Triggered {action}"

if __name__ == "__main__":
    load_config()
    app.run(host="0.0.0.0", port=5000)
