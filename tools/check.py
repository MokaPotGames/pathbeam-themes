"""Checks every theme in themes/ against what Pathbeam accepts, and optionally builds the downloads.

Pathbeam quietly brings out-of-range values into range when it imports a theme; this check refuses
them instead, so a theme looks in Pathbeam exactly as its author made it.

  python tools/check.py                    # check every theme
  python tools/check.py --build dist       # check, then write dist/<id>.pathbeam-theme.json
  python tools/check.py --commits A..B     # also refuse commits that name an AI assistant

Needs only Python 3.9 or later.
"""
import base64, binascii, json, os, re, struct, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES = os.path.join(ROOT, 'themes')

COLORS = ['background', 'backgroundBlend', 'text', 'secondaryText', 'accent', 'buttons', 'buttonText', 'selection', 'selectedText']
CORNERS = ['sharp', 'slight', 'standard', 'round', 'pill']
SPACING = ['compact', 'standard', 'roomy']
SHADOWS = ['soft', 'strong']
SELECTION = ['filled', 'outline', 'bar']
# Newer settings, all optional: a theme without them looks as it always did.
EXTRA_COLORS = ['match', 'folders', 'apps', 'files', 'caret', 'divider', 'scrollbar']
TRANSPARENCY = ['settings', 'blur', 'clear', 'solid']
POSITIONS = ['center', 'top', 'bottom']
SEARCH_BOXES = ['plain', 'boxed', 'underline']
ICON_STYLES = ['color', 'tinted', 'symbols']
OPEN_MOTIONS = ['standard', 'fade', 'slide', 'pop']
SELECTION_MOTIONS = ['instant', 'slide']
SPEEDS = ['fast', 'standard', 'slow']
ENLARGE_MOTIONS = ['smooth', 'snappy']
GROWS = ['right', 'center', 'left']
MAX_GLOW = 40
# A glow can be soft, fire, lightning or the theme's own effect: code that runs on the graphics
# card, which a reviewer reads before the theme is accepted.
GLOW_STYLES = ['soft', 'fire', 'lightning', 'custom']
GLOW_SPEED = (25, 300)
MAX_GLOW_SETTINGS = 16
GLOW_SETTING = re.compile(r'^[A-Za-z][A-Za-z0-9]{0,19}$')
MAX_EFFECT = 32 * 1024
# A frame round the search window: a picture cut into nine pieces, and a picture for its corners.
FRAME_FIELDS = {'picture', 'slice', 'width', 'outside', 'edges', 'ornament', 'ornamentSize', 'ornamentOutside', 'ornamentCorners', 'glow'}
FRAME_EDGES = ['stretch', 'repeat']
ORNAMENT_CORNERS = ['all', 'top', 'bottom', 'topleft']
GLOW_LAYERS = ['behind', 'front']
MAX_PROMPT = 4
MAX_PLACEHOLDER = 60
PICTURE_TYPES = {'image/png': b'\x89PNG', 'image/jpeg': b'\xff\xd8\xff', 'image/gif': b'GIF8', 'image/bmp': b'BM'}
MAX_PICTURE = 10 * 1024 * 1024
MAX_VIDEO = 12 * 1024 * 1024
MAX_FILE = 64 * 1024 * 1024
# The theme formats Pathbeam writes ("pathbeamTheme" in theme.json), each with the first Pathbeam
# version that reads it. Pathbeam refuses a format newer than it knows, saying to update, and
# keeps reading older ones. When Pathbeam's format changes, add it here: themes in it are then
# accepted, and their pages say which Pathbeam they need.
FORMATS = {1: '1.0.0'}
# Bigger videos cost Pathbeam noticeably more memory and processor time while they play, for no
# difference behind dimming and blur: a 4K video took three times the memory of a 720p one and
# stuttered. Pathbeam itself plays them; a shared theme can't have one.
MAX_VIDEO_SIZE = (1920, 1080)
# What a theme is asked to keep to, not refused for: every version of a theme stays in this
# repository's history, so big files make it slow for everyone to download. Going over one is
# a note in the check, never a failure.
SMALL_FILE = 5 * 1024 * 1024
SMALL_VIDEO = 4 * 1024 * 1024
SMALL_PICTURE = 1024 * 1024
SMALL_VIDEO_SIZE = (1280, 720)
SMALL_VIDEO_SECONDS = 30
MAX_PREVIEW = 3 * 1024 * 1024
SMALL_PREVIEW = 2 * 1024 * 1024
NOTES = []
# Quick actions and the folder menu can have pictures of their own, or the search window's.
OTHER_WINDOWS = ['quickActions', 'folderMenu']
SAME_AS_SEARCH = 'searchWindow'
# The styles a theme can be tagged with: tools/pages.py lists them in this order.
STYLES = ['minimal', 'retro', 'neon', 'nature', 'space', 'cozy', 'terminal', 'seasonal']
ID = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
COLOR = re.compile(r'^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$')
AI = re.compile(r'claude|anthropic|codex|openai|chatgpt|\bgpt-?[0-9]|copilot|gemini', re.I)
# Fonts aren't shared here: a theme names its font, and Pathbeam uses Windows' own font when it isn't
# installed. These come with every Windows 10 and 11 (as Pathbeam lists them); anything else needs a
# "fontLink" in info.json to where it can be downloaded free.
WINDOWS_FONTS = {f.lower() for f in [
    'Arial', 'Arial Black', 'Bahnschrift', 'Calibri', 'Cambria', 'Cambria Math', 'Candara', 'Comic Sans MS',
    'Consolas', 'Constantia', 'Corbel', 'Courier New', 'Ebrima', 'Franklin Gothic', 'Franklin Gothic Medium',
    'Gabriola', 'Gadugi', 'Georgia', 'Impact', 'Ink Free', 'Javanese Text', 'Leelawadee UI', 'Lucida Console',
    'Lucida Sans Unicode', 'Malgun Gothic', 'Microsoft Himalaya', 'Microsoft JhengHei', 'Microsoft JhengHei UI',
    'Microsoft New Tai Lue', 'Microsoft PhagsPa', 'Microsoft Sans Serif', 'Microsoft Tai Le', 'Microsoft YaHei',
    'Microsoft YaHei UI', 'Microsoft Yi Baiti', 'MingLiU-ExtB', 'PMingLiU-ExtB', 'MingLiU_HKSCS-ExtB',
    'Mongolian Baiti', 'MS Gothic', 'MS PGothic', 'MS UI Gothic', 'MV Boli', 'Myanmar Text', 'Nirmala UI',
    'Palatino Linotype', 'Segoe Print', 'Segoe Script', 'Segoe UI', 'Segoe UI Black', 'Segoe UI Light',
    'Segoe UI Semibold', 'Segoe UI Semilight', 'Segoe UI Emoji', 'Segoe UI Historic', 'SimSun', 'NSimSun',
    'SimSun-ExtB', 'Sitka', 'Sitka Banner', 'Sitka Display', 'Sitka Heading', 'Sitka Small', 'Sitka Subheading',
    'Sitka Text', 'Sylfaen', 'Tahoma', 'Times New Roman', 'Trebuchet MS', 'Verdana', 'Yu Gothic', 'Yu Gothic UI',
    'Global User Interface', 'Global Sans Serif', 'Global Serif', 'Global Monospace']}
