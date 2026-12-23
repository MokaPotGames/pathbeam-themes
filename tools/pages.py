"""Writes the repository's pages from the themes: README.md (the newest themes and the categories),
categories/<name>.md, and themes/<id>/README.md. Nobody edits these by hand: run this and commit
what it changes along with the theme. The workflow's check fails while they're out of date.

  python tools/pages.py

Needs only Python 3.9 or later, and git for the dates themes were added.
"""
import datetime, json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES = os.path.join(ROOT, 'themes')
REPO = 'https://github.com/MokaPotGames/pathbeam-themes'
DOWNLOAD = REPO + '/releases/download/themes/{}.pathbeam-theme.json'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import FORMATS, WINDOWS_11_FONTS  # noqa: E402
# The styles a theme can be tagged with (one or two, in info.json), in the order they're listed.
# "Animated" isn't chosen: a theme is in it when any of its pictures is a video.
STYLES = {
    'minimal': 'Minimal', 'retro': 'Retro', 'neon': 'Neon', 'nature': 'Nature', 'space': 'Space',
    'cozy': 'Cozy', 'terminal': 'Terminal', 'seasonal': 'Seasonal',
}
NEWEST = 6
COLUMNS = 3


def added(theme_id):
    """The date the theme's folder first appeared on main, or today for one not committed yet."""
    out = subprocess.run(['git', 'log', '--diff-filter=A', '--format=%as', '--reverse', '--', f'themes/{theme_id}/theme.json'],
                         cwd=ROOT, capture_output=True, text=True)
    dates = out.stdout.split()
    return dates[0] if out.returncode == 0 and dates else datetime.date.today().isoformat()


def animated(theme):
    pictures = [theme.get('searchWindow', {}).get('picture', '')]
    pictures += [theme.get(part, {}).get('picture', '') for part in ('quickActions', 'folderMenu')]
    return any(isinstance(p, str) and p.startswith('data:video/') for p in pictures)


def load():
    themes = []
    for theme_id in sorted(os.listdir(THEMES)):
        folder = os.path.join(THEMES, theme_id)
        if not os.path.isdir(folder):
            continue
        with open(os.path.join(folder, 'info.json'), encoding='utf-8') as f:
            info = json.load(f)
        with open(os.path.join(folder, 'theme.json'), encoding='utf-8') as f:
            theme = json.load(f)
        themes.append({
            'id': theme_id, 'name': info['name'], 'author': info['author'], 'description': info['description'],
            'tags': [t for t in info.get('tags', []) if t in STYLES] + (['animated'] if animated(theme) else []),
            'shading': theme.get('shading', 'light'), 'added': added(theme_id),
            # The font it names, and where to get it when it doesn't come with Windows.
            'font': (theme.get('font') or {}).get('family'), 'fontLink': info.get('fontLink'),
            # The Pathbeam its format needs.
            'format': theme.get('pathbeamTheme', 1),
            'size': os.path.getsize(os.path.join(folder, 'theme.json')),
            # An animated theme's moving screenshot, when it has one.
            'image': 'preview.webp' if os.path.exists(os.path.join(folder, 'preview.webp')) else 'screenshot.png',
        })
    # Newest first, then by name.
    themes.sort(key=lambda t: t['name'].lower())
    themes.sort(key=lambda t: t['added'], reverse=True)
    return themes


def size(length):
    """A download's size, as people read it: 0.4 MB, 2.9 MB."""
    return f'{max(length, 100 * 1024) / 1024 / 1024:.1f} MB'


def author_link(author):
    return f'[{author}](https://github.com/{author})' if re.fullmatch(r'[A-Za-z0-9-]{1,39}', author) and author != 'Pathbeam' else author


