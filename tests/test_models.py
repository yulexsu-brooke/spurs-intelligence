import numpy as np
from src.models import *
from src.data import demo,validate

def test_fit(): assert np.allclose(fit_scores([[10,20]],[1,1]),[15])
def test_cosine(): assert np.allclose(cosine([[1,0],[0,1]],[1,0]),[1,0])
def test_xt(): assert np.allclose(expected_threat([[.5]],[.1]),[.2])
def test_spectral(): assert np.allclose(spectral_centrality([[0,1],[1,0]])[1],[.5,.5])
def test_bootstrap(): assert np.allclose(bootstrap_mean([3,3,3]),[3,3])
def test_data(): assert len(validate(demo()))==72
