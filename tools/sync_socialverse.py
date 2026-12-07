#!/usr/bin/env python3
"""Import the latest signed SocialVerse release into ACN Store's catalog."""
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parents[1]
APP_ID = "com.acnesia.socialverse"
REPOSITORY = "acnesia/socialverse-android"
OUTPUT = os.environ.get("GITHUB_OUTPUT")


def set_output(key, value):
    if OUTPUT:
        with open(OUTPUT, "a", encoding="utf-8") as handle:
            handle.write(f"{key}={value}\n")


def request(url, token=None):
    headers = {"User-Agent": "ACN-Store-SocialVerse-Sync/1.0"}
    if token:
        headers["Authorization"] = "Bearer " + token
        headers["Accept"] = "application/vnd.github+json"
    req = urllib.request.Request(url, headers=headers)
    return urllib.request.urlopen(req, timeout=60)


def main():
    token = os.environ.get("GH_TOKEN")
    api = "https://api.github.com/repos/" + REPOSITORY + "/releases/latest"
    try:
        with request(api, token) as response:
            release = json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            print("Aucune release SocialVerse stable pour le moment.")
            set_output("changed", "false")
            return 0
        raise

    assets = {asset["name"]: asset for asset in release.get("assets", [])}
    meta_asset = assets.get("socialverse-release.json")
    if not meta_asset:
        raise RuntimeError("La release n'inclut pas socialverse-release.json.")
    with request(meta_asset["browser_download_url"]) as response:
        metadata = json.load(response)

    if metadata.get("application_id") != APP_ID:
        raise RuntimeError("applicationId inattendu dans les métadonnées de release.")
    version_name = metadata["version_name"]
    version_code = int(metadata["version_code"])
    apk_name = metadata["apk_asset"]
    apk = assets.get(apk_name)
    checksum_name = apk_name + ".sha256"
    checksum_asset = assets.get(checksum_name)
    if not apk or not checksum_asset:
        raise RuntimeError("APK signé ou checksum manquant dans la release.")
    with request(checksum_asset["browser_download_url"]) as response:
        checksum_text = response.read().decode("utf-8").strip()
    sha256 = checksum_text.split()[0].lower()
    if len(sha256) != 64 or any(ch not in "0123456789abcdef" for ch in sha256):
        raise RuntimeError("Checksum SHA-256 invalide dans la release.")

    catalog_path = ROOT / "catalog.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    apps = catalog.setdefault("apps", [])
    matches = [item for item in apps if item.get("id") == APP_ID]
    if len(matches) > 1:
        raise RuntimeError("Plusieurs entrées SocialVerse existent déjà dans catalog.json.")
    current = matches[0] if matches else None
    if current and int(current.get("version_code", 0)) > version_code:
        print("La version distante est plus ancienne que celle du catalogue; aucune rétrogradation.")
        set_output("changed", "false")
        return 0
    if current and int(current.get("version_code", 0)) == version_code:
        if current.get("sha256") == sha256:
            print("Le catalogue contient déjà cette version.")
            set_output("changed", "false")
            return 0
        raise RuntimeError("Même versionCode mais APK différent : refus de remplacer la signature publiée.")

    screenshots = []
    icon = assets.get("socialverse-icon.png")
    if not icon:
        raise RuntimeError("La release ne contient pas l'icône attendue.")
    icon_url = None
    if icon:
        icon_path = ROOT / "icons" / (APP_ID + ".png")
        icon_path.parent.mkdir(parents=True, exist_ok=True)
        with request(icon["browser_download_url"]) as response:
            icon_path.write_bytes(response.read())
        icon_url = f"https://raw.githubusercontent.com/acnesia/acn-store/main/icons/{APP_ID}.png"

    screenshot_assets = sorted(
        (asset for asset in release.get("assets", []) if asset["name"].startswith("socialverse-screen-") and asset["name"].endswith(".png")),
        key=lambda asset: asset["name"],
    )
    if len(screenshot_assets) < 3:
        raise RuntimeError("Au moins trois captures d'écran sont requises pour la fiche Store.")
    for index, asset in enumerate(screenshot_assets, start=1):
        screenshot_path = ROOT / "screenshots" / f"{APP_ID}_{index}.png"
        screenshot_path.parent.mkdir(parents=True, exist_ok=True)
        with request(asset["browser_download_url"]) as response:
            screenshot_path.write_bytes(response.read())
        screenshots.append(f"https://raw.githubusercontent.com/acnesia/acn-store/main/screenshots/{APP_ID}_{index}.png")

    entry = {
        "id": APP_ID,
        "name": "SocialVerse",
        "developer": "ACN Development",
        "category": "Jeux",
        "tagline": "Un réseau social qui vit sans toi",
        "description": "Simulateur social hors ligne : crée des univers de 100 à 5 000 personnages, développe ton profil, observe les relations et les événements évoluer pendant ton absence. Gemma 4 E2B/E4B peut être téléchargé séparément pour générer des conversations sur l'appareil. Aucun abonnement, achat réel, publicité ou compte externe.",
        "version_name": version_name,
        "version_code": version_code,
        "min_sdk": int(metadata.get("min_sdk", 26)),
        "size_bytes": int(apk["size"]),
        "sha256": sha256,
        "download_url": apk["browser_download_url"],
        "asset_name": apk_name,
        "icon_url": icon_url,
        "screenshots": screenshots,
        "changelog": (release.get("body") or "").strip()[:4_000],
        "featured": False,
        "updated_at": (release.get("published_at") or datetime.now(timezone.utc).isoformat())[:10],
    }
    if current:
        apps[apps.index(current)] = entry
    else:
        apps.append(entry)
    catalog["generated_at"] = datetime.now(timezone.utc).isoformat()
    catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"SocialVerse {version_name} ajouté au catalogue. APK: {apk['size']} octets, SHA-256 {sha256}.")
    set_output("changed", "true")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"Échec de synchronisation SocialVerse : {error}", file=sys.stderr)
        raise
