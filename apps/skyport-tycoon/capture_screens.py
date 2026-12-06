import pathlib
import subprocess
import time

PACKAGE = "com.acnesia.skyporttycoon"
APK = pathlib.Path("dist/Skyport-Tycoon-1.0.1.apk")
SCREENS = ["terminal", "routes", "fleet", "research"]


def adb(*args):
    return subprocess.check_output(["adb", *args])


adb("install", "-r", str(APK))
pathlib.Path("screenshots").mkdir(exist_ok=True)
for number, screen in enumerate(SCREENS, start=1):
    adb("shell", "am", "force-stop", PACKAGE)
    adb("shell", "am", "start", "-W", "-n", f"{PACKAGE}/.MainActivity",
        "--es", "capture_screen", screen)
    time.sleep(2)
    data = adb("exec-out", "screencap", "-p")
    if not data.startswith(b"\x89PNG"):
        raise RuntimeError("Android n'a pas renvoyé une capture PNG valide")
    path = pathlib.Path("screenshots") / f"com.acnesia.skyporttycoon_{number}.png"
    path.write_bytes(data)
