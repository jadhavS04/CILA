$ErrorActionPreference = 'Stop'
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw 'Git is required. Install Git first.' }
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { throw 'GitHub CLI (gh) is required. Install it from https://cli.github.com/.' }
gh auth status
if (-not (Test-Path '.git')) { git init -b main }
$name = git config user.name
$email = git config user.email
if (-not $name) { $name = Read-Host 'Enter the name to use for Git commits'; git config user.name $name }
if (-not $email) { $email = Read-Host 'Enter the email associated with your GitHub commits'; git config user.email $email }
git add .
git rev-parse --verify HEAD *> $null
if ($LASTEXITCODE -ne 0) { git commit -m 'Initial CILA research framework' }
gh repo create jadhavS04/CILA --public --source . --remote origin --push --description 'Collective Intelligence Learning Architecture: policy-aware multi-teacher knowledge transfer and student-model research framework.'
Write-Host 'CILA repository published. Review repository settings, branch protection, and Actions permissions.'
