"""Fetch the pinned BDG2 source files and validate their checksums."""
from pathlib import Path
from . import ROOT
import hashlib, urllib.request as req
commit='9b97ccbe90096aff42ed4fd6493bf7ae692d7118'
raw=ROOT/'data'/'raw'
files={'data/metadata/metadata.csv':'992d0b29f24f96ad4332bc4dbb534b7bdd7dd2689aad093f94e93068ecddca02',
'data/weather/weather.csv':'a8189f1c6acdf3b9933a9e6354b8e7c1278cd56a7075929623a17565d44f04bd',
'data/meters/raw/electricity.csv':'039d909d8981e2d69eaeb366144e6ab7e84fa5e7e216aee42bddd95384a66418'}
def matches(path, sha):
    if not path.is_file():
        return False
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()==sha

sources = dict(files, LICENSE='1df42bd84afc40e676a0cbf3d34e30e5151e3f0d995a68b406178dad3b0e23dc')

def validate():
    for path,sha in sources.items():
        if not matches(raw/Path(path).name,sha):
            raise ValueError(f'Missing or modified {path}. Run python -m src.download first.')

if __name__=='__main__':
    raw.mkdir(exist_ok=True,parents=True)
    for path,sha in sources.items():
        dest=raw/Path(path).name
        if matches(dest,sha): continue
        tmp=dest.with_suffix('.part')
        host='raw.githubusercontent.com' if path=='LICENSE' else 'media.githubusercontent.com/media'
        req.urlretrieve(f'https://{host}/buds-lab/building-data-genome-project-2/{commit}/{path}',tmp)
        if not matches(tmp,sha): raise ValueError(path)
        tmp.replace(dest)
        print(dest,flush=True)
    validate()