# Windows 11 only; Windows 10 shows Segoe UI instead. A "fontLink" is allowed for the free ones.
WINDOWS_11_FONTS = {f.lower() for f in ['Cascadia Code', 'Cascadia Mono', 'Segoe UI Variable', 'Segoe UI Variable Display',
                                        'Segoe UI Variable Small', 'Segoe UI Variable Text']}
# Symbols, not letters: text in them can't be read.
ICON_FONTS = {f.lower() for f in ['Marlett', 'Webdings', 'Wingdings', 'Wingdings 2', 'Wingdings 3', 'Symbol', 'Segoe MDL2 Assets',
                                  'Segoe Fluent Icons', 'HoloLens MDL2 Assets', 'Segoe UI Symbol']}
FONT_FILE = re.compile(r'\.(ttf|otf|ttc|woff2?|fon|eot)$', re.I)
FONT_LINK = re.compile(r'^https://\S+$')
TRAILER = re.compile(r'^\s*co-authored-by:|generated (with|by)|\U0001F916', re.I | re.M)


def no_repeats(pairs):
    seen = set()
    for key, _ in pairs:
        if key in seen:
            raise ValueError(f'"{key}" is written twice')
        seen.add(key)
    return dict(pairs)


def read_json(path, problems):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f, object_pairs_hook=no_repeats)
    except (ValueError, UnicodeDecodeError) as e:
        where = os.path.relpath(path, ROOT).replace(os.sep, '/')
        problems.append(f'{where}: not valid JSON ({e})')
        return None


def number(problems, where, value, low, high, step=1):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        problems.append(f'{where} must be a number from {low} to {high}')
    elif not low <= value <= high:
        problems.append(f'{where} is {value}; it must be from {low} to {high}')
    elif abs(value / step - round(value / step)) > 1e-9:
        problems.append(f'{where} is {value}; it must be a multiple of {step}')


