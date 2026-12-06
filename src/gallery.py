from pathlib import Path
from .tactics import key
ASSETS=Path(__file__).resolve().parents[1]/'assets'/'players'
PHOTOS={p.stem.split('_')[-1]:p for p in ASSETS.glob('*.webp')}
# Aliases are based on supplied filenames, not face recognition.
ALIASES={'janpaulvanhecke':['janpaulvanhecke','vanhecke'],'yangminhyeok':['yangminhyeok','minhyeokyang'],'savio':['savio','savinomoreiradeoliveira','savinho'],'souza':['souza'],'tosinadarabioyo':['tosinadarabioyo','adarabioyo']}
def photo(player,web_name=''):
    names={key(player),key(web_name)}-{''}
    for slug,p in PHOTOS.items():
        if slug in names or names.intersection(ALIASES.get(slug,[])): return p
    return None
