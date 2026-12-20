# Home Hub — Universal Smart TV & Lights Controller

IMPORTANT: The lights and the controller do not work; we are working on it.

Control your TV and smart lights from an Android `.apk` or mobile browser using **any** computer (Windows, macOS, Linux) or **Raspberry Pi (1, 2, 3, 4, or 5)** as the host server.

## Quick Start (Any PC, Laptop, or Raspberry Pi)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Nialp367/TV-remote.git
   cd home-hub
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   *(Optional — on Raspberry Pi 1/2/3/4/5, install HDMI-CEC support for direct HDMI TV power control:)*
   ```bash
   sudo apt install -y cec-utils
   ```

3. **Start the server:**
   ```bash
   python3 server.py
   ```
   On first launch, `server.py` automatically creates `config.json` where you can set your TV's IP/MAC address and smart light webhook URLs.

4. **Connect from your Phone / `.apk`:**
   - Open `http://<HOST_IP>:5000` in your phone's browser, or install the `.apk` and enter your host IP in the **⚙️ Settings** menu.
