[CmdletBinding()]
param(
    [string]$Python39,
    [string]$WheelCache
)
$ErrorActionPreference = 'Stop'

function Invoke-Checked {
    param([string]$Executable, [string[]]$Arguments)
    & $Executable @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Command failed with exit code ${LASTEXITCODE}: $Executable $($Arguments -join ' ')"
    }
}

$launcherArgs = @()
$basePython = $Python39
if (-not $basePython) {
    $launcher = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($launcher) {
        # The launcher can be present without a registered Python installation.
        $probe = Start-Process -FilePath $launcher.Source -ArgumentList @('-3.9-64', '-V') -WindowStyle Hidden -Wait -PassThru
        if ($probe.ExitCode -eq 0) {
            $basePython = $launcher.Source
            $launcherArgs = @('-3.9-64')
        }
    }
}
if (-not $basePython) {
    $basePython = @(
        (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python39\python.exe')
        (Join-Path $env:ProgramFiles 'Python39\python.exe')
    ) | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
}
if (-not $basePython) {
    throw 'Install Python 3.9 x64, or pass -Python39 with the full path to python.exe.'
}

Invoke-Checked $basePython ($launcherArgs + @('-c', "import sys, struct; assert sys.version_info[:2] == (3, 9) and struct.calcsize('P') == 8, 'Python 3.9 x64 is required'"))
Invoke-Checked $basePython ($launcherArgs + @('-m', 'venv', (Join-Path $PSScriptRoot '.venv')))
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
$requirements = Join-Path $PSScriptRoot 'requirements-windows.txt'
$pipArgs = @('-m', 'pip', 'install', '--only-binary=:all:', '-r', $requirements)

if ($WheelCache) {
    $cache = (Resolve-Path -LiteralPath $WheelCache).Path
    Invoke-Checked $python ($pipArgs + @('--no-index', '--find-links', $cache))
} else {
    Invoke-Checked $python @('-m', 'pip', 'install', '--no-deps', '--only-binary=:all:', '--index-url', 'https://download.pytorch.org/whl/cu116', 'torch==1.12.1+cu116')
    Invoke-Checked $python $pipArgs
}
Invoke-Checked $python @('-m', 'pip', 'check')
Invoke-Checked $python @('-c', "import sys, igl, scipy, torch; print(sys.executable); print('PyTorch', torch.__version__, '| CUDA available:', torch.cuda.is_available())")
