Weekly refresh, or after a patch:
1. python3 -I tools/refresh.py <page dir> <repo dir> <work dir>
   Takes about 80 seconds, or 5 minutes when an item is new, so run it in the background. Before running it again, put back the repository's json files and update/ folder, or the list of changes comes out empty.
   It downloads the stats, rebuilds everything, prints what changed and puts the next app update in <repo dir>/update.
   VERSION=1.3.0 and NOTES="What's new" set the version and message by hand. Otherwise the version goes up by 0.0.1.
2. Act on any "needs a line in ..." message, then run it again:
   why.txt: one line on what an item is for. kits.txt: what a god's abilities do to others. order.txt: which ability to max first, second, third.
   Without a line the page still works: it uses the item's own description, no kit reasons, or the biggest gain in damage per second.
3. Test it, with CHROME set to a Chromium, and look at the screenshots: check.py <page dir> <screenshot dir> (about 90 seconds), check_draft.py <page dir>, and calc-check.py <page dir> <screenshot dir>.
4. Commit and push <repo dir>. The Linux app picks it up from main.
5. Update the web page with index.html and any changed gods.webp, items.webp, parts.webp, cards/ and ab/ files. It declares the capability sample with images.

What each file does (edit tools/page.html, never index.html):
- build.py picks each build and its buy order. compile.py adds item details and the dates. match.py makes the Your match rules, matchup reasons and ability order.
- art.py makes the icon sheets, cards.py the portraits, abil.py the ability icons. They only run when a god or item is added.
- versus.py makes versus.json (matchup records, enemy strength, patch changes) for the Draft, My gods and Patch tabs, which live in draft.html, draft.css and draft.js. check_draft.py tests them.
- gold.py writes what each item is built from and parts.webp, the component icons. lanes.py writes the lane plan data: who you can meet in each role, safer starters and the abilities to respect. Neither needs extra stats downloads.
- pack.py puts the page and its data together. linux/site.py and linux/publish.py turn it into an app update.
- The buy order counts which of two items sits first in recent inventories. Tested on builds it had not seen, it is right for 81% of pairs.
- calc.py makes calc.json for the damage calculator (calc.js, calc.css) from the same gods and items downloads. Run it before pack.py: python3 -I tools/calc.py <api dir> <page dir>
  calc-hits.txt: how often each part of an ability hits, with guesses marked. calc-items.txt: what item effects add. calc.py prints a "needs a line in" message when a patch changes the words either one depends on.
  calc-check.py <page dir> <screenshot dir> checks its math against sums worked out by hand and opens it for every build.
- order.txt is an estimate. No public leveling stats were found on 22 December 2026.

A change to main.js, preload.js or update.js needs a new AppImage: raise the version in linux/package.json, then bash linux/build.sh <work dir>. D approves each build.
