"""Compare the local checkout with an independently reviewed manifest. No writes."""
import hashlib
import json
import sys
from pathlib import Path

REQUIRED = {'_build.py','_quality.py','_publish.py','_format2.py','_archive.py',
            '_regression.py','_data/source_policy.json','_checks/test_dates.py',
            '_checks/integrity.py','_EDITORIAL.md'}

def verify(root, manifest):
    expected = json.loads(manifest.read_text())
    if set(expected) != REQUIRED:
        raise ValueError('Unexpected or missing manifest entries')
    for name in sorted(REQUIRED):
        path = root/name
        if not path.is_file() or path.resolve()!=path:
            raise ValueError('Unsafe path '+name)
        data = path.read_bytes()
        blob = hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        if expected[name] != blob:
            raise ValueError('Review required for '+name)

if __name__ == '__main__':
    if len(sys.argv)!=2:
        raise SystemExit('Pass a separately trusted manifest path')
    verify(Path.cwd().resolve(),Path(sys.argv[1]))
    print('All',len(REQUIRED),'Git blobs match the supplied manifest')
