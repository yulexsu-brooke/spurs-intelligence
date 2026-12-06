"""Match supplied portrait filenames to player names; never infer identity from pixels."""
from pathlib import Path
import re
from .tactics import key

ASSETS = Path(__file__).resolve().parents[1] / 'assets' / 'players'
# Explicit name variants; full names take priority over short display names.
# These are matching rules, not a statement of current club membership.
ALIASES = {
    'radudragusin': ['Dragusin', 'Radu Drăgușin'],
    'yangminhyeok': ['Yang', 'Min-hyeok Yang', 'Yang Min-hyeok', 'Min Hyeok Yang'],
    'andyrobertson': ['Robertson', 'Andrew Robertson'],
    'antoninkinsky': ['Kinsky', 'Antonín Kinský'],
    'archiegray': ['Gray', 'Archie James Francis Gray'],
    'bendavies': ['Davies', 'Benjamin Davies', 'Benjamin Thomas Davies'],
    'brandonaustin': ['Austin', 'Brandon Anthony Austin'],
    'conorgallagher': ['Gallagher', 'Conor John Gallagher'],
    'dejankulusevski': ['Kulusevski', 'Dejan Kulusevski'],
    'destinyudogie': ['Udogie', 'Iyenoma Destiny Udogie', 'Iyenoma Udogie'],
    'dominicsolanke': ['Solanke', 'Dominic Solanke-Mitchell', 'Dominic Ayodele Solanke-Mitchell', 'Dominic Ayodele Solanke'],
    'guglielmovicario': ['Vicario'],
    'jamesmaddison': ['Maddison', 'James Daniel Maddison'],
    'janpaulvanhecke': ['Van Hecke', 'Jan Paul van Hecke'],
    'kevindanso': ['Danso'],
    'lucasbergvall': ['Bergvall', 'Lucas Erik Holger Bergvall'],
    'marcossenesi': ['Senesi', 'Marcos Nicolás Senesi Barón', 'Marcos Nicolas Senesi'],
    'martindubravka': ['Dubravka', 'Martin Dúbravka'],
    'mateusfernandes': ['Mateus Fernandes', 'Fernandes', 'Mateus Gonçalo Espanha Fernandes'],
    'mathystel': ['Tel', 'Mathys Henri Tel'],
    'mickyvandeven': ['Van de Ven', 'Micky van de Ven'],
    'mohamedkudus': ['Kudus', 'Mohammed Kudus'],
    'mykhailomudryk': ['Mudryk', 'Mykhailo Petrovych Mudryk'],
    'omarmarmoush': ['Marmoush', 'Omar Khaled Mohamed Marmoush'],
    'papematarsarr': ['Sarr', 'Pape Matar Sarr'],
    'pedroporro': ['Porro', 'Pedro Antonio Porro Sauceda', 'Pedro Porro Sauceda'],
    'richarlison': ['Richarlison de Andrade'],
    'rodrigobentancur': ['Bentancur', 'Rodrigo Bentancur Colman'],
    'sandrotonali': ['Tonali'],
    'savio': ['Savinho', 'Sávio', 'Sávio Moreira de Oliveira', 'Savinho Moreira de Oliveira'],
    'souza': ['Souza'],
    'tosinadarabioyo': ['Tosin', 'Adarabioyo', 'Abdul-Nasir Oluwatosin Oluwadoyinsolami Adarabioyo'],
    'wilsonodobert': ['Odobert', 'Wilson Serge Eric Odobert'],
    'xavisimons': ['Xavi', 'Simons', 'Xavi Quentin Shay Simons'],
    'lucawilliamsbarnett': ['Williams-Barnett', 'Luca Williams-Barnett'],
    'mikeymoore': ['Moore', 'Mikey Steven Danny Moore', 'Michael Moore'],
}

def scan(folder=ASSETS):
    found = {}
    if not folder.is_dir():
        return found
    for p in sorted(folder.iterdir(), key=lambda p: ('(' in p.stem, p.name.lower())):
        if p.suffix.lower() not in {'.webp', '.png', '.jpg', '.jpeg'}:
            continue
        slug = key(re.sub(r'\s*\(\d+\)$', '', p.stem.split('_')[-1]))
        if slug:
            found.setdefault(slug, p)
    return found

PHOTOS = scan()

def portrait_key(player, web_name='', club=''):
    full, short = key(player), key(web_name)
    if full in ALIASES:
        return full
    # Full-name aliases are valid outside Spurs too; ambiguous surname-only
    # matches are restricted to Spurs records to avoid matching other clubs.
    for slug, aliases in ALIASES.items():
        if full and any(full == key(a) and len(a.split()) > 1 for a in aliases):
            return slug
    if 'spurs' not in str(club).lower() and 'tottenham' not in str(club).lower():
        return None
    candidates = [s for s, aliases in ALIASES.items()
                  if ({full, short} - {''}) & ({s} | {key(a) for a in aliases})]
    return candidates[0] if len(candidates) == 1 else None

def photo(player, web_name='', club=''):
    slug = portrait_key(player, web_name, club)
    return PHOTOS.get(slug)
