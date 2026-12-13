#!/usr/bin/env python3
"""Build a Kodi repository from the add-ons in ./addons-src.

Usage:   python build_repo.py <github_user> <repo_name> [branch]
Example: python build_repo.py janedoe kodi-addons main

Creates/updates ./zips (addons.xml, addons.xml.md5 and one zip per add-on version).
Commit and push the whole folder to GitHub afterwards.
"""
import hashlib
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "addons-src")
OUT = os.path.join(HERE, "zips")

REPO_ID = "repository.suggestsearch"
REPO_VERSION = "1.0.0"   # bump this only if you change the repository add-on itself

REPO_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<addon id="%(id)s" name="Ethan's Repo" version="%(version)s" provider-name="@USER@">
  <requires>
    <import addon="xbmc.addon" version="12.0.0"/>
  </requires>
  <extension point="xbmc.addon.repository" name="Ethan's Repo">
    <dir>
      <info compressed="false">@BASE@/zips/addons.xml</info>
      <checksum>@BASE@/zips/addons.xml.md5</checksum>
      <datadir zip="true">@BASE@/zips/</datadir>
    </dir>
  </extension>
  <extension point="xbmc.addon.metadata">
    <summary lang="en_GB">Ethan's add-on repository</summary>
    <description lang="en_GB">Install this once to get Suggest Search and its updates on this device.</description>
    <platform>all</platform>
  </extension>
</addon>
"""


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    user, repo = sys.argv[1], sys.argv[2]
    branch = sys.argv[3] if len(sys.argv) > 3 else "main"
    base = "https://raw.githubusercontent.com/%s/%s/%s" % (user, repo, branch)

    # 1. (re)generate the repository add-on that points at this GitHub repo
    repo_dir = os.path.join(SRC, REPO_ID)
    os.makedirs(repo_dir, exist_ok=True)
    write(os.path.join(repo_dir, "addon.xml"),
          (REPO_XML % {"id": REPO_ID, "version": REPO_VERSION})
          .replace("@USER@", user).replace("@BASE@", base))

    # 2. zip every add-on and collect its addon.xml
    os.makedirs(OUT, exist_ok=True)
    entries = []
    for name in sorted(os.listdir(SRC)):
        folder = os.path.join(SRC, name)
        xml_path = os.path.join(folder, "addon.xml")
        if not os.path.isfile(xml_path):
            continue
        root = ET.parse(xml_path).getroot()
        addon_id, version = root.get("id"), root.get("version")
        if addon_id != name:
            sys.exit("Folder %s does not match add-on id %s" % (name, addon_id))
        dest_dir = os.path.join(OUT, addon_id)
        os.makedirs(dest_dir, exist_ok=True)
        zip_path = os.path.join(dest_dir, "%s-%s.zip" % (addon_id, version))
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
            for dirpath, dirnames, filenames in os.walk(folder):
                dirnames[:] = [d for d in dirnames if d != "__pycache__"]
                for fn in sorted(filenames):
                    if fn.endswith(".pyc"):
                        continue
                    full = os.path.join(dirpath, fn)
                    rel = os.path.relpath(full, SRC).replace(os.sep, "/")
                    z.write(full, rel)   # file entries only, top folder = add-on id
        with open(xml_path, encoding="utf-8") as f:
            entries.append(re.sub(r"<\?xml.*?\?>\s*", "", f.read()).strip())
        print("built %s %s" % (addon_id, version))

    # 3. addons.xml + checksum
    addons_xml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<addons>\n%s\n</addons>\n' % "\n".join(entries)
    write(os.path.join(OUT, "addons.xml"), addons_xml)
    md5 = hashlib.md5(addons_xml.encode("utf-8")).hexdigest()
    write(os.path.join(OUT, "addons.xml.md5"), md5)
    print("done. repository zip: zips/%s/%s-%s.zip" % (REPO_ID, REPO_ID, REPO_VERSION))


if __name__ == "__main__":
    main()
