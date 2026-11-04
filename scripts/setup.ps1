# Windows (PowerShell). Run from the repo root:  .\scripts\setup.ps1
# If blocked:  Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
$ErrorActionPreference = "Stop"
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe -m ipykernel install --user --name swiftrise --display-name "SwiftRise (.venv)"
& .\.venv\Scripts\nbstripout.exe --install     # strips notebook outputs on commit (avoids merge conflicts)
Write-Host "Done. In VS Code: Select Kernel -> Python Environments -> .venv"
