from src.gallery import ALIASES, portrait_key, scan
from pathlib import Path

def test_all_36_canonical_keys():
    assert len(ALIASES)==36
    for slug in ALIASES:
        assert portrait_key(slug)==slug

def test_solanke_variants():
    assert portrait_key('Dominic Solanke-Mitchell','Solanke','Spurs')=='dominicsolanke'
    assert portrait_key('Dominic Ayodele Solanke-Mitchell')=='dominicsolanke'
    assert portrait_key('Dominic','Solanke','Tottenham Hotspur')=='dominicsolanke'

def test_short_names_and_accents():
    for short,slug in [('Sarr','papematarsarr'),('Porro','pedroporro'),('Savinho','savio'),('Kinský','antoninkinsky'),('Van de Ven','mickyvandeven'),('Udogie','destinyudogie'),('Moore','mikeymoore')]:
        assert portrait_key('Unmatched long name',short,'Spurs')==slug
    assert portrait_key('Unrelated Sarr','Sarr','Other club') is None

def test_duplicate_filename(tmp_path):
    p=tmp_path/'firstteam_profiles_202627_dominicsolanke(1).webp';p.touch()
    assert scan(tmp_path)['dominicsolanke']==p
    original=tmp_path/'firstteam_profiles_202627_dominicsolanke.webp';original.touch()
    assert scan(tmp_path)['dominicsolanke']==original
