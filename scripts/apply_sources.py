"""Apply only the reviewed catalogs and the DesignCraft Chinese lookup hook."""
from pathlib import Path
import json, shutil, sys

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT/'manifest.json').read_text(encoding='utf-8'))
SOURCES = ROOT/'_work/sources'

def apply(app):
    source = SOURCES/MANIFEST['apps'][app]['source']['folder']
    if app == 'photocraft':
        locale = SOURCES/MANIFEST['i18n']['folder']/'locales/zh-hans'
        shutil.copy2(ROOT/'catalogs/photocraft/common.tsv',locale/'common.tsv')
        shutil.copy2(ROOT/'catalogs/photocraft/zh-hans.tsv',locale/'photocraft.tsv')
    elif app == 'vectorcraft':
        shutil.copy2(ROOT/'catalogs/vectorcraft/zh-hans.tsv',source/'crates/ui-egui/src/i18n/zh-hans.tsv')
    elif app == 'designcraft':
        rows = []
        for line in (ROOT/'catalogs/designcraft/zh.tsv').read_text(encoding='utf-8-sig').splitlines():
            if not line or line.startswith('#'):
                continue
            context, key, value = line.split('\t')
            if context == '':
                rows.append((key,value))
        module = source/'crates/ui-egui/src/i18n/zh_local.rs'
        module.write_text('// Local Chinese supplement, MIT OR Apache-2.0. Machine-assisted drafts; key terminology reviewed.\n'
            +'pub(super) const TABLE: &[(&str, &str)] = &[\n'
            +''.join('    ('+json.dumps(k,ensure_ascii=False)+', '+json.dumps(v,ensure_ascii=False)+'),\n' for k,v in sorted(rows))
            +'];\n',encoding='utf-8')
        main = source/'crates/ui-egui/src/i18n.rs'
        backup = main.with_suffix('.rs.before-zh')
        if not backup.exists():
            shutil.copy2(main,backup)
        original = backup.read_text(encoding='utf-8')
        needle = "fn lookup<'a>(lang: &str, s: &'a str) -> &'a str {"
        if needle not in original or 'mod table;' not in original:
            raise ValueError('DesignCraft source layout changed; review the integration hook')
        updated = original.replace('mod table;','mod table;\nmod zh_local;',1)
        updated = updated.replace(needle,needle+'\n    static CHINESE_LOCAL: OnceLock<HashMap<&str, &str>> = OnceLock::new();\n    if lang == "zh"\n        && let Some(value) = CHINESE_LOCAL.get_or_init(|| zh_local::TABLE.iter().copied().collect()).get(s)\n    {\n        return value;\n    }',1)
        main.write_text(updated,encoding='utf-8')
    print(f'Applied {app} Chinese supplement',flush=True)

if __name__ == '__main__':
    for app in sys.argv[1:] or MANIFEST['apps']:
        apply(app)
