"""Validate publication catalogs without network access or third-party packages."""
from pathlib import Path
import json, re, sys

ROOT=Path(__file__).resolve().parents[1]
errors=[]

def unescape(value):
    return re.sub(r'\\([nt\\])',lambda m:{'n':'\n','t':'\t','\\':'\\'}[m[1]],value)

def fields(value):
    value=value.replace('{{','').replace('}}','')
    return sorted(re.findall(r'\{([A-Za-z_0-9]+)\}',value))

def read(path, strict=False):
    rows={}
    for number,line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(),1):
        if not line or line.startswith('#'):continue
        parts=line.split('\t')
        if len(parts)!=3:
            errors.append(f'{path.relative_to(ROOT)}:{number}: expected three columns');continue
        context,source,value=map(unescape,parts)
        key=(context,source)
        if key in rows:errors.append(f'{path.relative_to(ROOT)}:{number}: duplicate key')
        if not value.strip():errors.append(f'{path.relative_to(ROOT)}:{number}: empty value')
        if strict and context!='@id':
            english=source.split('|')[0] if context in ('@plural','@msgplural') else source
            if fields(english)!=fields(value):errors.append(f'{path.relative_to(ROOT)}:{number}: placeholder mismatch')
            if english.endswith('…')!=value.endswith('…'):errors.append(f'{path.relative_to(ROOT)}:{number}: ellipsis mismatch')
            if context in ('@plural','@msgplural') and '|' in value:errors.append(f'{path.relative_to(ROOT)}:{number}: Chinese needs one plural form')
        if re.search(r'(?<!\\)\\(?![nt\\])',parts[2]):errors.append(f'{path.relative_to(ROOT)}:{number}: invalid escape')
        rows[key]=value
    return rows

for path in (ROOT/'catalogs').rglob('*.tsv'):
    read(path,strict='changes' in path.parts or path.name=='manual.tsv')

effective={
    'photocraft':read(ROOT/'catalogs/photocraft/common.tsv')|read(ROOT/'catalogs/photocraft/zh-hans.tsv'),
    'vectorcraft':read(ROOT/'catalogs/vectorcraft/zh-hans.tsv'),
    'designcraft':read(ROOT/'catalogs/designcraft/base-zh.tsv')|read(ROOT/'catalogs/designcraft/zh.tsv'),
}
for app,rows in effective.items():
    source=json.loads((ROOT/f'validation/source-keys/{app}.json').read_text(encoding='utf-8'))
    missing=[x['source'] for x in source if (x['context'],x['source']) not in rows]
    if missing:errors.append(f'{app}: {len(missing)} scanned source keys lack entries')

for path in ROOT.rglob('*'):
    if not path.is_file() or any(x in path.parts for x in ('.git','_work','dist','__pycache__')):continue
    if path.suffix.lower() in ('.exe','.zip','.token','.log'):
        errors.append(f'Unexpected publication file: {path.relative_to(ROOT)}');continue
    data=path.read_bytes()
    if re.search(rb'(?:C:[/\\]Users[/\\]|gh[pousr]_[A-Za-z0-9]{24,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)',data):
        errors.append(f'Private build path or credential pattern in {path.relative_to(ROOT)}')

if '--release' in sys.argv:
    manifest=json.loads((ROOT/'manifest.json').read_text(encoding='utf-8'))
    summary_path=ROOT/'validation/native-summary.json'
    if not summary_path.exists():errors.append('Native validation summary is missing')
    else:
        summary=json.loads(summary_path.read_text(encoding='utf-8'))
        for app,spec in manifest['apps'].items():
            checked=summary.get('apps',{}).get(app,{})
            if checked.get('version')!=spec['version'] or checked.get('passed') is not True:
                errors.append(f'{app}: compatible version has not passed native validation')

if errors:
    print('\n'.join(errors));sys.exit(1)
print('Catalog structure, changed placeholders/plurals, source-key records and publication privacy checks passed.')
