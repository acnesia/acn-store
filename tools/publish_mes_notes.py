import datetime
import hashlib
import json
import pathlib
import shutil

APP_ID = "com.acnesia.mesnotes.v2"
APP_NAME = "Mes Notes"
VERSION_NAME = "1.1.0"
VERSION_CODE = 1
MIN_SDK = 24
APK = pathlib.Path("staging/mes-notes/Mes-Notes-1.1.0.apk")
STAGED_ICON = pathlib.Path("staging/mes-notes/com.acnesia.mesnotes.png")
ICON = pathlib.Path("icons/com.acnesia.mesnotes.png")
CATALOG = pathlib.Path("catalog.json")

apk_bytes = APK.read_bytes()
shutil.copyfile(STAGED_ICON, ICON)
now = datetime.datetime.now(datetime.timezone.utc)
catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
entry = {
    "id": APP_ID,
    "name": APP_NAME,
    "developer": "ACN Development",
    "category": "Productivité",
    "tagline": "Tes idées, en solo ou à plusieurs",
    "description": (
        "Crée et organise tes notes dans un carnet moderne. "
        "Connecte-toi pour les partager en lecture seule ou en édition."
    ),
    "version_name": VERSION_NAME,
    "version_code": VERSION_CODE,
    "min_sdk": MIN_SDK,
    "size_bytes": len(apk_bytes),
    "sha256": hashlib.sha256(apk_bytes).hexdigest(),
    "download_url": (
        "https://github.com/acnesia/acn-store/releases/download/"
        "{}-v{}/{}".format(APP_ID, VERSION_NAME, APK.name)
    ),
    "asset_name": APK.name,
    "icon_url": (
        "https://raw.githubusercontent.com/acnesia/acn-store/main/"
        "icons/{}.png".format(APP_ID)
    ),
    "screenshots": [],
    "changelog": "Nouvelle interface, nouveau logo et partage avec rôles éditeur ou lecteur.",
    "featured": False,
    "updated_at": now.date().isoformat(),
}
for existing in catalog["apps"]:\n    if existing.get("id") == "com.acnesia.mesnotes":\n        existing["name"] = "Mes Notes (ancienne version)"\n        existing["tagline"] = "Notes locales de la version précédente"\ncatalog["apps"] = [app for app in catalog["apps"] if app.get("id") != APP_ID]
catalog["apps"].append(entry)
catalog["generated_at"] = now.isoformat()
CATALOG.write_text(
    json.dumps(catalog, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8",
)
