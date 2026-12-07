# Sharing a theme

Anyone with Pathbeam Pro can make a theme. To share yours here:

1. **Make it.** In Pathbeam, open **Settings → Appearance → Custom** and set it up: colours, font, corners, spacing, the search window, a picture or MP4 video behind it (and behind quick actions and the folder menu, if you like), and how results look.
2. **Export it.** Choose **Export**. The file it saves has everything in it, pictures and videos included.
3. **Take a screenshot** of Pathbeam's search window with something typed in it, so people can see the theme in use. Crop it to the window, as a PNG.
4. **Add a folder** named after your theme, in lowercase with hyphens (`themes/midnight-garden`), holding exactly three files:
   - `theme.json`: the exported file, unchanged;
   - `screenshot.png`: your screenshot, at least 600×300 and under 2 MB;
   - `info.json`: your theme's name, your GitHub username, one sentence about it, and one or two styles from `minimal`, `retro`, `neon`, `nature`, `space`, `cozy`, `terminal` and `seasonal`:

     ```json
     {
       "name": "Midnight Garden",
       "author": "your-github-username",
       "description": "Deep green with gold accents, round corners and moonlit leaves.",
       "tags": ["nature", "cozy"]
     }
     ```

     Light or dark, and animated, are worked out from the theme itself.
5. **Open a pull request** with that folder, and tick the boxes in its description. Don't edit `README.md` or the pages in `categories`: they're made from the themes once yours is added.

You can do it all on GitHub's website: fork this repository, then **Add file → Upload files** in `themes`.

## What's checked

A check runs on every pull request. It makes sure the theme is one Pathbeam reads exactly as you made it:
- every value is one Pathbeam allows (text size 80–150%, window width 640–1400, border 0–6 in steps of 0.5, picture dimming 0–90 and blur 0–40);
- each picture is a PNG, JPEG, GIF or BMP under 10 MB, or an MP4 video under 12 MB, inside the file (the whole file under 64 MB);
- the screenshot and `info.json` are there.

If it finds a problem, it says which value to change. Export again from Pathbeam rather than editing `theme.json` by hand.

Then a person looks at every theme before it's added. Themes are turned down if their picture or video isn't yours to share, or isn't suitable for everyone: no nudity, violence, hate, or other people's logos and characters.

## Changing or removing your theme

Open a pull request that changes your theme's folder, or deletes it. Only its author's changes are accepted.

## Licence

By opening a pull request you agree to share your theme, its pictures, videos and screenshot under [CC BY 4.0](LICENSE.md), and you confirm they're yours or free to share that way.
