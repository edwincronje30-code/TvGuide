SETUP (about 15 minutes, a computer is easiest)
1. Make a free account at github.com.
2. New repository, name it tvguide, choose Public.
3. Add file > Upload files: index.html, fetch.py, manifest.json. Commit.
4. Add file > Create new file. Name it exactly .github/workflows/update.yml
   and paste in the contents of update.yml. Commit.
5. Actions tab > Update TV guide > Run workflow. Wait for the green tick.
6. Settings > Pages > Deploy from a branch > main, / (root) > Save.
7. On your phone, open https://YOURNAME.github.io/tvguide/ in Chrome,
   tap the menu (three dots) > Add to Home screen.

Notes
- Public means anyone who finds the address can see it.
- Times show in your phone's time zone.
- Another UK region: change REGION in fetch.py.
