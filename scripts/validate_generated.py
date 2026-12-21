"""Validate the two publishable live-data SVGs before staging."""
from pathlib import Path
import re, sys, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
FILES=[ROOT/'assets/generated/stats.svg',ROOT/'assets/generated/contribution-rack.svg']

def validate():
    digests=[]
    for path in FILES:
        if not path.is_file():raise ValueError(f'missing generated asset: {path.name}')
        text=path.read_text()
        match=re.search(r'profile-data-sha256:([0-9a-f]{64})',text)
        if not match:raise ValueError(f'missing live-data digest: {path.name}')
        digests.append(match.group(1))
        root=ET.fromstring(text)
        if root.tag!='{http://www.w3.org/2000/svg}svg' or 'viewBox' not in root.attrib:
            raise ValueError(f'invalid SVG root: {path.name}')
        if '<script' in text or 'foreignObject' in text:
            raise ValueError(f'forbidden SVG content: {path.name}')
    if digests[0]!=digests[1]:raise ValueError('generated assets describe different snapshots')
    rack=FILES[1].read_text()
    if len(re.findall(r'<g><title>\d{4}-\d{2}-\d{2}: \d+ contributions?</title>',rack))!=365:
        raise ValueError('rack must contain 365 dated units')
    return digests[0]

if __name__=='__main__':
    try:
        validate();print('Generated SVGs valid and snapshot digests match.')
    except (ValueError,ET.ParseError) as e:
        print(f'Validation failed: {e}',file=sys.stderr);sys.exit(1)
