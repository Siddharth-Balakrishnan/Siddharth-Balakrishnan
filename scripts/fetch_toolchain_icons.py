"""Fetch a pinned snapshot of Devicon brand SVGs for the README."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen
import base64, json, xml.etree.ElementTree as ET

SHA = '32fe1d3b3f36ad11f90ab94f7db59738139c2bf6'
NAMES = 'java spring python fastapi postgresql oracle ollama linux docker nginx githubactions gitlab prometheus grafana unity blender threejs flutter'.split()
OUT = Path(__file__).resolve().parents[1] / 'assets' / 'logos'
OUT.mkdir(parents=True, exist_ok=True)

def fetch(name):
    url = f'https://api.github.com/repos/devicons/devicon/contents/icons/{name}/{name}-original.svg?ref={SHA}'
    req = Request(url, headers={'User-Agent': 'developer-console-profile', 'Accept': 'application/vnd.github+json'})
    with urlopen(req, timeout=15) as response:
        data = json.load(response)
    raw = base64.b64decode(data['content'])
    ET.fromstring(raw)
    if name in {'linux','ollama','unity','threejs'}:
        root = ET.fromstring(raw)
        ns = '{http://www.w3.org/2000/svg}'
        root.insert(0, ET.Element(ns+'rect',{'x':'0','y':'0','width':'128','height':'128','rx':'12','fill':'#E9E5D9','data-console-backdrop':'true'}))
        raw = ET.tostring(root,encoding='utf-8',xml_declaration=True)
    (OUT / f'{name}.svg').write_bytes(raw)
    return name, len(raw)

if __name__ == '__main__':
    with ThreadPoolExecutor(max_workers=5) as pool:
        for result in pool.map(fetch, NAMES):
            print(*result)
