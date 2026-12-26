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

GET THE ANDROID APK WITHOUT PWABUILDER (PWABuilder 500 workaround)
Google's Bubblewrap builder runs on GitHub itself - nothing to install.
Before this works, upload these files to the repo (root folder):
  sw.js, twa-manifest.json, manifest.json (replaces old one), index.html (replaces old one)
  and create .github/workflows/build-apk.yml with the contents of build-apk.yml.
Then:
1. GitHub repo > Actions tab > "Build TV Guide APK" > Run workflow > wait for green tick.
2. Open that finished run > Artifacts > "tv-guide-apk" > download the zip.
3. Unzip it and copy app-release-signed.apk to your phone. Tap it to install
   (allow "Install unknown apps" for your browser/files app if asked).
4. Also download the "tv-guide-signing-key-keep-this" artifact and keep
   android.keystore safe: keeping it lets future APKs install as updates.
   If you lose it, uninstall the old app first, then install the new APK.
No APK needed at all for just one phone: step 7 above (Add to Home screen) works too.
Note: until an assetlinks.json matching this signing key is added to the site,
Android may show the browser address bar in the app - it still works.
