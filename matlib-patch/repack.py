"""Repack the patched matlib-all jar with freshly compiled classes.

Usage: python repack.py <jar> <classesDir> <relative package path prefix>

Replaces/inserts every .class found under classesDir (as me/matl114/matlib/... entries).
"""
import os
import sys
import zipfile

jar_path = sys.argv[1]
classes_dir = sys.argv[2]

with zipfile.ZipFile(jar_path, 'r') as zin:
    entries = [(i, zin.read(i.filename)) for i in zin.infolist()]

existing = {i.filename: (i, data) for i, data in entries}

new_entries = {}
for root, _dirs, files in os.walk(classes_dir):
    for f in files:
        if not f.endswith('.class'):
            continue
        full = os.path.join(root, f)
        rel = os.path.relpath(full, classes_dir).replace('\\', '/')
        new_entries[rel] = open(full, 'rb').read()

out = []
replaced, added = [], []
for i, data in entries:
    if i.filename in new_entries:
        replaced.append(i.filename)
        out.append((i.filename, new_entries[i.filename]))
    else:
        out.append((i.filename, data))
for name, data in new_entries.items():
    if name not in existing:
        added.append(name)
        out.append((name, data))

with zipfile.ZipFile(jar_path, 'w', zipfile.ZIP_DEFLATED) as zout:
    for name, data in out:
        zout.writestr(name, data)

print('replaced %d:' % len(replaced))
for n in replaced:
    print('  ' + n)
print('added %d:' % len(added))
for n in added:
    print('  ' + n)
print('size', os.path.getsize(jar_path))
