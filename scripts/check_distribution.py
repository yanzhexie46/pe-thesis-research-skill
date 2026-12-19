"""Check public paths, links and compatible byte manifest; no personal files."""
import argparse
import hashlib
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from release_tools import public_path


def distribution(root):
    return sorted((p for p in root.rglob('*') if p.is_file()
                  and '.git' not in p.parts and public_path(p.relative_to(root).as_posix())),
                  key=lambda p:p.relative_to(root).as_posix())


def manifest(root):
    text='# 文件清单\n\n公开分发文件；VERSION为版本号权威值。源码commit/tag/构建时间在候选包MANIFEST.json中生成，见docs/RELEASE-IDENTITY.md。排除.git、tests、.github、dist、work、outputs、个人资料、全文、题录、办公文件、凭据与缓存；MANIFEST.md不含自身指纹。\n\n| 路径 | 字节数 | SHA-256 |\n| --- | --- | --- |\n'
    for p in distribution(root):
        if p.name=='MANIFEST.md' and p.parent==root:continue
        d=p.read_bytes()
        text+=f'| {p.relative_to(root).as_posix()} | {len(d)} | {hashlib.sha256(d).hexdigest()} |\n'
    return text


def check(root):
    issues=[]
    for p in distribution(root):
        if p.suffix!='.md':continue
        text=p.read_text(encoding='utf-8')
        for target in re.findall(r'\]\(([^)]+)\)',text):
            target=target.split('#')[0]
            if not target or re.match(r'\w+://',target):continue
            if not (p.parent/target).is_file():issues.append(f'{p.relative_to(root)} -> {target}')
        if re.search(r'(?<![A-Za-z])[A-Za-z]:[\\/]|/Users/|/home/|wxid_',text):
            issues.append(str(p.relative_to(root))+' contains private absolute path')
    if (root/'MANIFEST.md').read_text(encoding='utf-8')!=manifest(root):issues.append('MANIFEST.md stale')
    if any('<<<<<<<' in p.read_text(encoding='utf-8') for p in distribution(root) if p.suffix=='.md'):
        issues.append('unresolved merge marker')
    return issues


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--write-manifest',action='store_true')
    args=parser.parse_args()
    if args.write_manifest:(ROOT/'MANIFEST.md').write_text(manifest(ROOT),encoding='utf-8',newline='\n')
    errors=check(ROOT)
    print('\n'.join(errors) if errors else 'Distribution paths, links and manifest: PASS')
    raise SystemExit(bool(errors))
