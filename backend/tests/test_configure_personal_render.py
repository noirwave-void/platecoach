"""Private setup failure reports must identify the stage without echoing secrets."""
import importlib.util
from pathlib import Path
import psycopg
import requests

PATH=Path(__file__).resolve().parents[2]/'scripts/configure_personal_render.py'
spec=importlib.util.spec_from_file_location('configure_personal_render',PATH)
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

def test_sanitized_failure_stage_and_categories():
    module.at('restricted nutrition-writer connection and identity')
    secret='postgresql://secret:password@private-host/postgres'
    for error,category in ((ValueError(secret),'invalid_local_configuration'),
            (RuntimeError(secret),'unexpected_error'),
            (requests.Timeout(secret),'http_timeout'),(psycopg.OperationalError(secret),'unclassified_error')):
        report=module.sanitized(error)
        assert report['stage']=='restricted nutrition-writer connection and identity'
        assert report['category']==category
        assert secret not in str(report)

def test_existing_public_frontend_key_is_reused_only_for_target(tmp_path):
    path=tmp_path/'.env.local'
    path.write_text('VITE_SUPABASE_URL=https://ublmaovyouwryajqrnwx.supabase.co\n'
                    'VITE_SUPABASE_PUBLISHABLE_KEY=sb_publishable_local_fixture\n')
    assert module.existing_publishable_key(path)=='sb_publishable_local_fixture'
    path.write_text(path.read_text().replace('ublmaovyouwryajqrnwx','wrongproject'))
    assert module.existing_publishable_key(path) is None

def test_direct_connection_failure_is_classified_without_raw_details():
    module.at('restricted nutrition-writer direct TLS and authentication')
    for raw,category in (('password authentication failed for private role','password_authentication_failed'),
                         ('certificate verify failed at private host','certificate_verification_failed'),
                         ('connection timeout expired at private host','connection_timeout')):
        report=module.sanitized(psycopg.OperationalError(raw))
        assert report['category']==category
        assert 'private' not in str(report)

def test_private_password_retries_short_and_mismatched_entries(capsys):
    valid='synthetic-private-test-value-12345'
    entries=iter(['short',valid,'mismatch',valid,valid])
    assert module.private_new_password('Test password',ask=lambda _:next(entries))==valid
    output=capsys.readouterr().out
    assert 'too short' in output and 'entries differ' in output
    assert valid not in output