def optional_color(value):
    return isinstance(value, str) and (value == '' or COLOR.match(value) is not None)


def choice(problems, where, value, choices):
    if not isinstance(value, str) or value.lower() not in choices:
        problems.append(f'{where} must be one of {", ".join(choices)}')


def check_glow(problems, where, window):
    """The glow's style, speed and sliders, and the theme's own effect, which a reviewer reads."""
    style = window.get('glowStyle')
    if style is not None:
        choice(problems, f'{where}: searchWindow."glowStyle"', style, GLOW_STYLES)
    if 'glowSpeed' in window:
        number(problems, f'{where}: searchWindow."glowSpeed"', window['glowSpeed'], *GLOW_SPEED)
    settings = window.get('glowSettings')
    if settings is not None:
        if not isinstance(settings, dict) or len(settings) > MAX_GLOW_SETTINGS or any(not GLOW_SETTING.match(str(k)) for k in settings):
            problems.append(f'{where}: searchWindow."glowSettings" must name up to {MAX_GLOW_SETTINGS} sliders (letters and digits) with values from 0 to 100')
        else:
            for key, value in settings.items():
                number(problems, f'{where}: searchWindow.glowSettings."{key}"', value, 0, 100)
    effect = window.get('glowEffect')
    if effect is not None:
        if not isinstance(effect, str) or not effect.strip():
            problems.append(f'{where}: searchWindow."glowEffect" must be the effect\'s code')
        elif len(effect) > MAX_EFFECT:
            problems.append(f'{where}: searchWindow."glowEffect" is over 32 KB')
        elif 'Effect(' not in effect:
            problems.append(f'{where}: searchWindow."glowEffect" must have a float4 Effect(Edge e) function')
        else:
            if str(style).lower() != 'custom':
                NOTES.append(f'{where}: it has effect code, but "glowStyle" isn\'t "custom", so Pathbeam won\'t draw it')
            NOTES.append(f'{where}: it has an effect of its own ({len(effect.splitlines())} lines); a reviewer reads its code before it\'s accepted')


def check_background(problems, where, window, part='searchWindow'):
    """A window's own effect for its background, under its rows, which a reviewer reads."""
    settings = window.get('backgroundSettings')
    if settings is not None:
        if not isinstance(settings, dict) or len(settings) > MAX_GLOW_SETTINGS or any(not GLOW_SETTING.match(str(k)) for k in settings):
            problems.append(f'{where}: {part}."backgroundSettings" must name up to {MAX_GLOW_SETTINGS} sliders (letters and digits) with values from 0 to 100')
        else:
            for key, value in settings.items():
                number(problems, f'{where}: {part}.backgroundSettings."{key}"', value, 0, 100)
    effect = window.get('backgroundEffect')
    if effect is None or effect == '':
        return
    if not isinstance(effect, str) or not effect.strip():
        problems.append(f'{where}: {part}."backgroundEffect" must be the effect\'s code')
    elif len(effect) > MAX_EFFECT:
        problems.append(f'{where}: {part}."backgroundEffect" is over 32 KB')
    elif 'Effect(' not in effect:
        problems.append(f'{where}: {part}."backgroundEffect" must have a float4 Effect(Surface s) function')
    else:
        NOTES.append(f'{where}: {"it draws search" if part == "searchWindow" else f"its {part}"}\'s background with an effect of its own ({len(effect.splitlines())} lines); a reviewer reads its code before it\'s accepted')


def check_frame(problems, where, frame):
    """A frame round the search window: its pictures inside the file, and its sizes within Pathbeam's."""
    here = f'{where}: searchWindow.frame'
    if not isinstance(frame, dict):
        problems.append(f'{here} must be an object')
        return
    if set(frame) - FRAME_FIELDS:
        problems.append(f'{here} doesn\'t take "{", ".join(sorted(set(frame) - FRAME_FIELDS))}"')
    for key in ('picture', 'ornament'):
        if frame.get(key):
            check_still(problems, f'{here}."{key}"', frame[key])
    if 'slice' in frame:
        number(problems, f'{here}."slice"', frame['slice'], 1, 512)
    width = frame.get('width', 16)
    if 'width' in frame:
        number(problems, f'{here}."width"', width, 4, 96)
    if 'outside' in frame:
        number(problems, f'{here}."outside"', frame['outside'], 0, width if isinstance(width, (int, float)) and not isinstance(width, bool) else 96)
    if 'edges' in frame:
        choice(problems, f'{here}."edges"', frame['edges'], FRAME_EDGES)
    size = frame.get('ornamentSize', 64)
    if 'ornamentSize' in frame:
        number(problems, f'{here}."ornamentSize"', size, 16, 320)
    if 'ornamentOutside' in frame:
        most = min(160, size) if isinstance(size, (int, float)) and not isinstance(size, bool) else 160
        number(problems, f'{here}."ornamentOutside"', frame['ornamentOutside'], 0, most)
    if 'ornamentCorners' in frame:
        choice(problems, f'{here}."ornamentCorners"', frame['ornamentCorners'], ORNAMENT_CORNERS)
    if 'glow' in frame:
        choice(problems, f'{here}."glow"', frame['glow'], GLOW_LAYERS)


