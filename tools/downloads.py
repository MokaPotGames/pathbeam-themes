"""How many times each theme has been downloaded, most first: python tools/downloads.py

The counts come from the themes release. A theme's count starts again when an update to it is
merged, because GitHub counts each uploaded file separately.
"""
import json
import urllib.request

URL = 'https://api.github.com/repos/MokaPotGames/pathbeam-themes/releases/tags/themes'
SUFFIX = '.pathbeam-theme.json'

request = urllib.request.Request(URL, headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'pathbeam-themes-downloads'})
with urllib.request.urlopen(request, timeout=30) as response:
    assets = json.load(response)['assets']

rows = sorted(((a['download_count'], a['name'].removesuffix(SUFFIX), a['updated_at'][:10]) for a in assets if a['name'].endswith(SUFFIX)), reverse=True)
width = max((len(name) for _, name, _ in rows), default=5)
print(f'{"Theme":<{width}}  Downloads  Since')
for count, name, since in rows:
    print(f'{name:<{width}}  {count:>9}  {since}')
print(f'{"Total":<{width}}  {sum(count for count, _, _ in rows):>9}')
