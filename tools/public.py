"""只读扫描与隔离生成。只输出路径和类别，不输出命中的内容。"""
from pathlib import Path
import argparse, re, subprocess, tempfile, shutil, sys
from urllib.parse import unquote

ROOT=Path(__file__).resolve().parents[1]
patterns={
 '个人路径':r'/(?:Users|home)/[a-zA-Z0-9][-a-zA-Z0-9_.]{1,}/',
 '认证链接':r'(?:socks5?|https?)://[^/\s:@]+:[^/\s@]+@',
 '密钥':r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|gh[pousr]_[a-zA-Z0-9]{30,}|github_pat_[a-z0-9_]{50,}',
 '订阅参数':r'https?://[^\s"<>]*[?&](?:token|access_token|password|secret)=[a-zA-Z0-9._~-]{12,}',
 '私有入口':r'/terminal-profile/[a-zA-Z0-9_-]{12,}|[a-z0-9.-]+[.]mycloudnas[.]com',
}
def scan(data):
    s=data.decode('utf8','ignore')
    for _ in range(2):
        s=unquote(s)
    return [name for name,pat in patterns.items() if re.search(pat,s,re.I)]
def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)
def inspect(history=False):
    if history:
        items=(x.partition(' ')[::2] for x in git('rev-list','--objects','--all').decode().splitlines())
    else:
        items=((x.split()[1],x.partition('\t')[2]) for x in git('ls-files','-s','-z').decode().split('\0') if x)
    total=bad=0
    with subprocess.Popen(['git','cat-file','--batch'],cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
        for oid,name in items:
            p.stdin.write((oid+'\n').encode());p.stdin.flush()
            _,kind,n=p.stdout.readline().split()
            data=p.stdout.read(int(n));p.stdout.read(1)
            if kind not in (b'blob',b'commit'):continue
            total+=1
            labels=scan(data)
            if labels:
                bad+=1
                print(oid[:10],name if not scan(name.encode()) else '路径已隐藏',','.join(labels))
        p.stdin.close()
    print('检查对象',total,'需复核',bad)
    return int(bool(bad))

def build():
    with tempfile.TemporaryDirectory() as tmp:
        d=ROOT/'verge/derive'
        base=Path(tmp)/'verge/derive'
        for f in [d/'scripts/compose-ini.sh',d/'parts/20-routing.ini',*sorted((d/'parts/rulesets').glob('*.ini'))]:
            if f.is_symlink() or f.resolve()!=f or scan(f.read_bytes()):
                raise ValueError('公开输入异常')
            dst=base/f.relative_to(d)
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(f,dst)
        out=subprocess.check_output(['bash',str(base/'scripts/compose-ini.sh')],cwd=tmp,env={'PATH':'/usr/bin:/bin','HOME':tmp})
        if scan(out) or out.count(b'[]FINAL')!=1 or out.count(b'ruleset=REJECT,[]AND,((NETWORK,udp),(DST-PORT,443)')!=1 or b'[]REJECT`[]PASS' in out:
            raise ValueError('公开模板未通过验证')
        return out

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['build','index','history','test'])
    cmd=parser.parse_args().action
    if cmd=='build':sys.stdout.buffer.write(build())
    elif cmd=='test':
        for x in ['/'+'Users/'+'sample/private','socks5'+'%3A%2F%2Fu%3Ap%40example.invalid','ghp'+'_'+'x'*36]:
            if not scan(x.encode()):raise SystemExit('扫描自检失败')
        if build()!=(ROOT/'verge/template/config-template.ini').read_bytes():raise SystemExit('模板未同步')
        print('公开构建与样本检查通过')
    else:raise SystemExit(inspect(cmd=='history'))
