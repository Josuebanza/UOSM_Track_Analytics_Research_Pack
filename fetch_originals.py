"""Download the curated original GitHub files, preserving paths and checking blob SHA.
Run on a machine with internet access. No credentials required for public repositories.
"""
import argparse, hashlib, json, pathlib, urllib.parse, urllib.request, time
ROOT=pathlib.Path(__file__).resolve().parent

def git_sha(b):
    return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--core',action='store_true',help='only P0: full race dataset + track')
    parser.add_argument('--all',action='store_true',help='also download exact duplicate notebook names')
    args=parser.parse_args()
    manifest=json.loads((ROOT/'manifest.json').read_text(encoding='utf-8'))
    failed=[]; done=[]
    for entry in manifest:
        if args.core and entry['priority']!='P0': continue
        if not args.all and entry['priority']=='P2': continue
        dest=ROOT/'originals'/entry['repo'].split('/')[-1]/entry['path']
        url='https://raw.githubusercontent.com/'+entry['repo']+'/'+entry['ref']+'/'+urllib.parse.quote(entry['path'],safe='/')
        try:
            if dest.exists() and entry['sha'] and git_sha(dest.read_bytes())==entry['sha']:
                print('OK (cached)',entry['path']); done.append(entry['path']);continue
            for attempt in range(3):
                try:
                    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'UOSM-Research-Pack/1.0'}),timeout=90) as response:
                        data=response.read()
                    break
                except Exception:
                    if attempt==2: raise
                    time.sleep(2**attempt)
            if entry['bytes'] is not None and len(data)!=entry['bytes']: raise ValueError('byte count mismatch')
            if entry['sha'] is not None and git_sha(data)!=entry['sha']: raise ValueError('Git blob SHA mismatch')
            dest.parent.mkdir(parents=True,exist_ok=True);tmp=dest.with_suffix(dest.suffix+'.part');tmp.write_bytes(data);tmp.replace(dest)
            print('OK',entry['path'],len(data),'bytes');done.append(entry['path'])
        except Exception as e:
            print('FAILED',entry['path'],str(e)); failed.append({'path':entry['path'],'url':url,'error':str(e)})
    print(f'\n{len(done)} downloaded/verified; {len(failed)} failed.')
    (ROOT/'download_report.json').write_text(json.dumps({'ok':done,'failed':failed},indent=2),encoding='utf-8')
    if failed: raise SystemExit(1)
if __name__=='__main__':main()
