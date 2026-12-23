# Smite 2 god builder

Builds for all 98 Smite 2 gods in every role they're played in, as a Linux app that keeps itself up to date.

![The app showing a build for Zeus](screenshot.jpg)

- Starter, relic and six items in buy order, with win rates from ranked Conquest at Obsidian rank and above
- Which ability to level first, second and last (an estimate, since no public leveling stats were found)
- Your match: pick the enemy team and the build changes to answer it, with the reason for each change
- What to buy now: type in your gold and it lists the items and components to buy
- Lane plan: how to play against one opponent, what to buy and which abilities to respect
- Damage calculator: whether your combo kills a god through their protections
- Draft: the strongest picks for your role against the enemy team, and who is worth banning
- My gods: your own pool, and a backup pick
- Patch: which gods win and get picked more or less since the last patch

Leveling, lane advice, win chances and damage are estimates. The page says so where they appear.

## Install

1. Download the `.AppImage` file from [Releases](https://github.com/mechplaysgames/smite2-god-builder/releases/latest).
2. Make it executable: `chmod +x Smite-2-god-builder-*.AppImage`
3. Open it. If it says FUSE is missing, start it with `--appimage-extract-and-run`.

For 64-bit Intel and AMD PCs. The app checks this repository for new builds and features when it starts and every four hours. It sends nothing about you or your games.

## Making an update

Fresh stats come once a week. To do it by hand:

```
python3 -I builder/tools/refresh.py builder . /tmp/work
```

That downloads the stats, rebuilds the page and writes the next update. For a change to the page itself, edit `builder/tools/page.html` first and set `VERSION` and `NOTES`. More in `builder/tools/README.md`.

Commit and push `update/`. Apps pick it up by themselves. Changes to `main.js`, `preload.js` or `update.js` need a new AppImage: raise the version in `package.json`, run `builder/linux/build.sh <work dir>` (it also downloads the fonts), and attach the file to a release.

## Credits

[Stats by smitebrain](https://smitebrain.com), CC BY 4.0. Relic prices from the [Smite 2 wiki](https://wiki.smite2.com). This is a fan project, not affiliated with Hi-Rez Studios. Game names, text and art belong to Hi-Rez Studios.
