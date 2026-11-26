"""Verify saved immutable candidate overlay layers without starting/deleting containers."""
import hashlib
import io
import json
import tarfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
out = root / 'ops/property-empire-release-20261009'
manifest = json.loads((out / 'manifest.json').read_text())
results = []
with tarfile.open(out / 'candidate-images.tar') as archive:
    entries = json.load(archive.extractfile('manifest.json'))
    for service in ('api', 'frontend'):
        tag = manifest['tags'][service]
        entry = next(e for e in entries if tag in (e.get('RepoTags') or []))
        data = archive.extractfile(entry['Layers'][-1]).read()
        with tarfile.open(fileobj=io.BytesIO(data)) as layer:
            files = {m.name.lstrip('./'): hashlib.sha256(layer.extractfile(m).read()).hexdigest()
                     for m in layer.getmembers() if m.isfile()}
        if service == 'api':
            expected = {'app/app/core/games/property_empire.py': manifest['backendSource']['sha256']}
        else:
            expected = {f'usr/share/nginx/html/{name}': digest for name, digest in manifest['preservedFiles'].items()}
            expected.update({f"usr/share/nginx/html/{row['path']}": row['sha256'] for row in manifest['dist']})
            # BuildKit omits unchanged COPY files from the final diff layer.
            # Verify its exact subset, then reconstruct effective static files
            # from all immutable layers (no container/extraction execution).
            assert all(name in expected and expected[name] == digest for name, digest in files.items())
            files = {}
            for layer_path in entry['Layers']:
                with tarfile.open(fileobj=io.BytesIO(archive.extractfile(layer_path).read())) as layer:
                    for member in layer.getmembers():
                        name = member.name.lstrip('./')
                        if not name.startswith('usr/share/nginx/html/'):
                            continue
                        parent, _, leaf = name.rpartition('/')
                        if leaf == '.wh..wh..opq':
                            files = {f: d for f, d in files.items() if not f.startswith(parent + '/')}
                        elif leaf.startswith('.wh.'):
                            files.pop(parent + '/' + leaf[4:], None)
                        elif member.isfile():
                            files[name] = hashlib.sha256(layer.extractfile(member).read()).hexdigest()
        assert files == expected, json.dumps({'service': service, 'missing': sorted(expected.keys()-files.keys()), 'unexpected': sorted(files.keys()-expected.keys()), 'mismatched': [f for f in files.keys() & expected.keys() if files[f] != expected[f]]})
        results.append({'service': service, 'image': manifest['candidate'][service], 'verifiedFiles': len(files), 'exactOverlay': True})
manifest['candidatePayloadVerified'] = True
manifest['imageVerification'] = results
(out / 'manifest.json').write_text(json.dumps(manifest, indent=2))
print(json.dumps({'passed': True, 'images': results}))