def grid(themes, up):
    """A table of thumbnails, COLUMNS to a row. up is the path from the page to the repository's root."""
    if not themes:
        return '_None yet._\n'
    rows = []
    for start in range(0, len(themes), COLUMNS):
        cells = []
        for t in themes[start:start + COLUMNS]:
            folder = f'{up}themes/{t["id"]}'
            cells.append(
                f'<td width="{100 // COLUMNS}%" valign="top">'
                f'<a href="{folder}"><img src="{folder}/{t["image"]}" width="100%" alt="{t["name"]}"></a><br>'
                f'<b><a href="{folder}">{t["name"]}</a></b><br>'
                f'<sub>by {t["author"]} · {t["shading"].capitalize()}{" · Animated" if "animated" in t["tags"] else ""}</sub><br>'
                f'<a href="{DOWNLOAD.format(t["id"])}">Download</a> <sub>{size(t["size"])}</sub></td>')
        cells += ['<td width="%d%%"></td>' % (100 // COLUMNS)] * (COLUMNS - len(cells))
        rows.append('<tr>\n' + '\n'.join(cells) + '\n</tr>')
    return '<table>\n' + '\n'.join(rows) + '\n</table>\n'


def categories(themes):
    """(file name, title, themes) for every category page."""
    pages = [('all', 'All themes', themes),
             ('dark', 'Dark themes', [t for t in themes if t['shading'] == 'dark']),
             ('light', 'Light themes', [t for t in themes if t['shading'] == 'light'])]
    for key, title in list(STYLES.items()) + [('animated', 'Animated')]:
        pages.append((key, f'{title} themes', [t for t in themes if key in t['tags']]))
    return pages


def browse(themes, up):
    pages = categories(themes)
    links = {name: f'[{title.replace(" themes", "")}]({up}categories/{name}.md) ({len(items)})' for name, title, items in pages}
    # Styles with no themes yet aren't listed (their pages are still there, saying so).
    filled = {name for name, _, items in pages if items}
    styles = ' · '.join(links[key] for key in list(STYLES) + ['animated'] if key in filled)
    return (f'**By style:** {styles}\n\n'
            f'**By shading:** {links["dark"]} · {links["light"]}\n\n'
            f'**[All {len(themes)} themes]({up}categories/all.md)**\n')


def readme(themes):
    return f'''<p align="center">
  <img src="images/banner.png" width="100%" alt="Pathbeam Themes">
</p>

Community themes for [Pathbeam](https://pathbeam.app), the search bar for Windows. Download one and import it, or share your own.

## Use a theme

1. Download a theme. It's one `.pathbeam-theme.json` file, pictures and videos included.
2. In Pathbeam, open **Settings → Appearance → Custom** and choose **Import…** beside **My themes**. Or put the file in the themes folder (**Open themes folder**).
3. Switch between your themes there, or type `> theme` in Pathbeam's search.

Every theme is free to use, make and share from Pathbeam 1.3.0. In earlier versions, using a custom theme needs [Pathbeam Pro](https://pathbeam.app/pro/). Pathbeam itself is at [MokaPotGames/Pathbeam](https://github.com/MokaPotGames/Pathbeam).

## Browse

{browse(themes, '')}
## Newest

{grid(themes[:NEWEST], '')}
## Share your theme

Make it in Pathbeam, export it, and open a pull request. [CONTRIBUTING.md](CONTRIBUTING.md) says how.

## License

Themes are shared under [CC BY 4.0](LICENSE.md): use, change and share them, crediting their author.

<sub>These pages are made from the themes by `tools/pages.py`; don't edit them by hand.</sub>
'''


def category_page(title, items, themes):
    return f'''# {title}

[← Pathbeam themes](../README.md)

{browse(themes, '../')}
{grid(items, '../')}'''


def theme_page(t):
    tags = ' · '.join(f'[{STYLES.get(tag, "Animated")}](../../categories/{tag}.md)' for tag in t['tags'])
    return f'''# {t["name"]}

[← Pathbeam themes](../../README.md)

{t["description"]}

<img src="{t["image"]}" width="760" alt="Pathbeam's search window in the {t["name"]} theme">

**[Download {t["name"]}]({DOWNLOAD.format(t["id"])})** ({size(t["size"])}), then in Pathbeam: **Settings → Appearance → Custom → My themes → Import…**.{needs_line(t)}{font_line(t)}

By {author_link(t["author"])} · [{t["shading"].capitalize()}](../../categories/{t["shading"]}.md){" · " + tags if tags else ""} · Added {t["added"]}
'''


def needs_line(t):
    """Which Pathbeam a theme needs, once there's more than one theme format: a newer Pathbeam
    reads every older format, so themes in the first one work everywhere and don't say."""
    if t['format'] == min(FORMATS):
        return ''
    return f'\n\nNeeds **Pathbeam {FORMATS[t["format"]]} or later**: older versions say to update when you import it.'


def font_line(t):
    if not t['font']:
        return ''
    if t['font'].lower() in WINDOWS_11_FONTS and not t['fontLink']:
        return f'\n\nFont: **{t["font"]}**, which comes with Windows 11 (Windows 10 shows Segoe UI).'
    if t['fontLink']:
        return f'\n\nFont: **{t["font"]}**, free from [its page]({t["fontLink"]}). Install it, then choose **Reload fonts** beside Pathbeam\'s font list.'
    return f'\n\nFont: **{t["font"]}**, which comes with Windows.'


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def main():
    themes = load()
    write(os.path.join(ROOT, 'README.md'), readme(themes))
    folder = os.path.join(ROOT, 'categories')
    shutil.rmtree(folder, ignore_errors=True)
    for name, title, items in categories(themes):
        write(os.path.join(folder, f'{name}.md'), category_page(title, items, themes))
    for t in themes:
        write(os.path.join(THEMES, t['id'], 'README.md'), theme_page(t))
    print(f'pages written for {len(themes)} theme(s)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
