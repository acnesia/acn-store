import datetime
import hashlib
import json
import pathlib

app_id = "com.acnesia.skyporttycoon"
apk = pathlib.Path("dist/Skyport-Tycoon-1.0.0.apk")
icon = pathlib.Path("icons") / f"{app_id}.png"
catalog_path = pathlib.Path("catalog.json")
catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
shots = sorted(pathlib.Path("screenshots").glob(f"{app_id}_*.png"))
if len(shots) != 4:
    raise SystemExit("Quatre captures d'écran sont nécessaires avant publication.")
if not icon.is_file() or not apk.is_file():
    raise SystemExit("APK ou icône introuvable ; le catalogue reste inchangé.")

today = datetime.datetime.now(datetime.timezone.utc)
entry = {
    "id": app_id,
    "name": "Skyport Tycoon",
    "developer": "ACN Development",
    "category": "Jeux",
    "tagline": "Bâtis ton aéroport. Relie le monde.",
    "description": "Développez un aéroport international : agrandissez le terminal, ouvrez de nouvelles portes, achetez des avions et créez des lignes aériennes vers les grandes villes du monde. Améliorez les services, faites grandir votre réputation et suivez la progression de votre compagnie. Revenus hors ligne jusqu’à 8 heures. Sauvegarde locale, sans compte, sans publicité et sans connexion Internet.",
    "version_name": "1.0.0",
    "version_code": 1,
    "min_sdk": 24,
    "size_bytes": apk.stat().st_size,
    "sha256": hashlib.sha256(apk.read_bytes()).hexdigest(),
    "download_url": f"https://github.com/acnesia/acn-store/releases/download/{app_id}-v1.0.0/{apk.name}",
    "asset_name": apk.name,
    "icon_url": f"https://raw.githubusercontent.com/acnesia/acn-store/main/icons/{app_id}.png",
    "screenshots": [f"https://raw.githubusercontent.com/acnesia/acn-store/main/{shot.as_posix()}" for shot in shots],
    "changelog": "Première version : gestion du terminal et de ses services, neuf destinations internationales, flotte d’A320neo, améliorations de recherche, contrats, revenus passifs et sauvegarde locale.",
    "featured": False,
    "updated_at": today.date().isoformat(),
}
catalog["apps"] = [app for app in catalog["apps"] if app.get("id") != app_id] + [entry]
catalog["generated_at"] = today.isoformat()
catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
