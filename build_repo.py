#!/usr/bin/env python3
"""Build a Kodi repository (served from GitHub Pages) from the add-ons in ./addons-src.

Usage:   python build_repo.py <base_url> [provider_name]
Example: python build_repo.py https://ethanpc1.github.io ethanpc1

<base_url> is the public address of the site, with no trailing slash. If you later
move to a custom domain, run this again with the new address and bump REPO_VERSION.

Creates/updates ./zips, ./index.html and a root copy of the repository zip.
Commit and push the whole folder afterwards.
"""
import glob
import hashlib
import os
import re
import shutil
import sys
import zipfile
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "addons-src")
OUT = os.path.join(HERE, "zips")

REPO_ID = "repository.suggestsearch"
REPO_VERSION = "1.0.0"   # bump when you change the repository add-on (e.g. new base URL)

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

ROOT_INDEX = """<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 3.2 Final//EN">
<html>
 <head>
  <title>Index of /</title>
 </head>
 <body>
<h1>Index of /</h1>
<pre><a href="repo/">repo/</a>
<a href="%(zip)s">%(zip)s</a>
</pre>
</body></html>
"""

# the minimal one-link page that most Kodi GitHub repositories serve from /repo/
REPO_INDEX = '<a href="%(zip)s">%(zip)s</a>\n'


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    base = sys.argv[1].rstrip("/")
    user = sys.argv[2] if len(sys.argv) > 2 else "ethanpc1"

    # 1. (re)generate the repository add-on that points at this site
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
    write(os.path.join(OUT, "addons.xml.md5"), hashlib.md5(addons_xml.encode("utf-8")).hexdigest())

    # 4. browsable pages: a copy of the repository zip in the site root and in /repo/
    repo_zip = "%s-%s.zip" % (REPO_ID, REPO_VERSION)
    site_repo = os.path.join(HERE, "repo")
    os.makedirs(site_repo, exist_ok=True)
    for folder in (HERE, site_repo):
        for old in glob.glob(os.path.join(folder, REPO_ID + "-*.zip")):
            os.remove(old)
        shutil.copy(os.path.join(OUT, REPO_ID, repo_zip), os.path.join(folder, repo_zip))
    write(os.path.join(HERE, "index.html"), ROOT_INDEX % {"zip": repo_zip})
    write(os.path.join(site_repo, "index.html"), REPO_INDEX % {"zip": repo_zip})
    print("done. Kodi source addresses to try: %s/  or  %s/repo/" % (base, base))


if __name__ == "__main__":
    main()
