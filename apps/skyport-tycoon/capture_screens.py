import pathlib
import re
import subprocess
import time

PACKAGE = "com.acnesia.skyporttycoon"
APK = pathlib.Path("dist/Skyport-Tycoon-1.0.3.apk")
SCREENS = ["terminal", "routes", "fleet", "research"]


def adb(*args):
    return subprocess.check_output(["adb", *args])


adb("install", "-r", str(APK))
size = adb("shell", "wm", "size").decode("utf-8", errors="replace")
match = re.search(r"(\d+)x(\d+)", size)
if not match:
    raise RuntimeError(f"Impossible de lire la taille de l'écran Android : {size}")
width, height = map(int, match.groups())
tab_x = {"terminal": 0.10, "routes": 0.30, "fleet": 0.50, "research": 0.70}
tab_y = round(height * 0.93)
pathlib.Path("screenshots").mkdir(exist_ok=True)
for number, screen in enumerate(SCREENS, start=1):
    adb("shell", "am", "force-stop", PACKAGE)
    adb("shell", "am", "start", "-W", "-n", f"{PACKAGE}/.MainActivity")
    time.sleep(4)
    if screen != "terminal":
        adb("shell", "input", "tap", str(round(width * tab_x[screen])), str(tab_y))
        time.sleep(2)
    deadline = time.monotonic() + 30
    data = b""
    while time.monotonic() < deadline:
        time.sleep(1)
        data = adb("exec-out", "screencap", "-p")
        if data.startswith(b"\x89PNG") and len(data) > 35_000:
            break
    if not data.startswith(b"\x89PNG") or len(data) <= 35_000:
        raise RuntimeError(
            f"Écran {screen} vide ou incomplet : capture de {len(data)} octets"
        )
    path = pathlib.Path("screenshots") / f"com.acnesia.skyporttycoon_{number}.png"
    path.write_bytes(data)
