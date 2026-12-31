$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if (!(Test-Path '.venv\Scripts\python.exe')) {
    python -m venv .venv
    if ($LASTEXITCODE) { throw 'Virtual environment creation failed' }
}
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
if ($LASTEXITCODE) { throw 'Dependency installation failed' }
$desktop = [Environment]::GetFolderPath('DesktopDirectory')
$shell = New-Object -ComObject WScript.Shell
$link = $shell.CreateShortcut((Join-Path $desktop 'DataNotebook.lnk'))
$link.TargetPath = Join-Path $PSScriptRoot '.venv\Scripts\pythonw.exe'
$link.Arguments = '"' + (Join-Path $PSScriptRoot 'app.py') + '"'
$link.WorkingDirectory = $PSScriptRoot
$link.Save()
Write-Host "Created DataNotebook shortcut on $desktop"
