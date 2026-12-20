"""Build a candidate from a clean Git commit, verify snapshots, and copy with backup.

Python standard library only. No tag/Release mutation and no credentials handling.
MANIFEST.json is generated outside Git: it identifies the source commit, not itself.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import tarfile
from datetime import datetime, timezone
import urllib.request
import zipfile

ROOT_FILES = {'SKILL.md', 'AGENTS.md', 'README.md', 'LICENSE', 'VERSION', 'MANIFEST.md'}
ROOT_DIRS = {'docs', 'templates', 'knowledge', 'prompts', 'scripts', 'examples'}
EXCLUDED = ['.git/', 'tests/', '.github/', 'dist/', 'work/', 'outputs/',
            '*.pdf', '*.bib', '*.nbib', '*.docx', '*.xlsx', '*.env', '__pycache__/']


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inventory(root):
    # Clone metadata is explicitly outside the distribution. Never remove it.
    return [p for p in root.rglob('*') if p.is_file()
            and p.relative_to(root).parts[0] != '.git']


def safe_name(name):
    p = PurePosixPath(name)
    if (not name or '\\' in name or ':' in name or p.is_absolute()
            or '..' in p.parts or p.as_posix() != name):
        raise ValueError('unsafe package path')
    return name


def public_path(name):
    p = PurePosixPath(safe_name(name))
    return (name in ROOT_FILES or p.parts[0] in ROOT_DIRS) and not (
        any(x.startswith('.') or x == '__pycache__' for x in p.parts)
        or p.suffix.lower() in {'.pdf', '.bib', '.nbib', '.docx', '.xlsx', '.env', '.pyc'}
        or 'credentials' in name.lower())


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args])


def build(repo, destination, tag=None):
    repo, destination = Path(repo), Path(destination)
    if git(repo, 'status', '--porcelain').strip():
        raise ValueError('build requires a clean committed working tree')
    commit = git(repo, 'rev-parse', 'HEAD').decode().strip()
    if tag and git(repo, 'rev-parse', tag+'^{commit}').decode().strip() != commit:
        raise ValueError('tag does not identify source commit')
    files = {}
    with tarfile.open(fileobj=io.BytesIO(git(repo, 'archive', 'HEAD'))) as tf:
        for member in tf.getmembers():
            if public_path(member.name) and member.isfile():
                files[member.name] = tf.extractfile(member).read()
    for required in ['SKILL.md', 'VERSION', 'LICENSE']:
        if required not in files:
            raise ValueError('required distribution file absent: '+required)
    version = files['VERSION'].decode().strip()
    if not re.fullmatch(r'\d+\.\d+\.\d+', version):
        raise ValueError('invalid authoritative VERSION')
    manifest = dict(schema_version=1, version=version, source_commit=commit,
                    tag=tag, channel='candidate', built_at=datetime.now(timezone.utc).isoformat(),
                    excluded=EXCLUDED, files=[dict(path=n, bytes=len(d), sha256=digest(d))
                                              for n,d in sorted(files.items())])
    files['MANIFEST.json'] = (json.dumps(manifest, ensure_ascii=False, indent=2)+'\n').encode()
    asset = Path(str(destination)+'.zip')
    if destination.exists() or asset.exists():
        raise ValueError('destination exists; choose a new versioned destination')
    destination.mkdir(parents=True)
    for name, data in files.items():
        p = destination/name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    with zipfile.ZipFile(asset, 'x', compression=zipfile.ZIP_DEFLATED) as z:
        for name, data in sorted(files.items()):
            z.writestr(name, data)
    return dict(version=version, source_commit=commit, tag=tag,
                release_asset=asset.name, sha256=digest(asset.read_bytes()),
                file_count=len(files), release_identity='PENDING')


def read_manifest(root):
    if (root/'MANIFEST.json').is_symlink():
        raise ValueError('manifest cannot be symlink')
    manifest = json.loads((root/'MANIFEST.json').read_text(encoding='utf-8'))
    if manifest.get('schema_version') != 1 or not isinstance(manifest.get('files'), list):
        raise ValueError('unsupported manifest')
    seen=set()
    for item in manifest['files']:
        name=safe_name(item['path'])
        if name in seen or name=='MANIFEST.json' or not public_path(name):
            raise ValueError('duplicate or excluded manifest path')
        seen.add(name)
        if not isinstance(item['bytes'], int) or item['bytes'] < 0 or not re.fullmatch('[0-9a-f]{64}', item['sha256']):
            raise ValueError('invalid file fingerprint')
    if not {'SKILL.md','VERSION','LICENSE'} <= seen:
        raise ValueError('incomplete distribution manifest')
    if not re.fullmatch('[0-9a-f]{40}', manifest.get('source_commit','')):
        raise ValueError('missing source commit')
    return manifest


def fetch_json(url):
    request=urllib.request.Request(url, headers={'Accept':'application/vnd.github+json',
                                               'User-Agent':'pe-thesis-release-verifier'})
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def fetch_bytes(url):
    with urllib.request.urlopen(url, timeout=30) as response:
        return response.read()


def remote_identity(manifest, root, repository, tag, asset_name, get_json=fetch_json, get_bytes=fetch_bytes):
    """Require an actual published asset + tag resolution + matching complete payload.

    HTTPS GitHub API is the trust root. Supplied local 'release claims' cannot certify.
    Offline failures are PENDING, never positive certification.
    """
    if not re.fullmatch(r'[\w.-]+/[\w.-]+', repository or '') or not re.fullmatch(r'[\w.-]+', tag or ''):
        raise ValueError('explicit repository and safe tag required')
    if manifest.get('tag') != tag:
        raise ValueError('manifest tag differs from requested release tag')
    api='https://api.github.com/repos/'+repository
    commit=get_json(api+'/commits/'+manifest['source_commit'])
    if commit.get('sha') != manifest['source_commit']:
        raise ValueError('source commit mismatch')
    states=['SOURCE_COMMIT_CONFIRMED']
    obj=get_json(api+'/git/ref/tags/'+tag)['object']
    visited=set()
    while obj['type']=='tag':
        if obj['sha'] in visited or len(visited)>8:
            raise ValueError('invalid tag chain')
        visited.add(obj['sha'])
        obj=get_json(api+'/git/tags/'+obj['sha'])['object']
    if obj['type']!='commit' or obj['sha']!=manifest['source_commit']:
        raise ValueError('tag commit mismatch')
    states.append('TAG_CONFIRMED')
    release=get_json(api+'/releases/tags/'+tag)
    if release.get('draft') or not release.get('published_at') or release.get('tag_name')!=tag:
        raise ValueError('not a published release')
    assets=[a for a in release.get('assets',[]) if a['name']==asset_name]
    if len(assets)!=1:
        raise ValueError('release asset missing or ambiguous')
    asset=assets[0]
    url=asset['browser_download_url']
    if not url.startswith('https://github.com/'+repository+'/releases/download/'+tag+'/'):
        raise ValueError('unexpected asset origin')
    data=get_bytes(url)
    if asset.get('digest') != 'sha256:'+digest(data):
        raise ValueError('asset digest absent or mismatched')
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names=z.namelist()
        expected={f['path'] for f in manifest['files']}|{'MANIFEST.json'}
        if len(names)!=len(set(names)) or set(names)!=expected:
            raise ValueError('asset inventory mismatch')
        for name in names:
            safe_name(name)
            if z.read(name)!=(root/name).read_bytes():
                raise ValueError('asset does not match installed snapshot')
    states.append('RELEASE_ASSET_CONFIRMED')
    return states


def verify(root, online=False, repository=None, tag=None, asset_name=None, remote=remote_identity):
    root=Path(root)
    result=dict(local_status='PENDING', release_identity='PENDING', states=[],
                missing=[], modified=[], extra=[], matched=[], claimed_source_commit=None,
                claimed_tag=None, excluded_metadata=['.git'] if (root/'.git').exists() else [],
                message='本地文件校验未通过，远程发行身份尚未验证')
    try:
        manifest=read_manifest(root)
        result.update(claimed_source_commit=manifest['source_commit'], claimed_tag=manifest.get('tag'))
        expected={item['path'] for item in manifest['files']}
        for item in manifest['files']:
            p=root/item['path']
            if not p.is_file():result['missing'].append(item['path'])
            elif p.is_symlink() or not p.resolve().is_relative_to(root.resolve()):
                result['modified'].append(item['path'])
            else:
                data=p.read_bytes()
                target='matched' if len(data)==item['bytes'] and digest(data)==item['sha256'] else 'modified'
                result[target].append(item['path'])
        result['extra']=sorted(p.relative_to(root).as_posix() for p in inventory(root)
                               if p.relative_to(root).as_posix() not in expected|{'MANIFEST.json'})
        version=(root/'VERSION').read_text(encoding='utf-8').strip()
        if version!=manifest['version']:
            result['modified'].append('VERSION/manifest conflict')
        if result['missing'] or result['modified'] or result['extra']:
            return result
        result.update(local_status='MATCHED', states=['MANIFEST_MATCHED','INSTALLED_SNAPSHOT_MATCHED'],
                      message='本地文件校验通过，远程发行身份尚未验证')
        if online:
            try:
                result['states']+=remote(manifest,root,repository,tag,asset_name)
                result.update(release_identity='RELEASE_IDENTITY_VERIFIED', message='完整发行链及安装快照已核对')
                result['states'].append('RELEASE_IDENTITY_VERIFIED')
            except (OSError,ValueError,KeyError,TypeError,zipfile.BadZipFile) as e:
                result['remote_error']=type(e).__name__
        return result
    except (OSError,ValueError,KeyError,TypeError) as e:
        result['error']=type(e).__name__
        return result


def sync(package, target, backup=None, replace=False):
    package,target=Path(package).resolve(),Path(target).resolve()
    if package==target or target.is_relative_to(package) or package.is_relative_to(target):
        raise ValueError('package/target paths overlap')
    checked=verify(package)
    if checked['local_status']!='MATCHED':raise ValueError('package verification failed')
    if target.exists():
        if not replace or backup is None:
            raise ValueError('existing install requires explicit replace flag and new backup path')
        backup=Path(backup).resolve()
        if (backup.exists() or backup==target or backup.is_relative_to(target) or target.is_relative_to(backup)
                or backup==package or backup.is_relative_to(package) or package.is_relative_to(backup)):
            raise ValueError('unsafe or occupied backup path')
        if any(p.is_symlink() for p in target.rglob('*')):raise ValueError('install contains symlink')
        expected={f['path'] for f in read_manifest(package)['files']}|{'MANIFEST.json'}
        if any(p.relative_to(target).as_posix() not in expected for p in inventory(target)):
            raise ValueError('unknown target files; preserve and resolve manually')
        shutil.copytree(target,backup)
    target.mkdir(parents=True,exist_ok=True)
    # Copy only verified distribution entries, not arbitrary source metadata.
    names=[item['path'] for item in read_manifest(package)['files']]+['MANIFEST.json']
    for name in names:
        to=target/name
        to.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(package/name,to)
    checked=verify(target)
    if checked['local_status']!='MATCHED':raise ValueError('installed verification failed; backup preserved')
    return checked


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    b=sub.add_parser('build');b.add_argument('repo');b.add_argument('destination');b.add_argument('--tag')
    v=sub.add_parser('verify');v.add_argument('directory');v.add_argument('--online',action='store_true')
    v.add_argument('--repository');v.add_argument('--tag');v.add_argument('--asset')
    s=sub.add_parser('sync');s.add_argument('package');s.add_argument('target');s.add_argument('--backup')
    s.add_argument('--replace-existing',action='store_true')
    args=parser.parse_args()
    try:
        if args.command=='build':result=build(args.repo,args.destination,args.tag)
        elif args.command=='verify':result=verify(args.directory,args.online,args.repository,args.tag,args.asset)
        else:result=sync(args.package,args.target,args.backup,args.replace_existing)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        if args.command=='verify' and args.online and result['release_identity']!='RELEASE_IDENTITY_VERIFIED':
            return 2
        return 0 if result.get('local_status','MATCHED')=='MATCHED' else 1
    except (OSError,ValueError,subprocess.CalledProcessError) as e:
        print(json.dumps(dict(error=type(e).__name__,message=str(e)),ensure_ascii=False))
        return 1


if __name__=='__main__':
    raise SystemExit(main())
