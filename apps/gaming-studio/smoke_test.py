import subprocess, json, time, pathlib, urllib.request, websocket, os
def adb(*args):
    return subprocess.check_output(["adb", *args])
apk="dist/Gaming-Studio-0.2.0.apk"
adb("install","-r",apk)
adb("shell","am","start","-W","-n","com.acnesia.gamingstudio/.MainActivity","--ez","smoke_test","true")
time.sleep(3)
pid=adb("shell","pidof","com.acnesia.gamingstudio").decode().strip()
adb("forward","tcp:9222","localabstract:webview_devtools_remote_"+pid)
for i in range(20):
    try:
        pages=json.load(urllib.request.urlopen("http://127.0.0.1:9222/json",timeout=3))
        page=next(p for p in pages if "android_asset/index.html" in p.get("url",""))
        break
    except Exception:
        time.sleep(1)
else:
    raise RuntimeError("WebView not loaded")
ws=websocket.create_connection(page["webSocketDebuggerUrl"],timeout=10,suppress_origin=True)
counter=0
def evaluate(expression):
    global counter
    counter+=1
    ws.send(json.dumps({"id":counter,"method":"Runtime.evaluate","params":{"expression":expression,"returnByValue":True}}))
    while True:
        r=json.loads(ws.recv())
        if r.get("id")==counter:
            break
    if r.get("error") or r.get("result",{}).get("exceptionDetails"):
        raise RuntimeError(r)
    return r["result"]["result"].get("value")
assert evaluate("typeof Studio === 'object' && CATALOG.length === 185 && document.body.innerText.includes('Ready to')"), "Home / catalog failed"
evaluate("go('discover'); document.getElementById('query').value='Elden Ring'; document.getElementById('query').dispatchEvent(new Event('input'));")
assert evaluate("matches.length === 1 && matches[0].title==='Elden Ring'"), "Search failed"
evaluate("document.querySelector('[data-pick]').click(); document.getElementById('gameplatform').value='PS5'; document.getElementById('gamestatus').value='En cours'; document.getElementById('hours').value='12'; document.getElementById('progress').value='40'; document.getElementById('editform').requestSubmit()")
assert evaluate("games.length===1 && games[0].platform==='PS5' && games[0].hours===12 && games[0].progress===40"), "Add failed"
assert evaluate("JSON.parse(Studio.load())[0].title==='Elden Ring'"), "Persistence failed"
evaluate("go('discover'); edit(null,CATALOG.find(x=>x.title==='Cyberpunk 2077')); document.getElementById('gamestatus').value='À acheter'; document.getElementById('editform').requestSubmit()")
assert evaluate("games.length===2 && stats().wishes.length===1"), "Wishlist failed"
evaluate("go('collection'); edit(null,CATALOG.find(x=>x.title==='Red Dead Redemption 2')); document.getElementById('gamestatus').value='Terminé'; document.getElementById('hours').value='60'; document.getElementById('editform').requestSubmit()")
assert evaluate("stats().finished===1 && stats().total===72"), "Stats failed"
for index,tab in enumerate(["home","discover","collection","stats"],1):
    evaluate("go("+json.dumps(tab)+")")
    time.sleep(3)
    p=pathlib.Path("screenshots")/f"com.acnesia.gamingstudio_v020_{index}.png"
    p.parent.mkdir(exist_ok=True)
    p.write_bytes(adb("exec-out","screencap","-p"))
    assert p.read_bytes().startswith(b"\x89PNG")
ws.close()
print("PASS: launch, catalog, search, platform, add, wishlist, statistics, persistence; real screenshots saved")
