"""Move each manifest to its app's latest release."""
import hashlib, json, pathlib, urllib.request


def get(url):
    with urllib.request.urlopen(url, timeout=120) as r:
        return r.read(), r.geturl()


for path in sorted(pathlib.Path("bucket").glob("*.json")):
    text = path.read_text(encoding="utf-8")
    manifest = json.loads(text)
    repo = manifest["checkver"]["github"]
    latest = get(repo + "/releases/latest")[1].rsplit("/v", 1)[1]
    old = manifest["version"]
    if latest == old:
        continue
    auto = manifest["autoupdate"]["architecture"]["64bit"]
    now = manifest["architecture"]["64bit"]
    url = auto["url"].replace("$version", latest)
    digest = hashlib.sha256(get(url)[0]).hexdigest()
    for before, after in ((now["url"], url), (now["hash"], digest), (f'"version": "{old}"', f'"version": "{latest}"')):
        text = text.replace(before, after)
    if "extract_dir" in now:
        text = text.replace(f'"{now["extract_dir"]}"', f'"{auto["extract_dir"].replace("$version", latest)}"')
    json.loads(text)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(f"{path.stem}: {old} -> {latest}")
