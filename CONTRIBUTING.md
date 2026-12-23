# Sharing a theme

Anyone can make a theme and share it here, and from Pathbeam 1.3.0 anyone can use one: themes no longer need Pathbeam Pro. To share yours:

1. **Make it.** In Pathbeam, open **Settings → Appearance → Custom**, then the **Theme editor**, and set it up: colours, font, corners, spacing, the search window, a picture or MP4 video behind it (and behind quick actions and the folder menu, if you like), and how results look. Making it with an AI assistant is fine too.
2. **Export it.** Back in Settings, choose **Export…** beside **My themes**. The file it saves has everything in it, pictures and videos included.
3. **Take a screenshot** of Pathbeam's search window with something typed in it, so people can see the theme in use. Crop it close, keeping everything the theme draws, such as a glow or a frame around the window, and save it as a PNG. It's public, so check what it shows first: see "Keep your files private" below.
4. **Add a folder** named after your theme, in lowercase with hyphens (`themes/midnight-garden`), holding these three files:
   - `theme.json`: the exported file, unchanged;
   - `screenshot.png`: your screenshot, at least 600×300 and under 2 MB;
   - `info.json`: your theme's name, your GitHub username, one sentence about it, and one to three styles from the list below:

     ```json
     {
       "name": "Midnight Garden",
       "author": "your-github-username",
       "description": "Deep green with gold accents, round corners and moonlit leaves.",
       "tags": ["nature", "cozy"]
     }
     ```

   A theme that moves, with a video or an effect, can add a fourth, `preview.webp`: a short recording of the search window, which the gallery shows in place of the screenshot. See "Moving previews" below.
5. **Open a pull request** with that folder and nothing else, and fill in its description. Leave the gallery's pages alone: they update by themselves once your theme is added.

You can do it all on GitHub's website: fork this repository, then **Add file → Upload files** in `themes`.

A check runs on your pull request. The first time you share a theme, it waits until a maintainer starts it.

## Styles

People browse the gallery by style. Choose the one to three that fit best:

| Style | For themes that are |
| --- | --- |
| `minimal` | plain and quiet |
| `elegant` | refined: fine lines, serif fonts, gold on black |
| `cozy` | warm and soft |
| `cute` | playful and sweet |
| `nature` | plants, water, weather, sky |
| `seasonal` | for a holiday or a time of year |
| `fantasy` | castles, magic, dragons, forges |
| `sci-fi` | futuristic: spaceships, cyberpunk, holograms |
| `space` | stars and planets |
| `gaming` | in the spirit of a game, without its art or logos |
| `retro` | from another decade |
| `neon` | bright glowing colours on dark |
| `terminal` | like a command line |
| `abstract` | shapes, patterns and gradients |

Light, dark and animated are worked out from the theme itself. Nothing fits? Choose the closest and say so in your pull request.

## Keep your files private

A screenshot or recording shows whatever search finds: file names, and folders with your Windows user name in them. Before you take one:

- Make a folder with a few empty files that share a made-up word, such as `Orion report.docx` and `Orion launch.mp4`, somewhere without your name in its path, such as `C:\Demo`. Then search for that word.
- Check the whole picture afterwards, including what's behind and around the window.

## Fonts

Font files are never shared here: a theme only names its font, and Pathbeam uses Windows' own font for anyone who doesn't have it.

