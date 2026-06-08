# render.ps1
# Renderiza los 4 scripts de Manim y copia los MP4 a presentation/animations/
# Ejecutar desde la carpeta presentation/manim/
#
# Requisitos:
#   pip install manim
#   (La primera ejecucion puede tardar unos minutos por instalacion de LaTeX/Cairo)
#
# Uso:
#   cd presentation\manim
#   .\render.ps1

$ErrorActionPreference = "Stop"

$scenes = @(
    [PSCustomObject]@{ Script = "01_voxelizacion.py"; Scene = "VoxelizacionScene";    Out = "01_voxelizacion.mp4" },
    [PSCustomObject]@{ Script = "02_ndt.py";          Scene = "NDTScene";             Out = "02_ndt.mp4"          },
    [PSCustomObject]@{ Script = "03_deteccion_dinamica.py"; Scene = "DeteccionDinamicaScene"; Out = "03_deteccion_dinamica.mp4" },
    [PSCustomObject]@{ Script = "04_ocultos.py";      Scene = "OcultosScene";         Out = "04_ocultos.mp4"      }
)

$animDir = "..\animations"
if (-not (Test-Path $animDir)) {
    New-Item -ItemType Directory -Path $animDir | Out-Null
}

foreach ($item in $scenes) {
    Write-Host "`n==> Renderizando $($item.Script) ..." -ForegroundColor Cyan
    manim -qh $item.Script $item.Scene

    # Manim guarda en media/videos/<nombre_script_sin_ext>/<calidad>/<Scene>.mp4
    $scriptBase = [System.IO.Path]::GetFileNameWithoutExtension($item.Script)
    $src = "media\videos\$scriptBase\1080p60\$($item.Scene).mp4"

    if (Test-Path $src) {
        $dest = Join-Path $animDir $item.Out
        Copy-Item $src $dest -Force
        Write-Host "    OK -> $dest" -ForegroundColor Green
    } else {
        Write-Host "    ERROR: no encontrado $src" -ForegroundColor Red
        Write-Host "    Busca el MP4 en: $(Get-Location)\media\" -ForegroundColor Yellow
    }
}

Write-Host "`nListo. Abre presentation\index.html en tu navegador." -ForegroundColor Green