def check_still(problems, where, picture):
    """A still picture inside the file: PNG, JPEG, GIF or BMP, up to 10 MB."""
    match = re.match(r'^data:([a-z0-9/]+);base64,(.*)$', picture, re.S) if isinstance(picture, str) else None
    if not match:
        problems.append(f'{where} must be a picture inside the file (Pathbeam\'s Export does this)')
        return
    if match.group(1) not in PICTURE_TYPES:
        problems.append(f'{where} must be a PNG, JPEG, GIF or BMP picture; a frame doesn\'t play')
        return
    try:
        data = base64.b64decode(match.group(2), validate=True)
    except binascii.Error:
        problems.append(f'{where} isn\'t readable')
        return
    if not data.startswith(PICTURE_TYPES[match.group(1)]):
        problems.append(f'{where} isn\'t the type it says ({match.group(1)})')
    if len(data) > MAX_PICTURE:
        problems.append(f'{where} is over 10 MB')


def check_picture(problems, where, part, window, shared=False):
    """A window's picture: inside the file, a PNG, JPEG, GIF or BMP up to 10 MB, or an MP4 video up to 12 MB and 1920x1080."""
    number(problems, f'{where}: {part}."pictureDim"', window.get('pictureDim'), 0, 90)
    number(problems, f'{where}: {part}."pictureBlur"', window.get('pictureBlur'), 0, 40)
    picture = window.get('picture', '')
    if not isinstance(picture, str):
        problems.append(f'{where}: {part}."picture" must be text')
        return
    if not picture or (shared and picture == SAME_AS_SEARCH):
        return
    match = re.match(r'^data:([a-z0-9/]+);base64,(.*)$', picture, re.S)
    if not match:
        problems.append(f'{where}: {part}."picture" must be inside the file (Pathbeam\'s Export does this)')
        return
    kind = match.group(1)
    if kind not in PICTURE_TYPES and kind != 'video/mp4':
        problems.append(f'{where}: {part}\'s picture must be PNG, JPEG, GIF or BMP, or an MP4 video')
        return
    try:
        data = base64.b64decode(match.group(2), validate=True)
    except binascii.Error:
        problems.append(f'{where}: {part}\'s picture isn\'t readable')
        return
    if kind == 'video/mp4':
        if data[4:8] != b'ftyp':
            problems.append(f'{where}: {part}\'s video isn\'t an MP4')
        if len(data) > MAX_VIDEO:
            problems.append(f'{where}: {part}\'s video is over 12 MB')
        elif len(data) > SMALL_VIDEO:
            NOTES.append(f'{where}: {part}\'s video is {megabytes(len(data))}; under 4 MB is easier to approve (see "Keep it small")')
        width, height, seconds, sound = mp4_facts(data)
        if width * height > MAX_VIDEO_SIZE[0] * MAX_VIDEO_SIZE[1]:
            problems.append(f'{where}: {part}\'s video is {width}x{height}; shared themes take videos up to 1920x1080, and 1280x720 is best (see "Keep it small")')
        elif width * height > SMALL_VIDEO_SIZE[0] * SMALL_VIDEO_SIZE[1]:
            NOTES.append(f'{where}: {part}\'s video is {width}x{height}; 1280x720 looks the same behind dimming and blur, and is smaller')
        if seconds > SMALL_VIDEO_SECONDS:
            NOTES.append(f'{where}: {part}\'s video is {seconds:.0f} seconds; a loop of 5 to 20 seconds is plenty')
        if sound:
            NOTES.append(f'{where}: {part}\'s video has sound, which Pathbeam never plays; leaving it out makes the file smaller')
    else:
        if not data.startswith(PICTURE_TYPES[kind]):
            problems.append(f'{where}: {part}\'s picture isn\'t the type it says ({kind})')
        if len(data) > MAX_PICTURE:
            problems.append(f'{where}: {part}\'s picture is over 10 MB')
        elif len(data) > SMALL_PICTURE:
            NOTES.append(f'{where}: {part}\'s picture is {megabytes(len(data))}; a JPEG about 1920 pixels wide is usually under 1 MB')


