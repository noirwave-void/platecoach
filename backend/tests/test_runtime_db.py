from types import SimpleNamespace
from pathlib import Path
import requests
import re

import pytest

from platecoach_api import runtime_db as runtime


def test_demo_public_ca_is_materialized_for_render_without_weakening_tls(monkeypatch):
    pem=re.search(r'-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----',Path(requests.certs.where()).read_text(),re.S).group(0)+'\n'
    monkeypatch.setenv('PLATECOACH_DEMO_CA_PEM',pem)
    monkeypatch.setenv('PLATECOACH_DEMO_DATABASE_URL',configuration('demo'))
    monkeypatch.setattr(runtime,'ConnectionPool',lambda **kwargs:SimpleNamespace(**kwargs))
    pool=runtime.create_runtime_pool('demo')
    try:
        assert pool.kwargs['sslmode']=='verify-full'
        assert Path(pool.kwargs['sslrootcert']).read_text()==pem
    finally:pool._platecoach_public_ca.cleanup()


def configuration(purpose='recommendation',user=None,host=None):
    role=runtime.VARIABLES[purpose][1]
    return f"host={host or 'db.'+runtime.TARGET+'.supabase.co'} port=5432 dbname=postgres user={user or role} password=fixture_secret sslmode=disable"


@pytest.mark.parametrize('purpose',['nutrition','recommendation','preferences','demo'])
def test_runtime_pool_target_tls_and_identity_checks(monkeypatch,purpose):
    variable,role=runtime.VARIABLES[purpose]
    monkeypatch.setenv(variable,configuration(purpose))
    for key in ('PGSERVICE','PGHOSTADDR','PGOPTIONS'):monkeypatch.delenv(key,raising=False)
    monkeypatch.setattr(runtime,'ConnectionPool',lambda **kwargs:kwargs)
    pool=runtime.create_runtime_pool(purpose)
    assert pool['open'] is False and pool['min_size']==0 and pool['max_size']==2
    assert pool['kwargs']['sslmode']=='verify-full' and pool['kwargs']['options']==''
    assert pool['kwargs']['autocommit'] is True
    def connection(row):return SimpleNamespace(execute=lambda *args:SimpleNamespace(fetchone=lambda:row))
    pool['configure'](connection((role,*([False]*8))))
    for unsafe in ((role,True,*([False]*7)),('postgres',*([False]*8)),(role,*([False]*7),True)):
        with pytest.raises(ValueError,match='Unsafe runtime'):pool['configure'](connection(unsafe))


@pytest.mark.parametrize('value',[
    configuration(user='postgres'),configuration(host='wrong.supabase.co'),
    configuration()+' hostaddr=127.0.0.1',configuration()+' port=6543',
    'invalid fixture_secret',
])
def test_runtime_config_fails_closed_without_exposing_secret(monkeypatch,value):
    monkeypatch.setenv('PLATECOACH_RECOMMENDATION_DATABASE_URL',value)
    with pytest.raises(ValueError) as error:runtime.create_runtime_pool('recommendation')
    assert 'fixture_secret' not in str(error.value)


def test_runtime_pool_is_unopened_with_installed_driver(monkeypatch):
    monkeypatch.setenv('PLATECOACH_RECOMMENDATION_DATABASE_URL',configuration())
    for key in ('PGSERVICE','PGHOSTADDR','PGOPTIONS'):monkeypatch.delenv(key,raising=False)
    pool=runtime.create_runtime_pool('recommendation')
    assert pool.closed and pool.max_size==2
    pool.close()
