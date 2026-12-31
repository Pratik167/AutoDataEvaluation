param([string]$Compiler = "ISCC.exe")
$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot
$runtime = "build/runtime/cpython-3.13.17-windows-x86_64-none"
if (!(Test-Path "$runtime/python.exe")) {
    uv python install 3.13.17 --no-bin --install-dir build/runtime --cache-dir build/cache
    if ($LASTEXITCODE) { throw "Python download failed" }
}
uv pip install --python "$runtime/python.exe" --target "$runtime/Lib/site-packages" --cache-dir build/cache -r requirements.txt
if ($LASTEXITCODE) { throw "Dependency installation failed" }
Copy-Item "$runtime/Lib/site-packages/share" -Destination $runtime -Recurse -Force
$cli = "https://github.com/openai/codex/releases/download/rust-v0.164.0/codex-x86_64-pc-windows-msvc.exe.zip"
if (!(Test-Path build/codex.zip)) {
    Invoke-WebRequest $cli -OutFile build/codex.zip
}
if ((Get-FileHash build/codex.zip).Hash -ne "349827EF53A06A27C7AD9F93AD97A5AC019B0975ED7AB669F73BB0DECCD7B4FA") {
    throw "Unexpected Codex download hash"
}
if (!(Test-Path build/codex/codex.exe)) {
    Expand-Archive build/codex.zip -DestinationPath build/codex
    Rename-Item build/codex/codex-x86_64-pc-windows-msvc.exe codex.exe
}
Invoke-WebRequest "https://raw.githubusercontent.com/openai/codex/rust-v0.164.0/LICENSE" -OutFile build/codex/LICENSE.txt
& "$runtime/python.exe" -s -c "import app, nbconvert, sklearn, ipykernel, matplotlib, openpyxl, xlrd; nbconvert.HTMLExporter()"
if ($LASTEXITCODE) { throw "Import check failed" }
& $Compiler /Q installer.iss
if ($LASTEXITCODE) { throw "Installer compilation failed" }
