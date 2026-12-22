Refresh the builds after a patch:
1. From https://api.smitebrain.com/v1 save items, gods, and for each role (solo jungle mid carry support)
   stats/god-details?rank=obsidian&window=30d&role=R as d_R.json and recent-builds?rank=obsidian&window=30d&role=R as rb_R.json.
2. python3 build.py <api dir> raw.json, then python3 compile.py <api dir> raw.json <page dir>.
3. Then match.py <api dir> <page dir> writes match.json (Your match panel and matchup reasons). A new god needs a line in kits.txt.
   If compile.py stops on a KeyError, add a line for that item to why.txt. Update the dates in page.html.
4. Art: art.py <api dir> <page dir> <cache dir> rebuilds gods.webp, items.webp and art.json (run it when an item or god is added); cards.py does the same for cards/.
5. pack.py <page dir> builds index.html from tools/page.html with the data inlined. Edit page.html, never index.html.
6. Republish index.html, gods.webp, items.webp and cards/ (the json files are only inputs). The page declares the capability sample with images, for reading scoreboards.
7. Linux app: raise the version in linux/package.json, then bash linux/build.sh <work dir> and copy the AppImage to downloads/.
