"""Offline synthetic tests: never invoke diagnostic main or any network probe."""
import importlib.util
import json
from pathlib import Path
import pytest

spec=importlib.util.spec_from_file_location('connection_diagnostic',Path(__file__).parents[2]/'scripts/diagnose_supabase_connection.py')
diagnostic=importlib.util.module_from_spec(spec)
spec.loader.exec_module(diagnostic)


@pytest.mark.parametrize('message,category',[
    ('password authentication failed for user SECRET','password_authentication_failed'),
    ('Tenant or user not found SECRET','pooler_tenant_or_user_not_found'),
    ('root certificate file SECRET does not exist','root_certificate_configuration'),
    ('certificate verify failed SECRET','certificate_verification_failed'),
    ('connection to SECRET timed out','connection_timeout'),
    ('could not translate host name SECRET','dns_resolution_failed'),
    ('invalid percent-encoded token SECRET','connection_parse_error'),
    ('unexpected entirely new error SECRET','unclassified_error'),
])
def test_classification_never_emits_untrusted_error_text(message,category):
    result=diagnostic.safe_error(ValueError(message))
    assert result['category']==category
    assert 'SECRET' not in json.dumps(result)


def test_target_validation_reports_no_values_and_rejects_transaction_pooler(monkeypatch):
    for k in ('PGSERVICE','PGHOSTADDR','PGOPTIONS'):monkeypatch.delenv(k,raising=False)
    p={'host':'aws-0-ap-south-1.pooler.supabase.com','port':'5432',
       'user':'postgres.ublmaovyouwryajqrnwx','dbname':'postgres','password':'SECRET'}
    assert diagnostic.validate_endpoint(p)['target_parameters_valid']
    p['port']='6543'
    result=diagnostic.validate_endpoint(p)
    assert 'transaction_pooler_port_6543_not_session_port_5432' in result['reasons']
    assert 'SECRET' not in json.dumps(result)
    p['host']='SECRET.attacker.example'
    assert 'SECRET' not in json.dumps(diagnostic.validate_endpoint(p))
    assert not diagnostic.validate_endpoint(p)['target_parameters_valid']


def test_password_and_uri_hints_do_not_decode_or_print_passwords():
    assert not diagnostic.password_hints(None)['password_present']
    assert diagnostic.password_hints('[YOUR-PASSWORD]')['placeholder_detected']
    assert diagnostic.password_hints('abc%40def')['possible_double_percent_encoding']
    dsn='postgresql://postgres:SECRET@broken%xx#part@host/db'
    hints=diagnostic.format_hints(dsn)
    assert hints['malformed_percent_escape'] and hints['literal_fragment_marker']
    assert hints['multiple_literal_at_signs']
    assert 'SECRET' not in json.dumps(hints)
