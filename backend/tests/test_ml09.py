import numpy as np
import pytest
from platecoach_ml.ml09 import ridge,unit

@pytest.mark.parametrize('n',[2,18])
def test_personal_solver_matches_augmented_least_squares(n):
    rng=np.random.default_rng(8)
    x=unit(rng.normal(size=(n,6)))
    residual=rng.normal(size=n)
    w,error=ridge(x,residual)
    expected=np.linalg.lstsq(np.vstack([x,np.sqrt(5)*np.eye(6)]),np.r_[residual,np.zeros(6)],rcond=None)[0]
    assert np.allclose(w,expected) and error<1e-7
    assert np.allclose(ridge(x,-residual)[0],-w)