- **A font that comes with Windows** (Segoe UI, Bahnschrift, Consolas, Courier New, Georgia and so on) needs nothing more. Cascadia Code, Cascadia Mono and Segoe UI Variable come with Windows 11 only; on Windows 10 the theme shows Segoe UI.
- **Any other font** must be free to download and use, such as one from [Google Fonts](https://fonts.google.com). Add a link to the page where people can get it, as `"fontLink"` in `info.json`:

  ```json
  "fontLink": "https://fonts.google.com/specimen/Fira+Code"
  ```

  Link to the font's page, not straight to a file. Fonts you paid for can't be used in shared themes, since others couldn't get them.

## Keep it small

Every theme, and every version of it, stays in this repository for good, and everyone who downloads a theme waits for all of it. Pathbeam accepts files up to the limits below, but smaller themes are quicker to review and to download, and easier to approve:

- **The whole theme under 5 MB.** The eight starting themes are 0.1 to 4.6 MB, videos included.
- **One background for all three windows.** Quick actions and the folder menu can use "Same as search window", which the file keeps only once. Three different videos make a theme three times the size.
- **Videos: 1280×720, a seamless loop of 5 to 20 seconds, no sound, under 4 MB.** Behind dimming and blur, 1080p looks the same as 720p, but costs more to download and more memory while it plays. Videos bigger than 1920×1080 aren't accepted here: they use much more memory and can stutter. Pathbeam never plays sound. To make one from a longer or bigger clip with [ffmpeg](https://ffmpeg.org):

  ```
  ffmpeg -i clip.mp4 -t 12 -vf "scale=-2:720,fps=30" -c:v libx264 -preset slow -crf 26 -an -movflags +faststart background.mp4
  ```

  A higher `-crf` gives a smaller file; 23 to 28 looks good behind dimming.
- **Pictures: a JPEG about 1920 pixels wide, usually under 1 MB.** Save photos as JPEG at about 85% quality; PNG is only worth it for flat colours and sharp edges.
- **Change your theme's picture or video only when it's worth it,** since each version stays in the repository's history.

The check notes anything over these sizes, without failing.

## Moving previews

For a theme with a video or an effect, a moving preview shows it off far better than a screenshot. Record Pathbeam's search window (Windows' Snipping Tool records video) for 5 to 10 seconds, or as long as your loop. If your effect answers typing or moving through results, do that in the recording. Then make an animated WebP 760 pixels wide, under 2 MB:

```
ffmpeg -i recording.mp4 -vf "fps=20,scale=760:-2" -c:v libwebp_anim -q:v 70 -loop 0 -an preview.webp
```

Crop the recording close first, keeping everything the theme draws around the window. If it's too big, lower `-q:v` or the frame rate. The check accepts up to 3 MB.

## Effects

A theme can carry code of its own: a glow drawn round the search window, and a background drawn under its rows (and under quick actions' and the folder menu's). Write it in Pathbeam's Theme editor, under **Border and glow → Glow style → Your own** or **Search window → Background effect**: it compiles as you type, and the code window lists everything an effect can use. An effect can answer what people do in search, such as typing or moving through results.

[Still Water](themes/still-water) is an example to read: its background shows the screen through water, and sends ripples from what you type, move to and click, bouncing off the window's edges.

Keep effects light: one that draws too slowly is turned off. A person reads every effect's code before a theme is added.

## What's checked

A check runs on every pull request. It makes sure the theme is one Pathbeam reads exactly as you made it:
- `"pathbeamTheme"`, the theme format Pathbeam wrote, is one Pathbeam has released (a theme in a newer format says on its page which Pathbeam it needs);
- every value is one Pathbeam allows (text size 80–150%, window width 640–1400, border 0–6 in steps of 0.5, picture dimming 0–90 and blur 0–40);
- each picture is a PNG, JPEG, GIF or BMP under 10 MB, or an MP4 video under 12 MB and no bigger than 1920×1080, inside the file (the whole file under 64 MB);
- the font comes with Windows, or `info.json` links to a free download, and there are no font files;
- the screenshot and `info.json` are there, and a `preview.webp` is an animated WebP at least 600 pixels wide and under 3 MB, for a theme with a video or an effect.

It also notes anything bigger than "Keep it small" suggests. Notes don't stop a theme being added.

If it finds a problem, it says which value to change. Export again from Pathbeam rather than editing `theme.json` by hand.

Then a person looks at every theme before it's added. Themes are turned down if their picture or video isn't yours to share, or isn't suitable for everyone: no nudity, violence, hate, or other people's logos and characters.

## Changing or removing your theme

Open a pull request that changes your theme's folder, or deletes it. Only its author's changes are accepted.

## Licence

By opening a pull request you agree to share your theme, its pictures, videos and screenshot under [CC BY 4.0](LICENSE.md), and you confirm they're yours or free to share that way.
