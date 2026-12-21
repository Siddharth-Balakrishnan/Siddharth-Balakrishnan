"""Ensure the workflow staged only the two allowed generated assets."""
import subprocess,sys
ALLOWED={'assets/generated/stats.svg','assets/generated/contribution-rack.svg'}
paths=set(subprocess.check_output(['git','diff','--cached','--name-only','-z']).decode().strip('\0').split('\0'))
paths.discard('')
if not paths<=ALLOWED:
    print('Refusing to publish: staged files outside generated-asset allowlist.',file=sys.stderr)
    sys.exit(1)
print('Staged generated assets:',len(paths))