def check_preview(path, here, problems):
    """An animated WebP of the search window, at least 600 pixels wide and under 3 MB."""
    with open(path, 'rb') as f:
        data = f.read(MAX_PREVIEW + 1)
    where = f'{here}/preview.webp'
    if len(data) < 30 or data[:4] != b'RIFF' or data[8:12] != b'WEBP':
        problems.append(f'{where} is not a WebP')
        return
    # VP8X: the extended header, which an animation has, with its flags and canvas size.
    if data[12:16] != b'VP8X' or not data[20] & 0x02:
        problems.append(f'{where} doesn\'t move; save it as an animated WebP, or leave it out and the screenshot is shown')
        return
    width = 1 + int.from_bytes(data[24:27], 'little')
    if width < 600:
        problems.append(f'{where} is {width} pixels wide; make it at least 600 (760 is what the gallery shows)')
    if len(data) > MAX_PREVIEW:
        problems.append(f'{where} is over 3 MB; see "Keep it small"')
    elif len(data) > SMALL_PREVIEW:
        NOTES.append(f'{where} is {megabytes(len(data))}; under 2 MB is easier to approve (see "Keep it small")')


def megabytes(size):
    return f'{size / 1024 / 1024:.1f} MB'


def mp4_facts(data):
    """An MP4's largest video track size, its length in seconds, and whether it has a sound track.
    Read from its moov box; anything unreadable counts as 0, so a broken file only skips the notes."""
    width = height = 0
    seconds = 0.0
    sound = False

    def boxes(start, end):
        while start + 8 <= end:
            size, name = struct.unpack('>I4s', data[start:start + 8])
            header = 8
            if size == 1 and start + 16 <= end:
                size = struct.unpack('>Q', data[start + 8:start + 16])[0]
                header = 16
            elif size == 0:
                size = end - start
            if size < header or start + size > end:
                return
            yield name, start + header, start + size
            start += size

    try:
        for name, body, end in boxes(0, len(data)):
            if name != b'moov':
                continue
            for inner, ibody, iend in boxes(body, end):
                if inner == b'mvhd':
                    version = data[ibody]
                    if version == 1:
                        scale, length = struct.unpack('>IQ', data[ibody + 20:ibody + 32])
                    else:
                        scale, length = struct.unpack('>II', data[ibody + 12:ibody + 20])
                    if scale:
                        seconds = length / scale
                elif inner == b'trak':
                    track = data[ibody:iend]
                    if b'smhd' in track:
                        sound = True
                    for t, tbody, tend in boxes(ibody, iend):
                        if t == b'tkhd':
                            w, h = struct.unpack('>II', data[tend - 8:tend])
                            if (w >> 16) * (h >> 16) > width * height:
                                width, height = w >> 16, h >> 16
    except (struct.error, IndexError):
        pass
    return width, height, seconds, sound


def check_font(here, theme_path, info, problems):
    """A font that doesn't come with Windows needs a link to a free download; font files are never shared."""
    try:
        with open(theme_path, encoding='utf-8') as f:
            family = json.load(f).get('font', {}).get('family')
    except (OSError, ValueError, AttributeError):
        return
    if not isinstance(family, str) or not family.strip():
        return
    name, key, link = family.strip(), family.strip().lower(), info.get('fontLink')
    if key in ICON_FONTS:
        problems.append(f'{here}/theme.json: {name} is a font of symbols, so text in it can\'t be read. Choose another font')
    elif link is not None:
        if not isinstance(link, str) or len(link) > 200 or not FONT_LINK.match(link):
            problems.append(f'{here}/info.json: "fontLink" must be an https:// link of up to 200 characters')
        elif re.search(r'\.(ttf|otf|ttc|woff2?|fon|eot|zip|7z|rar|exe|msi)([?#].*)?$', link, re.I):
            problems.append(f'{here}/info.json: "fontLink" must link to the font\'s page, not straight to a file')
        elif key in WINDOWS_FONTS:
            problems.append(f'{here}/info.json: {name} comes with Windows, so leave out "fontLink"')
    elif key not in WINDOWS_FONTS and key not in WINDOWS_11_FONTS:
        problems.append(f'{here}/info.json: {name} doesn\'t come with Windows. Add "fontLink": a link to the page where it can be '
                        'downloaded free. Fonts that aren\'t free to download can\'t be used in shared themes')


