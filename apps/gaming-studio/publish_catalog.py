import json, hashlib, pathlib, datetime, struct, zlib
p = pathlib.Path("dist/Gaming-Studio-0.1.0.apk")
id = "com.acnesia.gamingstudio"
catalog = pathlib.Path("catalog.json")
data = json.loads(catalog.read_text(encoding="utf-8"))
today = datetime.datetime.now(datetime.timezone.utc)
entry = dict(id=id, name="Gaming Studio", developer="ACN Development", category="Jeux",
    tagline="Toute ta collection de jeux au même endroit",
    description="Bibliothèque personnelle, plateformes, progression, heures de jeu saisies manuellement, liste d'envies et statistiques. Version de test hors ligne, sans compte ni publicité.",
    version_name="0.1.0", version_code=1, min_sdk=24, size_bytes=p.stat().st_size,
    sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
    download_url="https://github.com/acnesia/acn-store/releases/download/com.acnesia.gamingstudio-v0.1.0/"+p.name,
    asset_name=p.name, icon_url="https://raw.githubusercontent.com/acnesia/acn-store/main/icons/"+id+".png",
    screenshots=[], changelog="Première version de test : bibliothèque, filtres par plateforme, suivi de progression, heures, envies et statistiques. APK debug ; mise à jour future avec une autre clé pouvant nécessiter une réinstallation.",
    featured=False, updated_at=today.date().isoformat())
data["apps"] = [a for a in data["apps"] if a["id"] != id] + [entry]
data["generated_at"] = today.isoformat()
catalog.write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
def chunk(kind, payload):
    return struct.pack(">I",len(payload))+kind+payload+struct.pack(">I",zlib.crc32(kind+payload)&0xffffffff)
rows=[]
for y in range(128):
    row=bytearray([0])
    for x in range(128):
        color=(16,21,34)
        if (26<=x<=102 and 41<=y<=83) or ((x-28)**2+(y-77)**2<19**2) or ((x-100)**2+(y-77)**2<19**2):
            color=(57,124,255)
        if (38<=x<=45 and 49<=y<=72) or (30<=x<=53 and 57<=y<=64) or (83<=x<=91 and 49<=y<=57) or (94<=x<=102 and 62<=y<=70):
            color=(245,247,255)
        row.extend(color)
    rows.append(row)
icon=pathlib.Path("icons")/(id+".png")
icon.parent.mkdir(exist_ok=True)
icon.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",128,128,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(b"".join(rows)))+chunk(b"IEND",b""))
