param()
$ErrorActionPreference = 'Stop'
$adminUrl = $env:DATABASE_URL
$readerUrl = $env:RECOMMENDER_DATABASE_URL
if ([string]::IsNullOrWhiteSpace($adminUrl) -or [string]::IsNullOrWhiteSpace($readerUrl)) {
  throw 'Set DATABASE_URL (local catalog auditor) and RECOMMENDER_DATABASE_URL (restricted runtime role) to disposable local databases.'
}
foreach ($value in @($adminUrl, $readerUrl)) {
  $uri = [Uri]$value
  if ($uri.Host -notin @('localhost', '127.0.0.1', '::1')) { throw 'Security audit runner accepts local database hosts only; remote/provider databases are out of M0 scope.' }
}
$psql = Get-Command psql -ErrorAction SilentlyContinue
if (-not $psql) { throw 'psql was not found. Install/use the approved local PostgreSQL toolchain; no remote database will be used.' }
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
& $psql.Source $adminUrl --set ON_ERROR_STOP=1 --file (Join-Path $repo 'backend\security\recommender_role_audit.sql')
if ($LASTEXITCODE -ne 0) { throw "Role catalog audit failed with exit code $LASTEXITCODE." }
& $psql.Source $readerUrl --set ON_ERROR_STOP=1 --file (Join-Path $repo 'backend\security\recommender_denied_queries.sql')
if ($LASTEXITCODE -ne 0) { throw "Denied-query tests failed with exit code $LASTEXITCODE." }
Write-Output 'Recommender role audit and denied-query SQL completed successfully.'
