"""Download publicly accessible Google FLEURS audio. Never save signed URLs in git."""
from pathlib import Path
import hashlib, json, subprocess, concurrent.futures
URL='https://datasets-server.huggingface.co/first-rows?dataset=google%2Ffleurs&config=vi_vn&split=validation'
cache=Path('.cache')
manifest=Path('corpora/manifest.json')
def get(url):
    return subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','40',url])
def fetch(item):
    i=item['row_idx']
    row=item['row']
    p=cache/f'{i}.wav'
    data=p.read_bytes() if p.exists() else get(row['audio'][0]['src'])
    assert data[:4]==b'RIFF'
    p.write_bytes(data)
    return dict(index=i,source_id=row['id'],sha256=hashlib.sha256(data).hexdigest(),
                text_hash=hashlib.sha256(row['raw_transcription'].strip().encode()).hexdigest())
if __name__=='__main__':
    cache.mkdir(exist_ok=True)
    entries=json.loads(get(URL))['rows'][:60]
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        records=list(pool.map(fetch,entries))
    if manifest.exists() and json.loads(manifest.read_text())!=records:
        raise RuntimeError('Source drift. Check manifest before changing the benchmark.')
    manifest.write_text(json.dumps(records,indent=2))
    print('Verified',len(records))
