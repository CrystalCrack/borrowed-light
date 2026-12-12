param(
    [string]$PythonPath = '',
    [switch]$Install,
    [switch]$Preview,
    [switch]$HD,
    [switch]$Bilibili,
    [switch]$Rescore,
    [string]$OutputPath = ''
)
$ErrorActionPreference = 'Stop'
$oldPath = $env:PYTHONPATH
$oldUtf8 = $env:PYTHONUTF8
$oldBytecode = $env:PYTHONDONTWRITEBYTECODE
Push-Location -LiteralPath $PSScriptRoot
try {
    if (-not $PythonPath) {
        $runtime = Join-Path $HOME '.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
        if (Test-Path -LiteralPath '.venv\Scripts\python.exe') {
            $PythonPath = (Resolve-Path -LiteralPath '.venv\Scripts\python.exe').Path
        } elseif (Test-Path -LiteralPath $runtime) {
            $PythonPath = $runtime
        } else { $PythonPath = 'python' }
    }
    function Invoke-RenderPython {
        & $PythonPath @args
        if ($LASTEXITCODE -ne 0) { throw "Python returned $LASTEXITCODE" }
    }
    $env:PYTHONUTF8 = '1'
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:PYTHONPATH = (Join-Path $PSScriptRoot 'work\lib') + [IO.Path]::PathSeparator + $oldPath
    if ($Install) {
        Invoke-RenderPython -m pip install --disable-pip-version-check --target work/lib -r requirements.txt
    }
    if ($HD -and $Bilibili -and -not $Preview) {
        Get-Command ffmpeg -ErrorAction Stop | Out-Null
        $master = Join-Path (Split-Path -Parent $PSScriptRoot) 'Borrowed-Light-Bilibili-4K.mp4'
        if ($Rescore) { throw 'Render the 4K version with the updated score before making a 1080p copy.' }
        if (-not (Test-Path -LiteralPath $master -PathType Leaf)) { throw "Run .\build.ps1 -Bilibili to create $master first." }
        if (-not $OutputPath) {
            $OutputPath = Join-Path $PSScriptRoot 'render\Borrowed-Light-Bilibili-1080p.mp4'
        }
        $folder = Split-Path -Parent $OutputPath
        if ($folder) { [System.IO.Directory]::CreateDirectory($ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($folder)) | Out-Null }
        $encode = @(
            '-v','error','-nostdin','-n','-i',$master,'-map','0:v:0','-map','0:a:0',
            '-vf','scale=1920:1080:flags=lanczos,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
            '-c:v','libx264','-preset','fast','-threads','12','-profile:v','high','-level:v','4.1',
            '-crf','18','-maxrate','16M','-bufsize','24M','-g','96',
            '-x264-params','aq-mode=3:aq-strength=0.85:colorprim=bt709:transfer=bt709:colormatrix=bt709',
            '-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-color_range','tv',
            '-metadata','title=借光 · Borrowed Light · 1080p 16:9','-c:a','copy',
            '-movflags','+write_colr+faststart',$OutputPath
        )
        & ffmpeg @encode
        if ($LASTEXITCODE -ne 0) { throw '1080p conversion failed' }
        Write-Host "1080p: $OutputPath"
        return
    }
    if ($Preview -and $Bilibili) {
        Invoke-RenderPython src/bilibili.py --preview
        return
    }
    if ($Preview) {
        $shots = '1.25,3.5,5.4,9,31,42,70,96,104,124,145,183,214,228,251,267'
        Invoke-RenderPython src/film.py --preview $shots
        Invoke-RenderPython src/check.py $shots 480 4
        Write-Host 'Preview: work/overview.jpg'
        return
    }
    Get-Command ffmpeg -ErrorAction Stop | Out-Null
    $mix = 'assets/Borrowed-Light-Score.m4a'
    if ($Rescore -or -not (Test-Path -LiteralPath $mix) -or ($HD -and -not (Test-Path -LiteralPath 'work/score.wav'))) {
        Invoke-RenderPython src/music.py
        $mix = 'work/score.m4a'
        & ffmpeg -v error -y -i work/score.wav -af 'volume=-1.35dB' -c:a aac -b:a 256k -ar 48000 $mix
        if ($LASTEXITCODE -ne 0) { throw 'Audio encode failed' }
    }
    if ($HD) {
        Invoke-RenderPython src/film.py --out picture.mp4
        Invoke-RenderPython src/finish.py --compact
        Invoke-RenderPython src/beat_preview.py
        Invoke-RenderPython src/cover.py
        Write-Host 'HD and review clips: render/'
    } else {
        $stem = if ($Bilibili) { 'Borrowed-Light-Bilibili-4K' } else { 'Borrowed-Light-4K' }
        $scriptPath = if ($Bilibili) { 'src/bilibili.py' } else { 'src/uhd.py' }
        if (-not $OutputPath) {
            $OutputPath = Join-Path (Split-Path -Parent $PSScriptRoot) ($stem + '.mp4')
            if (Test-Path -LiteralPath $OutputPath) {
                $OutputPath = Join-Path $PSScriptRoot ('render\' + $stem + '-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.mp4')
            }
        }
        Invoke-RenderPython $scriptPath --output $OutputPath --mix $mix
        Write-Host "4K UHD: $OutputPath"
    }
} finally {
    $env:PYTHONPATH = $oldPath
    $env:PYTHONUTF8 = $oldUtf8
    $env:PYTHONDONTWRITEBYTECODE = $oldBytecode
    Pop-Location
}