def check_theme(folder, problems):
    name = os.path.basename(folder)
    here = f'themes/{name}'
    if not ID.match(name):
        problems.append(f'{here}: the folder name must be lowercase letters, digits and hyphens')
    files = set(os.listdir(folder))
    for needed in ('theme.json', 'info.json', 'screenshot.png'):
        if needed not in files:
            problems.append(f'{here}: {needed} is missing')
    # README.md is the theme's page, which tools/pages.py writes. preview.webp is an animated theme's moving screenshot.
    extra = files - {'theme.json', 'info.json', 'screenshot.png', 'preview.webp', 'README.md'}
    if any(FONT_FILE.search(f) for f in extra):
        problems.append(f'{here}: font files can\'t be shared here. Link to where the font can be downloaded free, as "fontLink" in info.json')
    if extra:
        problems.append(f'{here}: only theme.json, info.json, screenshot.png and preview.webp belong here, not {", ".join(sorted(extra))}')
    if 'preview.webp' in files:
        check_preview(os.path.join(folder, 'preview.webp'), here, problems)

    info = None
    if 'info.json' in files and (info := read_json(os.path.join(folder, 'info.json'), problems)) is not None:
        for key, limit in (('name', 40), ('author', 39), ('description', 140)):
            value = info.get(key) if isinstance(info, dict) else None
            if not isinstance(value, str) or not value.strip():
                problems.append(f'{here}/info.json: "{key}" is missing')
            elif len(value) > limit:
                problems.append(f'{here}/info.json: "{key}" is longer than {limit} characters')
        tags = info.get('tags') if isinstance(info, dict) else None
        if not isinstance(tags, list) or not 1 <= len(tags) <= 2 or len(set(map(str, tags))) != len(tags) or any(t not in STYLES for t in tags):
            problems.append(f'{here}/info.json: "tags" must be one or two of {", ".join(STYLES)}')
        if isinstance(info, dict) and set(info) - {'name', 'author', 'description', 'tags', 'fontLink'}:
            problems.append(f'{here}/info.json: only "name", "author", "description", "tags" and "fontLink" belong here')
    if isinstance(info, dict) and 'theme.json' in files:
        check_font(here, os.path.join(folder, 'theme.json'), info, problems)

    if 'screenshot.png' in files:
        with open(os.path.join(folder, 'screenshot.png'), 'rb') as f:
            head = f.read(24)
        if head[:8] != b'\x89PNG\r\n\x1a\n':
            problems.append(f'{here}/screenshot.png is not a PNG')
        else:
            width, height = struct.unpack('>II', head[16:24])
            if width < 600 or height < 300:
                problems.append(f'{here}/screenshot.png is {width}x{height}; show the whole search window, at least 600x300')
        if os.path.getsize(os.path.join(folder, 'screenshot.png')) > 2 * 1024 * 1024:
            problems.append(f'{here}/screenshot.png is over 2 MB')

    if 'theme.json' not in files:
        return
    path = os.path.join(folder, 'theme.json')
    if os.path.getsize(path) > MAX_FILE:
        problems.append(f'{here}/theme.json is over 64 MB; Pathbeam won\'t read it')
        return
    if os.path.getsize(path) > SMALL_FILE:
        NOTES.append(f'{here}/theme.json is {megabytes(os.path.getsize(path))}; under 5 MB is easier to approve (see "Keep it small")')
    theme = read_json(path, problems)
    if theme is None:
        return
    where = f'{here}/theme.json'
    if not isinstance(theme, dict):
        problems.append(f'{where}: not a Pathbeam theme')
        return
    if type(theme.get('pathbeamTheme')) is not int or theme.get('pathbeamTheme') not in FORMATS:
        known = ' or '.join(str(f) for f in sorted(FORMATS))
        problems.append(f'{where}: "pathbeamTheme" must be {known} (export the theme from Pathbeam)')
    choice(problems, f'{where}: "shading"', theme.get('shading'), ['light', 'dark'])
    colors = theme.get('colors')
    if not isinstance(colors, dict):
        problems.append(f'{where}: "colors" is missing')
    else:
        for key in COLORS:
            if not isinstance(colors.get(key), str) or not COLOR.match(colors[key]):
                problems.append(f'{where}: colors."{key}" must be a colour such as #RRGGBB')
        for key in EXTRA_COLORS:
            if key in colors and not optional_color(colors[key]):
                problems.append(f'{where}: colors."{key}" must be a colour such as #RRGGBB, or "" to follow the theme')
        if set(colors) - set(COLORS) - set(EXTRA_COLORS):
            problems.append(f'{where}: Pathbeam doesn\'t know colors."{", ".join(sorted(set(colors) - set(COLORS) - set(EXTRA_COLORS)))}"')
    font = theme.get('font')
    if not isinstance(font, dict) or not isinstance(font.get('family'), str) or not font['family'].strip():
        problems.append(f'{where}: font."family" is missing')
    else:
        number(problems, f'{where}: font."size"', font.get('size'), 80, 150)
    choice(problems, f'{where}: "corners"', theme.get('corners'), CORNERS)
    choice(problems, f'{where}: "spacing"', theme.get('spacing'), SPACING)
    window = theme.get('searchWindow')
    if not isinstance(window, dict):
        problems.append(f'{where}: "searchWindow" is missing')
    else:
        number(problems, f'{where}: searchWindow."width"', window.get('width'), 640, 1400)
        if not isinstance(window.get('border'), str) or (window['border'] and not COLOR.match(window['border'])):
            problems.append(f'{where}: searchWindow."border" must be a colour such as #RRGGBB, or "" for the theme\'s own')
        number(problems, f'{where}: searchWindow."borderThickness"', window.get('borderThickness'), 0, 6, 0.5)
        choice(problems, f'{where}: searchWindow."shadow"', window.get('shadow'), SHADOWS)
        for key in ('borderEnd', 'glow'):
            if key in window and not optional_color(window[key]):
                problems.append(f'{where}: searchWindow."{key}" must be a colour such as #RRGGBB, or "" for the theme\'s own')
        for key in ('borderFlow', 'footer'):
            if key in window and not isinstance(window[key], bool):
                problems.append(f'{where}: searchWindow."{key}" must be true or false')
        if 'glowSize' in window:
            number(problems, f'{where}: searchWindow."glowSize"', window['glowSize'], 0, MAX_GLOW)
        check_glow(problems, where, window)
        check_background(problems, where, window)
        if 'frame' in window:
            check_frame(problems, where, window['frame'])
        if 'transparency' in window:
            choice(problems, f'{where}: searchWindow."transparency"', window['transparency'], TRANSPARENCY)
        if 'opacity' in window:
            number(problems, f'{where}: searchWindow."opacity"', window['opacity'], 0, 100)
        if 'position' in window:
            choice(problems, f'{where}: searchWindow."position"', window['position'], POSITIONS)
        check_picture(problems, where, 'searchWindow', window)
    box = theme.get('searchBox')
    if box is not None:
        if not isinstance(box, dict):
            problems.append(f'{where}: "searchBox" must be an object with "prompt", "placeholder" and "style"')
        else:
            for key, most in (('prompt', MAX_PROMPT), ('placeholder', MAX_PLACEHOLDER)):
                if key in box and (not isinstance(box[key], str) or len(box[key].strip()) > most or any(ord(c) < 32 for c in box[key])):
                    problems.append(f'{where}: searchBox."{key}" must be text on one line of up to {most} characters')
            if 'style' in box:
                choice(problems, f'{where}: searchBox."style"', box['style'], SEARCH_BOXES)
            if set(box) - {'prompt', 'placeholder', 'style'}:
                problems.append(f'{where}: "searchBox" has only "prompt", "placeholder" and "style"')
    motion = theme.get('motion')
    if motion is not None:
        if not isinstance(motion, dict):
            problems.append(f'{where}: "motion" must be an object with "open", "selection", "speed", "enlarge" and "grow"')
        else:
            for key, choices in (('open', OPEN_MOTIONS), ('selection', SELECTION_MOTIONS), ('speed', SPEEDS),
                                 ('enlarge', ENLARGE_MOTIONS), ('grow', GROWS)):
                if key in motion:
                    choice(problems, f'{where}: motion."{key}"', motion[key], choices)
            if set(motion) - {'open', 'selection', 'speed', 'enlarge', 'grow'}:
                problems.append(f'{where}: "motion" has only "open", "selection", "speed", "enlarge" and "grow"')
    for part in OTHER_WINDOWS:
        if part not in theme:
            continue
        if not isinstance(theme[part], dict):
            problems.append(f'{where}: "{part}" must be an object with "picture", "pictureDim" and "pictureBlur"')
        else:
            check_picture(problems, where, part, theme[part], shared=True)
            for flag in ('frame', 'sameAsSearch'):
                if flag in theme[part] and not isinstance(theme[part][flag], bool):
                    problems.append(f'{where}: {part}."{flag}" must be true or false')
            # Its own background effect, or search's ("sameAsSearch").
            check_background(problems, where, theme[part], part)
            if set(theme[part]) - {'picture', 'pictureDim', 'pictureBlur', 'frame', 'sameAsSearch', 'backgroundEffect', 'backgroundSettings'}:
                problems.append(f'{where}: "{part}" has only "picture", "pictureDim", "pictureBlur", "frame", "sameAsSearch", "backgroundEffect" and "backgroundSettings"')
    # Its name comes from info.json: the download is given it.
    if 'name' in theme and (not isinstance(theme['name'], str) or len(theme['name']) > 60):
        problems.append(f'{where}: "name" must be text of up to 60 characters')
    results = theme.get('results')
    if not isinstance(results, dict):
        problems.append(f'{where}: "results" is missing')
    else:
        for key in ('icons', 'paths'):
            if not isinstance(results.get(key), bool):
                problems.append(f'{where}: results."{key}" must be true or false')
        choice(problems, f'{where}: results."selection"', results.get('selection'), SELECTION)
        if 'iconStyle' in results:
            choice(problems, f'{where}: results."iconStyle"', results['iconStyle'], ICON_STYLES)
        rows = results.get('rows', 0)
        if isinstance(rows, bool) or not isinstance(rows, int) or not (rows == 0 or 3 <= rows <= 12):
            problems.append(f'{where}: results."rows" must be 0 (as many as fit) or from 3 to 12')
    known = {'name', 'pathbeamTheme', 'shading', 'colors', 'font', 'corners', 'spacing', 'searchWindow', 'searchBox', 'results', 'motion'} | set(OTHER_WINDOWS)
    if set(theme) - known:
        problems.append(f'{where}: Pathbeam doesn\'t know {", ".join(sorted(set(theme) - known))}')
    pictures = [theme.get(part, {}).get('picture') for part in ('searchWindow', *OTHER_WINDOWS) if isinstance(theme.get(part), dict)]
    # A video, or an effect of its own (round search, or behind any window), moves.
    effects = [theme.get('searchWindow', {}).get('glowEffect')] + [theme.get(part, {}).get('backgroundEffect') for part in ('searchWindow', *OTHER_WINDOWS) if isinstance(theme.get(part), dict)]
    moves = any(isinstance(p, str) and p.startswith('data:video/') for p in pictures) or any(isinstance(e, str) and e.strip() for e in effects)
    if 'preview.webp' in files and not moves:
        problems.append(f'{here}/preview.webp: only themes with a video or an effect of their own have a moving preview; screenshot.png shows this one')


