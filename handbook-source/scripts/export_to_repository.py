"""Export the generated handbook beneath the portfolio's existing /handbook/ path."""
from pathlib import Path
import json
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
REPOSITORY = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT.parent
TARGET = REPOSITORY / 'handbook'
PREFIX = '/handbook'
DRIVE = {
    'common.pdf': '1AUNQmEGF4NQbFd6-GyEG29FvbwkdKp4r',
    'common.docx': '1K6FUQurpPNk4VLdVCcn4XrZOtUeZ1XnV',
    'construction.pdf': '1Ieh7OzoHvHQdrbTLqoRswN2HoDWYfVOU',
    'construction.docx': '1b7n1Vlb_sClKLaZoNB9tqmYuxFoLJF8R',
    'medical.pdf': '1aRSyYV6RCbt2KbToC9V0X1qPBK_X9HAR',
    'medical.docx': '1A-r996Nni31EieixTXyuw0uSD-DXIFOw',
}

def rewrite(text, suffix):
    for folder in ('assets', 'handbooks', 'ai', 'about', 'updates'):
        text = text.replace('/' + folder + '/', PREFIX + '/' + folder + '/')
    if suffix == '.html':
        text = text.replace('href="/"', 'href="/handbook/"')
        for name, file_id in DRIVE.items():
            path = f'/handbook/assets/downloads/{name}'
            text = text.replace('href="'+path+'"', 'href="https://drive.google.com/uc?export=download&amp;id='+file_id+'"')
    return text

assert (REPOSITORY / '.git').is_dir(), 'Pass the checked-out portfolio repository'
assert DIST.is_dir(), 'Build the standalone site before exporting'
for file in DIST.rglob('*'):
    if not file.is_file():
        continue
    relative = file.relative_to(DIST)
    if relative.parts[:2] == ('assets', 'figures') and file.suffix == '.png':
        continue
    if file.suffix in ('.pdf', '.docx'):
        continue
    if relative.as_posix() in ('robots.txt', '_headers', '404.html'):
        continue
    destination = TARGET / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    if file.suffix in ('.html', '.js', '.css', '.json', '.md', '.txt'):
        destination.write_text(rewrite(file.read_text(), file.suffix))
    else:
        shutil.copyfile(file, destination)

# Scope indexing headers to the handbook; the portfolio keeps its existing behavior.
config_path = REPOSITORY / 'vercel.json'
config = json.loads(config_path.read_text()) if config_path.exists() else {}
headers = config.setdefault('headers', [])
for source in ('/handbook/:path*', '/handbook-source/:path*'):
    found = next((row for row in headers if row.get('source') == source), None)
    if found is None:
        found = {'source': source, 'headers': []}
        headers.append(found)
    values = found['headers']
    existing = next((row for row in values if row.get('key', '').lower() == 'x-robots-tag'), None)
    if existing:
        existing['value'] = 'noindex, nofollow, noarchive'
    else:
        values.append({'key': 'X-Robots-Tag', 'value': 'noindex, nofollow, noarchive'})
config_path.write_text(json.dumps(config, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'exported_path': str(TARGET), 'base_path': PREFIX, 'html_pages': len(list(TARGET.rglob('*.html'))), 'download_links': 'existing Drive IDs preserved'}, ensure_ascii=False))
