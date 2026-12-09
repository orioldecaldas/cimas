param([string]$url, [string]$out, [int]$w = 390, [int]$h = 844, [int]$ms = 15000)
$edge = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
$prof = Join-Path $env:TEMP ("edgeprof_" + [guid]::NewGuid().ToString("N"))
$args = @("--headless=new", "--disable-gpu-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist",
  "--user-data-dir=$prof", "--hide-scrollbars", "--window-size=$w,$h", "--virtual-time-budget=$ms", "--run-all-compositor-stages-before-draw",
  "--enable-logging=stderr", "--v=0", "--screenshot=$out", $url)
$p = Start-Process -FilePath $edge -ArgumentList $args -Wait -PassThru -RedirectStandardError "$out.log" -NoNewWindow
Select-String -Path "$out.log" -Pattern "CONSOLE|Uncaught|Error" | Select-Object -First 25 | ForEach-Object { $_.Line }
Remove-Item -Recurse -Force $prof -ErrorAction SilentlyContinue
