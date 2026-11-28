<#
.SYNOPSIS
    INSIGHT Font Library Installer - Automated Build Pipeline
.DESCRIPTION
    Autonomous, non-destructive build script that parses the font library,
    validates Windows Core/FOD baselines, stages approved font payloads,
    and compiles a standalone single-file installer using Inno Setup 7.
#>

[CmdletBinding()]
param(
    [switch]$Production,
    [switch]$SkipHash
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

$ProjectRoot = $PSScriptRoot
$FontsDir = Join-Path $ProjectRoot "Fonts"
$BuildDir = Join-Path $ProjectRoot "Build"
$OutputDir = Join-Path $ProjectRoot "Output"
$DataDir = Join-Path $ProjectRoot "Data"
$ReportsDir = Join-Path $ProjectRoot "Reports"
$DocsDir = Join-Path $ProjectRoot "Docs"
$CompilerPath = "C:\Program Files\Inno Setup 7\ISCC.exe"

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "    INSIGHT Font Suite - Automated Build Pipeline (v2.0)    " -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Project Root: $ProjectRoot"

# 1. Verify Compiler
if (-not (Test-Path -LiteralPath $CompilerPath)) {
    throw "Fatal: Inno Setup 7 compiler not found at '$CompilerPath'"
}
$CompilerVer = & $CompilerPath --version
Write-Host "Compiler: Inno Setup $CompilerVer ($CompilerPath)" -ForegroundColor Green

# 2. Verify Python
$PythonVer = python --version
Write-Host "Python: $PythonVer" -ForegroundColor Green

# 3. Execute Analysis & Staging
Write-Host "`nStep 1: Running Forensic Font Analysis & Baseline Validation..." -ForegroundColor Yellow
$ForensicScript = Join-Path $ProjectRoot "Tools\execute_forensic_pipeline.py"
if (Test-Path $ForensicScript) {
    python $ForensicScript
} else {
    Write-Warning "Forensic pipeline script not found, using cached reports."
}

# 4. Advanced Forensics & Staging
Write-Host "`nStep 2: Staging Payload and Generating Manifest..." -ForegroundColor Yellow
$StagingScript = Join-Path $ProjectRoot "Tools\advanced_forensics_and_staging.py"
if (Test-Path $StagingScript) {
    python $StagingScript
}

# 5. Generate Inno Setup Script
Write-Host "`nStep 3: Generating Optimized Inno Setup Script..." -ForegroundColor Yellow
$GeneratorScript = Join-Path $ProjectRoot "Tools\generate_inno_script.py"
python $GeneratorScript

$IssFile = Join-Path $BuildDir "Installer\Insight_Font_Installer.iss"
if (-not (Test-Path $IssFile)) {
    throw "Fatal: Generated Inno Setup script '$IssFile' not found."
}

# 6. Compile Installer
Write-Host "`nStep 4: Compiling Installer with Inno Setup 7..." -ForegroundColor Yellow
$BuildStart = Get-Date
& $CompilerPath $IssFile
$BuildEnd = Get-Date
$Duration = $BuildEnd - $BuildStart
Write-Host ("Compilation completed in {0:N1} seconds." -f $Duration.TotalSeconds) -ForegroundColor Green

# 7. Output Verification
$FinalExe = Join-Path $OutputDir "Insight_Font_Suite.exe"
if (-not (Test-Path $FinalExe)) {
    $FinalExe = Join-Path $OutputDir "Insight_Font_Installer.exe"
}
if (-not (Test-Path $FinalExe)) {
    throw "Fatal: Compiled installer not found at '$FinalExe'"
}

$FinalSize = (Get-Item $FinalExe).Length
$FinalHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $FinalExe).Hash
Set-Content -LiteralPath "$FinalExe.sha256" -Value $FinalHash -Encoding ASCII

Write-Host "`nFinal Production Deliverable Generated:" -ForegroundColor Green
Write-Host "  Path:   $FinalExe"
Write-Host ("  Size:   {0:N2} MB ({1} bytes)" -f ($FinalSize / 1MB), $FinalSize)
Write-Host "  SHA256: $FinalHash"

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "  BUILD COMPLETED SUCCESSFULLY!                             " -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
