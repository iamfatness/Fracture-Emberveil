param([ValidateSet('staging','production')]$Environment='staging',[switch]$Publish)
$ErrorActionPreference='Stop'
Push-Location "$PSScriptRoot/../Ops"
try {
    if($Publish) {
        if($Environment -ne 'production'){throw 'Staging is local until an isolated binding and invitation are provisioned.'}
        if((gh repo view iamfatness/Fracture-Emberveil --json visibility --jq .visibility) -ne 'PRIVATE'){throw 'Private visibility required'}
        if(git status --porcelain){throw 'Commit and review changes first'}
    }
    npm ci
    if($LASTEXITCODE){throw 'Dependency install failed'}
    node smoke.mjs
    if($LASTEXITCODE){throw 'Local Worker test failed'}
    npx --no-install wrangler deploy --env $Environment --dry-run
    if($LASTEXITCODE){throw 'Worker validation failed'}
    if($Publish){
        $names=npx --no-install wrangler secret list --env production --format json | ConvertFrom-Json
        if($LASTEXITCODE -or 'INVITE' -notin $names.name){throw 'Existing INVITE required'}
        npx --no-install wrangler deploy --env production --keep-vars
        if($LASTEXITCODE){throw 'Deployment failed'}
    }
} finally { Pop-Location }
