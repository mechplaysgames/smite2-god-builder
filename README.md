# Smite 2 god builder

Builds for all 98 Smite 2 gods in every role they're played in, as a Linux app that keeps itself up to date.

![The app showing a build for Zeus](screenshot.jpg)

- Starter, relic and six items in buy order, with win rates from ranked Conquest at Obsidian rank and above
- Your match: pick the enemy team and the build changes to answer it, with the reason for each change
- Why each god struggles or does well in each matchup

## Install

1. Download the `.AppImage` file from [Releases](https://github.com/mechplaysgames/smite2-god-builder/releases/latest).
2. Make it executable: `chmod +x Smite-2-god-builder-*.AppImage`
3. Open it. If it says FUSE is missing, start it with `--appimage-extract-and-run`.

For 64-bit Intel and AMD PCs. The app checks this repository for new builds and features when it starts and every four hours. It sends nothing about you or your games.

## Making an update

Edit `builder/tools/page.html` or refresh the data (see `builder/tools/README.md`), then:

```
python3 builder/tools/pack.py builder
python3 builder/linux/site.py builder <fonts dir> /tmp/site 1.2.0 "What's new, in a few words"
python3 builder/linux/publish.py /tmp/site .
```

Commit and push `update/`. Apps pick it up by themselves. Changes to `main.js`, `preload.js` or `update.js` need a new AppImage: raise the version in `package.json`, run `builder/linux/build.sh <work dir>` (it also downloads the fonts), and attach the file to a release.

## Credits

[Stats by smitebrain](https://smitebrain.com), CC BY 4.0. Relic prices from the [Smite 2 wiki](https://wiki.smite2.com). This is a fan project, not affiliated with Hi-Rez Studios. Game names, text and art belong to Hi-Rez Studios.
