#!/usr/bin/env python3
"""check.py [X.Y.Z]: versions agree, every .toc file exists and compiles as Lua 5.1.
With a version: it must be the addon's, and CHANGELOG.md must have notes for it (written to build/RELEASE_NOTES.md)."""
import os, re, shutil, subprocess, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
A = 'DarnassusRep_Polestar'
errors = []
toc = open(f'{A}/{A}.toc', encoding='utf8').read()
version = re.search(r'^## Version: *(\S+)', toc, re.M)[1]
pack = re.search(r'version = "([^"]+)"', open(f'{A}/Pack.lua', encoding='utf8').read())[1]
if pack != version:
    errors.append(f'Pack.lua says {pack}, the .toc says {version}')
listed = [l.strip().replace('\\', '/') for l in toc.splitlines() if l.strip() and not l.startswith('#')]
found = [os.path.relpath(os.path.join(d, f), A) for d, _, fs in os.walk(A) for f in fs if f.endswith('.lua')]
errors += [f'missing file: {f}' for f in listed if f not in found]
errors += [f'not in the .toc: {f}' for f in found if f not in listed]
if shutil.which('luac5.1'):
    if subprocess.run(['luac5.1', '-p'] + [f'{A}/{f}' for f in found]).returncode:
        errors.append('Lua syntax error')
elif os.environ.get('CI'):
    errors.append('luac5.1 is not installed')
else:
    from lupa import lua51
    load = lua51.LuaRuntime(encoding='latin-1').eval('function(s) local f, e = loadstring(s) return e or "" end')
    errors += [f'{f}: {e}' for f in found for e in [load(open(f'{A}/{f}', encoding='latin-1').read())] if e]
if len(sys.argv) > 1:
    want = sys.argv[1]
    if want != version:
        errors.append(f'asked for {want}, the addon is {version}')
    m = re.search(r'^## \[' + re.escape(want) + r'\] - \d{4}-\d\d-\d\d\n(.*?)(?=^## \[|\Z)', open('CHANGELOG.md', encoding='utf8').read(), re.M | re.S)
    if not (m and m[1].strip()):
        errors.append(f'CHANGELOG.md has no dated notes for {want}')
    else:
        os.makedirs('build', exist_ok=True)
        open('build/RELEASE_NOTES.md', 'w', encoding='utf8').write(m[1].strip() + '\n')
if errors:
    sys.exit('\n'.join(errors))
print(f'OK: {A} {version}, {len(found)} Lua files')
