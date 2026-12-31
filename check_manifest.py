#!/usr/bin/env python3
"""Pre-release checks for an Odoo module: run it on the module folder before you publish or upload a release.

    python check_manifest.py path/to/my_module [--series 18.0]

Checks only what can be checked without Odoo installed: the manifest, the file layout and a few risky code patterns.
Exit code 1 when an error is found, so it can run in CI.
"""
import ast
import pathlib
import re
import sys

LICENSES = {'GPL-2', 'GPL-2 or any later version', 'GPL-3', 'GPL-3 or any later version', 'AGPL-3', 'LGPL-3',
            'Other OSI approved licence', 'OEEL-1', 'OPL-1', 'Other proprietary'}
RISKY = [(r'\beval\s*\(', 'eval() on data'), (r'\.sudo\(\)', 'sudo(): check every call'),
         (r'cr\.execute\(\s*f?["\'][^"\']*%s?\s*["\']\s*%', 'SQL built with % formatting'), (r'cr\.execute\(\s*f["\']', 'SQL built with an f-string'),
         (r'subprocess|os\.system', 'shell call'), (r'(api_key|password|secret)\s*=\s*["\'][^"\']{8,}', 'hard-coded secret')]


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    root = pathlib.Path(argv[0])
    series = argv[argv.index('--series') + 1] if '--series' in argv else None
    errors, warnings = [], []
    mf = root / '__manifest__.py'
    if not mf.exists():
        print(f'error: {mf} not found')
        return 1
    try:
        m = ast.literal_eval(mf.read_text(encoding='utf-8'))
    except (ValueError, SyntaxError) as e:
        print(f'error: __manifest__.py is not a plain dict literal ({e})')
        return 1
    for key in ('name', 'version', 'license', 'depends'):
        if key not in m:
            (errors if key in ('name', 'version') else warnings).append(f'manifest has no "{key}"')
    v = str(m.get('version', ''))
    if v and not re.fullmatch(r'\d+\.\d+\.\d+\.\d+\.\d+', v):
        warnings.append(f'version "{v}" is not in the series.x.y.z form (e.g. 18.0.1.0.0)')
    if series and v and not v.startswith(series + '.'):
        errors.append(f'version "{v}" does not start with the target series {series}')
    if m.get('license') and m['license'] not in LICENSES:
        errors.append(f'license "{m["license"]}" is not a value Odoo accepts')
    if 'license' not in m:
        warnings.append('no license key: Odoo assumes LGPL-3')
    for f in m.get('data', []) + m.get('demo', []):
        if not (root / f).exists():
            errors.append(f'listed file missing: {f}')
    models = any(re.search(r'models\.(Model|TransientModel)\b', p.read_text(encoding='utf-8', errors='ignore')) for p in root.rglob('*.py'))
    if models and not (root / 'security' / 'ir.model.access.csv').exists():
        warnings.append('models defined but no security/ir.model.access.csv (users will get access errors)')
    if not (root / 'static' / 'description' / 'icon.png').exists():
        warnings.append('no static/description/icon.png')
    for p in root.rglob('*.py'):
        text = p.read_text(encoding='utf-8', errors='ignore')
        for pat, what in RISKY:
            for mt in re.finditer(pat, text):
                warnings.append(f'{p.relative_to(root)}:{text.count(chr(10), 0, mt.start()) + 1}: {what}')
    for p in root.rglob('*'):
        if p.suffix in ('.pyc', '.so', '.dll', '.exe') or p.name in ('.env', 'id_rsa'):
            errors.append(f'do not ship {p.relative_to(root)}')
    for w in warnings:
        print('warning:', w)
    for e in errors:
        print('error:  ', e)
    print(f'{len(errors)} errors, {len(warnings)} warnings')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
