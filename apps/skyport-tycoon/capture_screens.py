import pathlib
import subprocess
import time

PACKAGE = "com.acnesia.skyporttycoon"
APK = pathlib.Path("dist/Skyport-Tycoon-1.0.3.apk")
SCREENS = ["terminal", "routes", "fleet", "research"]


def adb(*args):
    return subprocess.check_output(["adb", *args])


adb("install", "-r", str(APK))
pathlib.Path("screenshots").mkdir(exist_ok=True)
for number, screen in enumerate(SCREENS, start=1):
    adb("shell", "am", "force-stop", PACKAGE)
    adb(
        "shell", "am", "start", "-W", "-n", f"{PACKAGE}/.MainActivity",
        "--es", "capture_screen", screen,
    )
    time.sleep(12)
    deadline = time.monotonic() + 30
    data = b""
    while time.monotonic() < deadline:
        data = adb("exec-out", "screencap", "-p")
        if data.startswith(b"\x89PNG") and len(data) > 100_000:
            break
        time.sleep(1)
    if not data.startswith(b"\x89PNG") or len(data) <= 100_000:
        raise RuntimeError(
            f"Écran {screen} vide ou incomplet : capture de {len(data)} octets"
        )
    path = pathlib.Path("screenshots") / f"com.acnesia.skyporttycoon_{number}.png"
    path.write_bytes(data)
