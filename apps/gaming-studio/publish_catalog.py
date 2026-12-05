import json, hashlib, pathlib, datetime
p=pathlib.Path("dist/Gaming-Studio-0.2.0.apk")
id="com.acnesia.gamingstudio"
catalog=pathlib.Path("catalog.json")
data=json.loads(catalog.read_text(encoding="utf-8"))
today=datetime.datetime.now(datetime.timezone.utc)
shots=sorted(pathlib.Path("screenshots").glob("com.acnesia.gamingstudio_v020_*.png"))
assert len(shots)==4
entry=dict(id=id,name="Gaming Studio",developer="ACN Development",category="Jeux",
    tagline="Ton univers gaming, toutes tes plateformes",
    description="Nouvelle interface moderne, catalogue local de 185 jeux, recherche Steam facultative, jaquettes en ligne, bibliothèque en grille ou liste, fiches détaillées, notes, progression, heures, liste d'envies, statistiques et export/import JSON. Sans compte ni publicité.",
    version_name="0.2.0",version_code=2,min_sdk=24,size_bytes=p.stat().st_size,
    sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
    download_url="https://github.com/acnesia/acn-store/releases/download/com.acnesia.gamingstudio-v0.2.0/"+p.name,
    asset_name=p.name,icon_url="https://raw.githubusercontent.com/acnesia/acn-store/main/icons/"+id+".png",
    screenshots=["https://raw.githubusercontent.com/acnesia/acn-store/main/"+str(x) for x in shots],
    changelog="Refonte complète : 185 jeux sélectionnables, recherche Steam, jaquettes, grille/liste, filtres, fiches, statistiques, sauvegardes JSON. APK de test : une différence de signature avec la version précédente peut nécessiter une réinstallation.",
    featured=False,updated_at=today.date().isoformat())
data["apps"]=[a for a in data["apps"] if a["id"]!=id]+[entry]
data["generated_at"]=today.isoformat()
catalog.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
