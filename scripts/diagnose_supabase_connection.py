"""Standalone user-run read-only diagnostics. Never emits raw exception text/DSNs.

Network probes send only PostgreSQL SSLRequest + verified TLS. Authentication is
attempted only at the authorized project endpoint. No migration code is imported.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import socket
import ssl
import struct
import sys
import time

import psycopg
from psycopg.conninfo import conninfo_to_dict

TARGET='ublmaovyouwryajqrnwx'
VARIABLE='PLATECOACH_MIGRATION_DATABASE_URL'


def emit(stage, **details):
    # Only controlled labels/booleans/numbers are passed, never configuration values.
    print(json.dumps({'stage':stage, **details}, sort_keys=True),flush=True)


def format_hints(dsn):
    uri=dsn.startswith(('postgres://','postgresql://'))
    return {
        'format':'postgresql_uri' if uri else 'libpq_keyword_format',
        'surrounding_whitespace':dsn!=dsn.strip(),
        'literal_fragment_marker':uri and '#' in dsn,
        'multiple_literal_at_signs':uri and dsn.count('@')>1,
        'malformed_percent_escape':uri and bool(re.search(r'%(?![0-9a-fA-F]{2})',dsn)),
    }


def password_hints(password):
    # Encoding cannot be conclusively diagnosed without knowing the intended
    # password. These flags are hints, never proposed corrections to credentials.
    value=password or ''
    return {
        'password_present':bool(value),
        'placeholder_detected':bool(re.fullmatch(r'(?i)(\[.*password.*\]|<.*password.*>|your[_-]?(database[_-]?)?password|replace[_-]?me)',value)),
        'possible_double_percent_encoding':bool(re.search(r'%[a-fA-F0-9]{2}',value)),
        'surrounding_password_whitespace':value!=value.strip(),
        'looks_like_api_key':value.startswith(('sb_secret_','sb_publishable_','eyJ')),
    }


def safe_error(error):
    """Allowlist classification instead of risky blacklist redaction.

    Even malformed URLs can put passwords in a hostname, username, quoted error,
    certificate path or arbitrary server detail. None of that text is emitted.
    """
    messages=[]; current=error; seen=set()
    while current is not None and id(current) not in seen and len(seen)<4:
        seen.add(id(current)); messages.append(str(current).lower())
        current=current.__cause__ or current.__context__
    text=' '.join(messages)
    state=getattr(error,'sqlstate',None)
    state=state if isinstance(state,str) and re.fullmatch('[A-Z0-9]{5}',state) else None
    category='unclassified_error'
    hint='No raw text was emitted. Review the failing stage and numeric codes locally.'
    rules=[
        (('invalid percent', 'invalid uri', 'missing "="', 'invalid connection option'), 'connection_parse_error', 'Check URI escaping or libpq keyword quoting; never paste the DSN into diagnostic reports.'),
        (('tenant or user not found','tenant not found'), 'pooler_tenant_or_user_not_found', 'Check the dashboard session-pooler hostname/region and postgres.<project-ref> username.'),
        (('no password supplied','password is required'), 'password_missing', 'Provide the database password in the process connection variable; this script does not read password files.'),
        (('password authentication failed','invalid password'), 'password_authentication_failed', 'Check the project database password, project reference and username; URI reserved characters must be percent-encoded once.'),
        (('certificate verify failed','certificate verification failed','self-signed certificate','unable to get local issuer'), 'certificate_verification_failed', 'Check the trusted CA chain used by the failing client. Supply the correct CA file if needed; keep verify-full enabled.'),
        (('does not match host name','hostname mismatch','ip address mismatch'), 'certificate_hostname_mismatch', 'Use the exact dashboard hostname, not an IP address or alias; verify-full remains required.'),
        (('root certificate file','sslrootcert','could not load root certificate'), 'root_certificate_configuration', 'Check the configured CA file or libpq system CA support. Python SSL and libpq can use different trust stores.'),
        (('private key file','client certificate','could not load certificate'), 'client_certificate_configuration', 'Check whether unintended client-certificate options or PGSSL environment settings are present; paths and keys are not printed.'),
        (('server does not support ssl','server refused ssl'), 'server_refused_tls', 'The endpoint did not accept PostgreSQL TLS negotiation. Check the hostname and port; do not disable TLS.'),
        (('ssl error','tls alert','ssl negotiation','ssl connection has been closed'), 'tls_negotiation_failed', 'TLS could not complete on this PostgreSQL endpoint; inspect the safe SSL reason/code and endpoint selection without reducing verification.'),
        (('could not translate host name','getaddrinfo failed','name or service not known','nodename nor servname'), 'dns_resolution_failed', 'Check the exact pooler hostname and local DNS/network access.'),
        (('connection refused','actively refused'), 'tcp_connection_refused', 'Check the endpoint port and network/firewall path.'),
        (('timeout expired','timed out','connection timeout'), 'connection_timeout', 'Check DNS address families, routing, firewall/VPN and endpoint availability.'),
        (('network is unreachable','no route to host'), 'network_route_unavailable', 'Check routing and IPv4/IPv6 availability for the configured endpoint.'),
        (('permission denied','access permissions'), 'local_or_server_access_denied', 'Check local firewall/application restrictions or server access policy; do not disable protections automatically.'),
        (('maxclients','max client','too many connections'), 'connection_capacity', 'The endpoint reports a connection-capacity limit; do not change plans automatically.'),
        (('no pg_hba.conf entry','not allowed'), 'server_access_rejected', 'Check server/network access restrictions and the exact project endpoint.'),
    ]
    for needles,label,advice in rules:
        if any(needle in text for needle in needles):category=label;hint=advice;break
    if state=='28P01':category='password_authentication_failed';hint=rules[3][2]
    elif state=='28000' and category=='unclassified_error':category='authentication_rejected'
    elif state=='3D000':category='database_not_found'
    elif state=='42501':category='read_only_identity_query_permission_denied'
    elif state=='53300':category='connection_capacity'
    elif state=='57P03':category='server_not_ready'
    if isinstance(error,ssl.SSLCertVerificationError):category='certificate_verification_failed'
    if isinstance(error,(TimeoutError,socket.timeout)):category='connection_timeout'
    if isinstance(error,FileNotFoundError):category='local_certificate_or_configuration_file_missing'
    if isinstance(error,UnicodeError):category='invalid_character_encoding'
    allowed_types={'OperationalError','ProgrammingError','InterfaceError','InvalidPassword','InvalidAuthorizationSpecification',
                   'SSLError','SSLCertVerificationError','TimeoutError','OSError','FileNotFoundError','PermissionError',
                   'gaierror','ValueError','UnicodeDecodeError','UnicodeEncodeError'}
    typename=type(error).__name__
    result={'category':category,'exception_type':typename if typename in allowed_types else 'other',
            'sqlstate':state,'hint':hint}
    certificate_signals={
        'certificate_hostname_mismatch':('hostname mismatch','does not match host name','ip address mismatch'),
        'certificate_expired':('certificate has expired','certificate expired'),
        'certificate_issuer_untrusted':('unable to get local issuer','self-signed certificate','unable to verify the first certificate'),
    }
    for label,needles in certificate_signals.items():
        if any(needle in text for needle in needles):result[label]=True
    if isinstance(error,ssl.SSLError):
        reason=getattr(error,'reason',None)
        if isinstance(reason,str) and re.fullmatch('[A-Z0-9_]{1,100}',reason):result['openssl_reason']=reason
    for attr in ('errno','winerror','verify_code'):
        number=getattr(error,attr,None)
        if isinstance(number,int):result[attr]=number
    return result


def validate_endpoint(p):
    host=p.get('host','').lower()
    direct=host==f'db.{TARGET}.supabase.co'
    pooler=bool(re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)*\.pooler\.supabase\.com',host))
    expected_user='postgres' if direct else f'postgres.{TARGET}'
    reasons=[]
    if not (direct or pooler):reasons.append('hostname_not_an_authorized_direct_or_pooler_endpoint')
    if p.get('user')!=expected_user:reasons.append('username_or_project_reference_mismatch')
    if p.get('port','5432')!='5432':
        reasons.append('transaction_pooler_port_6543_not_session_port_5432' if p.get('port')=='6543' else 'unexpected_port')
    if p.get('dbname')!='postgres':reasons.append('database_must_be_postgres')
    if any(p.get(k) for k in ('service','hostaddr','options')):reasons.append('connection_indirection_not_supported')
    if any(os.environ.get(k) for k in ('PGSERVICE','PGHOSTADDR','PGOPTIONS')):reasons.append('libpq_environment_indirection_present')
    return {'endpoint_kind':'direct' if direct else 'session_pooler' if pooler else 'unrecognized',
            'expected_project_ref':TARGET,'session_port_5432':p.get('port','5432')=='5432',
            'target_parameters_valid':not reasons,'reasons':reasons}


def network_probe(host, port, ca):
    try:
        addresses=list(dict.fromkeys(socket.getaddrinfo(host,port,type=socket.SOCK_STREAM)))
    except Exception as error:
        emit('dns',ok=False,**safe_error(error));return False
    emit('dns',ok=True,ipv4_addresses=sum(a[0]==socket.AF_INET for a in addresses),
         ipv6_addresses=sum(a[0]==socket.AF_INET6 for a in addresses))
    tcp_ok=False
    for family,kind,protocol,_,address in addresses[:6]:
        started=time.monotonic()
        try:
            with socket.socket(family,kind,protocol) as sock:
                sock.settimeout(5);sock.connect(address);tcp_ok=True
                emit('tcp',ok=True,family='IPv6' if family==socket.AF_INET6 else 'IPv4',
                     elapsed_ms=round((time.monotonic()-started)*1000))
                # PostgreSQL SSLRequest, not a direct HTTPS-style TLS ClientHello.
                sock.sendall(struct.pack('!II',8,80877103))
                response=sock.recv(1)
                if response!=b'S':
                    emit('tls_python',ok=False,category='postgresql_sslrequest_rejected' if response==b'N' else 'unexpected_postgresql_ssl_response')
                    break
                context=ssl.create_default_context(cafile=None if ca=='system' else ca)
                # Default context enforces CERT_REQUIRED and hostname validation.
                with context.wrap_socket(sock,server_hostname=host) as tls:
                    emit('tls_python',ok=True,protocol=tls.version(),hostname_verified=True,
                         trust_store='python_system' if ca=='system' else 'specified_ca_file')
                break
        except Exception as error:
            emit('tls_python' if tcp_ok else 'tcp',ok=False,
                 family='IPv6' if family==socket.AF_INET6 else 'IPv4',**safe_error(error))
            if tcp_ok:break
    # Python's trust store is independent of libpq's; a verified libpq attempt
    # still follows even if the Python TLS probe could not validate its CA chain.
    return tcp_ok


def main():
    dsn=os.environ.get(VARIABLE)
    if not dsn:
        emit('environment',ok=False,category='migration_variable_absent');return 2
    emit('format',**format_hints(dsn))
    try:p=conninfo_to_dict(dsn)
    except Exception as error:
        emit('parse',ok=False,**safe_error(error));return 2
    emit('parse',ok=True)
    endpoint=validate_endpoint(p);emit('endpoint',**endpoint)
    hints=password_hints(p.get('password'));emit('password_configuration',**hints)
    emit('client',psycopg_version=psycopg.__version__,libpq_version=psycopg.pq.version(),
         verification='verify-full',password_files_used=False,
         pgpassword_environment_ignored=bool(os.environ.get('PGPASSWORD')))
    if not endpoint['target_parameters_valid']:return 2
    ca=p.get('sslrootcert') or 'system'
    emit('certificate_configuration',mode='libpq_system' if ca=='system' else 'explicit_file',
         file_exists=None if ca=='system' else Path(ca).is_file(),
         note='Python SSL success does not prove libpq CA configuration; both probes verify certificates.')
    if not network_probe(p['host'],5432,ca):return 3
    if not hints['password_present'] or hints['placeholder_detected'] or hints['looks_like_api_key']:
        emit('authentication',ok=False,category='missing_placeholder_or_api_key_password',
             hint='Use the database password. Do not use a Supabase API key.');return 4
    params=dict(p)
    params.pop('hostaddr',None);params.pop('service',None)
    params.update(host=p['host'].lower(),port='5432',sslmode='verify-full',sslrootcert=ca,
                  connect_timeout='10',options='',passfile=os.devnull,
                  password=p['password'],application_name='platecoach_readonly_connection_diagnostic')
    emit('libpq_connect',attempting=True,tls_verification='verify-full',timeout_seconds=10)
    try:
        db=psycopg.connect(**params,autocommit=True)
    except Exception as error:
        emit('libpq_connect',ok=False,**safe_error(error));return 5
    emit('authentication',ok=True)
    try:
        with db:
            with db.transaction():
                db.execute('set transaction read only')
                db.execute("set local statement_timeout='5s'")
                row=db.execute("select current_database()='postgres',current_user='postgres',current_setting('server_version_num'),current_setting('transaction_read_only')").fetchone()
                tls=db.execute('select ssl from pg_stat_ssl where pid=pg_backend_pid()').fetchone()
                emit('readonly_identity',ok=True,database_matches=bool(row[0]),admin_role_matches=bool(row[1]),
                     postgres_version_num=int(row[2]),transaction_read_only=row[3]=='on',
                     server_reports_tls=bool(tls and tls[0]))
        emit('complete',ok=True,note='Verified PostgreSQL connection and read-only queries succeeded; no schema/data changes or migrations executed.')
        return 0
    except Exception as error:
        emit('readonly_identity',ok=False,**safe_error(error));return 6


def entrypoint():
    try:return main()
    except KeyboardInterrupt:
        emit('interrupted',ok=False);return 130
    except Exception as error:
        # No uncaught traceback can echo malformed credentials or a secret path.
        emit('diagnostic_internal_error',ok=False,**safe_error(error));return 7


if __name__=='__main__':
    raise SystemExit(entrypoint())
