# Standalone read-only PostgreSQL connection diagnostic

Run from the PowerShell process that already contains `PLATECOACH_MIGRATION_DATABASE_URL`:

```powershell
Set-Location 'C:\Users\sinha\OneDrive\Desktop\_Hub\PROJECTS\platecoach'
& '.\backend\.venv\Scripts\python.exe' '.\scripts\diagnose_supabase_connection.py'
```

The agent did not execute this diagnostic against the configured connection. Ten offline synthetic parser/sanitization/target-guard tests passed. No actual connection failure is diagnosed until the owner runs it locally.

Output is one JSON object per stage:

1. Format hints (URI versus keyword syntax; malformed percent escapes, literal fragment/multiple at-sign markers). No connection values are echoed.
2. libpq parser result; endpoint type, expected project reference, session-port check and username/database/indirection validity. The target must be the known project via a direct Supabase endpoint or official session pooler on 5432. 6543 is identified as transaction pooling and rejected for this deployment flow.
3. Password presence, placeholder/API-key and possible double-percent-encoding hints, without value or length. A percent-like sequence may be intentional; no automatic correction or conclusive password claim is made.
4. Psycopg/libpq versions and CA configuration mode/file-existence flag, without printing certificate paths.
5. DNS address-family counts and bounded TCP probes, without emitting resolved IPs, username or password-contaminated malformed hostnames.
6. PostgreSQL SSLRequest followed by Python TLS certificate/hostname verification. Python system trust and libpq system CA configuration can differ. A failed Python TLS probe does not cause an insecure retry; an independent libpq verify-full attempt can still diagnose its own trust store.
7. psycopg/libpq verify-full connection and authentication, with a ten-second connection timeout. Password files are disabled for this diagnostic; the password must be in the specified process variable. PGPASSWORD is reported as ignored, never read into output.
8. On success, only a read-only transaction containing identity/version/TLS SELECTs, a local statement timeout and no user/catalogue queries or writes.

Failure output uses allowlisted categories and hints, sanitized SQLSTATE, exception type, OS errno/winerror, certificate verification code and OpenSSL reason where available. Raw server/libpq exception text, traceback, SQL DETAIL, certificate subjects/paths and connection strings are never printed. This is stricter than fragile password-string replacement, which can miss malformed-URI secrets embedded in hostname/error fields. Unclassified errors still include a safe stage/type/code; their raw message is deliberately withheld.

Examples of actionable categories: pooler tenant/user mismatch, missing password, password authentication failed, DNS failure, TCP refusal/timeout, root-CA configuration, certificate verification/hostname mismatch/expiry, SSLRequest rejection, client-certificate configuration, server access restrictions and capacity/not-ready responses. `28P01` identifies password authentication failure; it does not prove whether the cause is wrong password, encoding, user or project. URI passwords containing reserved characters must be encoded once; keyword connection strings follow libpq quoting instead. Do not paste a real connection URL into chat or logs while debugging.

No TLS setting is weakened: psycopg forces verify-full and Python uses a default certificate-required context with hostname verification. No migrations, Auth users, publication, infrastructure installation or project settings change is performed. Exit 0 means verified connection plus read-only queries succeeded; other exits identify configuration (2), network (3), password configuration (4), connection/auth/TLS (5), read-only query (6), internal (7), or interruption (130). The existing migration deployment script is unchanged.
