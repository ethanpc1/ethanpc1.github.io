# Ethan's Repo – Kodi repository

Live search suggestions whenever the Kodi on-screen keyboard opens.

## Install on a Kodi device
1. Download `zips/repository.suggestsearch/repository.suggestsearch-1.0.0.zip` from this repo
   (open the file on GitHub, then click the download button).
2. In Kodi: Add-ons → Install from zip file → pick that zip.
3. Add-ons → Install from repository → Ethan's Repo → Services/Program add-ons → Suggest Search.
4. Add your TMDB API key in the add-on's settings, then restart Kodi once.

Updates arrive automatically after that.

## Publishing a new version (maintainer)
1. Edit files in `addons-src/script.suggestsearch/` and raise `version` in its `addon.xml`.
2. Run `python build_repo.py <github_user> <repo_name> main`.
3. Commit and push everything (including the `zips` folder).
