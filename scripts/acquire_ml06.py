"""Resume only curated missing ML-06 files; never fetch images/questionnaires of people."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import urljoin

import requests

ROOT = Path(__file__).resolve().parents[1]/'data/raw/ml/ml06'
URLS = {
    'restrain_primary.csv':'https://osf.io/download/jmtga/',
    'restrain_stim_order.csv':'https://osf.io/download/ume9p/',
    'restrain_nirates.csv':'https://osf.io/download/6fm5q/',
    'restrain_validated_listing.json':'https://api.osf.io/v2/nodes/drvms/files/osfstorage/',
    'restrain_shiny_listing.json':'https://api.osf.io/v2/nodes/hzpf4/files/osfstorage/',
    'restrain_survey.qsf':'https://osf.io/download/bj95z/',
    'restrain_catalogue.csv':'https://osf.io/download/49zk7/',
    'restrain_dictionary.docx':'https://osf.io/download/q6k34/',
    'restrain_validated_node.json':'https://api.osf.io/v2/nodes/drvms/',
}


def expected_files(root):
    result={}
    for f in list(root.glob('*listing.json'))+list(root.glob('*_files.json')):
        for row in json.loads(f.read_bytes()).get('data',[]):
            a=row['attributes']
            if a.get('kind')=='file':
                result[row['links'].get('download')] = (a.get('size'),a.get('extra',{}).get('hashes',{}).get('sha256'))
    return result


def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def fetch(name, url, root=ROOT):
    root.mkdir(parents=True,exist_ok=True)
    path=root/name
    size, checksum=expected_files(root).get(url,(None,None))
    if path.exists():
        if (size is not None and path.stat().st_size != size) or (checksum and digest(path)!=checksum):
            raise ValueError('existing final file fails integrity; preserved: '+name)
        print('preserved',name,path.stat().st_size,flush=True)
        return
    part=root/(name+'.part')
    for attempt in range(3):
        offset=part.stat().st_size if part.exists() else 0
        try:
            current=url
            for _ in range(10):
                r=requests.get(current,headers={'Range':f'bytes={offset}-'} if offset else {},
                               stream=True,allow_redirects=False,timeout=(15,30))
                if r.is_redirect:
                    current=urljoin(current,r.headers['Location']);r.close();continue
                break
            else:raise ValueError('too many redirects')
            if offset and r.status_code!=206:
                r.close();raise ValueError('server refused safe range resume; partial preserved')
            r.raise_for_status()
            if offset and not r.headers.get('Content-Range','').startswith(f'bytes {offset}-'):
                r.close();raise ValueError('unexpected range')
            with r, part.open('ab' if offset else 'wb') as out:
                for chunk in r.iter_content(262144):out.write(chunk)
            if size is not None and part.stat().st_size!=size:raise ValueError('size mismatch')
            if checksum and digest(part)!=checksum:raise ValueError('checksum mismatch')
            part.rename(path)
            record=dict(file=name,url=url,bytes=path.stat().st_size,sha256=digest(path),
                        publisher_sha256=checksum,integrity='publisher_verified' if checksum else 'local_hash_only')
            with (root/'recovery_acquisition.jsonl').open('a',encoding='utf-8') as log:log.write(json.dumps(record)+'\n')
            print(json.dumps(record),flush=True);return
        except requests.RequestException as e:
            print('interrupted',name,type(e).__name__,'retained_bytes',part.stat().st_size if part.exists() else 0,flush=True)
    raise RuntimeError('bounded retries exhausted; partial preserved: '+name)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='*',choices=list(URLS))
    a=p.parse_args()
    for name in a.names:fetch(name,URLS[name])
