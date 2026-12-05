import pathlib, subprocess, time, xml.etree.ElementTree as ET, re
def adb(*args):
    return subprocess.check_output(["adb",*args])
def ui():
    adb("shell","uiautomator","dump","/sdcard/gaming.xml")
    return ET.fromstring(adb("shell","cat","/sdcard/gaming.xml"))
def tap(label):
    for node in ui().iter("node"):
        if node.attrib.get("text")==label:
            x1,y1,x2,y2=map(int,re.findall(r"\d+",node.attrib["bounds"]))
            adb("shell","input","tap",str((x1+x2)//2),str((y1+y2)//2))
            time.sleep(1)
            return
    raise RuntimeError("Missing UI label: "+label)
def screenshot(index, expected):
    tree=ui()
    if not any(expected in n.attrib.get("text","") for n in tree.iter("node")):
        raise RuntimeError("Expected screen not visible: "+expected)
    data=adb("exec-out","screencap","-p")
    assert data.startswith(b"\x89PNG")
    p=pathlib.Path("screenshots")/f"com.acnesia.gamingstudio_{index}.png"
    p.parent.mkdir(exist_ok=True)
    p.write_bytes(data)
adb("install","-r","/tmp/gaming-studio/Gaming-Studio-0.1.0.apk")
adb("shell","am","start","-W","-n","com.acnesia.gamingstudio/.MainActivity")
time.sleep(3)
screenshot(1,"Aucun jeu")
tap("Envies")
screenshot(2,"Aucun jeu")
tap("Stats")
screenshot(3,"Jeux possédés")
