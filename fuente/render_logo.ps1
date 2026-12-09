param([string]$query = "", [string]$out)
$edge = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
$prof = Join-Path $env:TEMP ("edgeprof_" + [guid]::NewGuid().ToString("N"))
$tmp = "$out.dom.txt"
$args = @("--headless=new","--disable-gpu-sandbox","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--user-data-dir=$prof","--virtual-time-budget=8000","--dump-dom","http://127.0.0.1:8799/logo3d.html?$query")
Start-Process -FilePath $edge -ArgumentList $args -Wait -NoNewWindow -RedirectStandardOutput $tmp -RedirectStandardError "$tmp.err"
Remove-Item -Recurse -Force $prof -ErrorAction SilentlyContinue
$m = [regex]::Match((Get-Content $tmp -Raw), "data:image/png;base64,([A-Za-z0-9+/=]+)")
if ($m.Success) { [IO.File]::WriteAllBytes($out, [Convert]::FromBase64String($m.Groups[1].Value)); "ok $out" } else { "sin imagen" }
Remove-Item $tmp, "$tmp.err" -ErrorAction SilentlyContinue