def check_commits(span, problems):
    log = subprocess.run(['git', 'log', '--format=%H%x00%an <%ae>%x00%cn <%ce>%x00%B%x01', span],
                         cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
    if log.returncode != 0:
        problems.append(f'git log {span} failed: {log.stderr.strip()}')
        return
    for entry in filter(str.strip, log.stdout.split('\x01')):
        sha, author, committer, message = entry.strip('\n').split('\x00', 3)
        if AI.search(author) or AI.search(committer):
            problems.append(f'commit {sha[:7]}: its author or committer isn\'t a person')
        if AI.search(message) or TRAILER.search(message):
            problems.append(f'commit {sha[:7]}: its message names an AI assistant, or has a Co-Authored-By or "Generated with" line')


def main(args):
    problems = []
    folders = sorted(os.path.join(THEMES, n) for n in os.listdir(THEMES) if os.path.isdir(os.path.join(THEMES, n))) if os.path.isdir(THEMES) else []
    for folder in folders:
        check_theme(folder, problems)
    if '--commits' in args:
        check_commits(args[args.index('--commits') + 1], problems)
    for problem in problems:
        print(problem)
    # Notes don't fail the check; on GitHub they show on the pull request.
    for note in NOTES:
        print(f'::notice::{note}' if os.environ.get('GITHUB_ACTIONS') else f'note: {note}')
    if problems:
        print(f'{len(problems)} problem(s) in {len(folders)} theme(s)')
        return 1
    print(f'{len(folders)} theme(s) checked, no problems')
    if '--build' in args:
        out = os.path.join(ROOT, args[args.index('--build') + 1])
        os.makedirs(out, exist_ok=True)
        for folder in folders:
            # The download carries the theme's name first, so Pathbeam's My themes lists it by name.
            with open(os.path.join(folder, 'theme.json'), encoding='utf-8') as f:
                theme = json.load(f)
            with open(os.path.join(folder, 'info.json'), encoding='utf-8') as f:
                name = json.load(f)['name']
            theme = {'name': name, **{k: v for k, v in theme.items() if k != 'name'}}
            with open(os.path.join(out, os.path.basename(folder) + '.pathbeam-theme.json'), 'w', encoding='utf-8', newline='\n') as f:
                json.dump(theme, f, indent=2, ensure_ascii=False)
                f.write('\n')
        print(f'built {len(folders)} download(s) in {out}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
