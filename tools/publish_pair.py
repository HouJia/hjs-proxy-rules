"""隔离渲染公开文件。只有显式指定 --apply 才会联网。"""
import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from public import ROOT, build, scan


def render():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / 'verge'
        (base / 'template').mkdir(parents=True)
        (base / 'template/config-template.ini').write_bytes(build())
        scripts = base / 'derive/scripts'
        scripts.mkdir(parents=True)
        for src in [ROOT / 'verge/derive/parts/icons.json', ROOT / 'verge/derive/scripts/render-local.sh',
                    ROOT / 'verge/tests/test_config.py',
                    *(ROOT / 'verge/derive/parts/rulesets').glob('*.ini')]:
            if src.resolve() != src or scan(src.read_bytes()):
                raise ValueError('公开输入异常')
            dst = Path(tmp) / src.relative_to(ROOT)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
        subprocess.run(['bash', str(scripts / 'render-local.sh')], cwd=tmp,
                       env={'HOME': tmp, 'PATH': os.environ['PATH']}, check=True,
                       stdout=subprocess.DEVNULL)
        pair = {}
        for ext in ('ini', 'yaml'):
            f = base / 'generated' / ('houjia.local-template.' + ext)
            if f.is_symlink() or not f.stat().st_size or scan(f.read_bytes()):
                raise ValueError('公开输出异常')
            pair[f.name] = {'content': f.read_text()}
        return pair


def publish(pair):
    gid = os.environ.get('CONFIG_PAIR_GIST_ID', '')
    if not re.fullmatch('[0-9a-fA-F]{20,64}', gid):
        raise SystemExit('请通过环境变量提供公开模板 CONFIG_PAIR_GIST_ID')
    cmd = ['gh', 'api', 'gists/' + gid]
    for write in (True, False):
        args = ['--method', 'PATCH', '--input', '-'] if write else []
        result = subprocess.run(cmd + args, capture_output=True,
                                input=json.dumps({'files': pair}).encode() if write else None)
        if result.returncode:
            raise SystemExit('Gist 请求失败，请核对远端状态')
    files = json.loads(result.stdout)['files']
    if any(files.get(k, {}).get('content') != v['content'] for k, v in pair.items()):
        raise SystemExit('远端内容不一致，暂停后续发布')
    print('公开文件回读一致，仍需双路径转换验收')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    pair = render()
    if args.apply:
        publish(pair)
    else:
        print('公开文件已隔离生成，未联网')
