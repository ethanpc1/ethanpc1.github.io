# Ethan's Repo – Kodi repository

Live search suggestions whenever the Kodi on-screen keyboard opens.

Site: https://ethanpc1.github.io/

## Install on a Kodi device
1. Settings → File manager → Add source → enter `https://ethanpc1.github.io/repo/` (or `https://ethanpc1.github.io/`) → name it `ethan`.
2. Add-ons → Install from zip file → ethan → `repository.suggestsearch-1.0.0.zip`.
3. Add-ons → Install from repository → Ethan's Repo → Program add-ons / Services → Suggest Search.
4. Add your TMDB API key in the add-on's settings, then restart Kodi once.

## Publishing a new version
1. Edit `addons-src/script.suggestsearch/` and raise `version` in its `addon.xml`.
2. Run `python build_repo.py https://ethanpc1.github.io ethanpc1`.
3. Commit and push everything.
