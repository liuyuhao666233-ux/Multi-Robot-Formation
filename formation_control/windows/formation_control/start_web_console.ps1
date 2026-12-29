param(
    [ValidateSet('multi','corridor','open')][string]$Scene = 'multi',
    [switch]$Headless
)
$ErrorActionPreference = 'Stop'
$base = 'http://127.0.0.1:8765'
function Read-State {
    try { Invoke-RestMethod -TimeoutSec 2 "$base/api/state" }
    catch { $null }
}
$live = Read-State
if ($live -and $live.status -and $live.scene) {
    Write-Host "Existing simulation: $($live.scene), $($live.status)."
    Start-Process $base
    return
}
$vmrun = 'C:\Program Files (x86)\VMware\VMware Workstation\vmrun.exe'
$vmx = 'C:\Users\lyh\Documents\Virtual Machines\UBUNTU2204\UBUNTU2204.vmx'
if (!(Test-Path $vmrun) -or !(Test-Path $vmx)) { throw 'Start UBUNTU2204 in VMware manually first.' }
$running = & $vmrun list
if ($LASTEXITCODE -ne 0) { throw 'Cannot check VMware status' }
if ($running -notcontains $vmx) {
    Write-Host 'Starting the Ubuntu 22.04 virtual machine ...'
    & $vmrun -T ws start $vmx nogui
    if ($LASTEXITCODE -ne 0) { throw 'VM did not start' }
}
$deadline = (Get-Date).AddSeconds(100)
do {
    & ssh.exe -T -o BatchMode=yes -o ConnectTimeout=3 u2204 true 2>$null
    if ($LASTEXITCODE -eq 0) { break }
    Start-Sleep -Seconds 2
} while ((Get-Date) -lt $deadline)
if ($LASTEXITCODE -ne 0) { throw 'Ubuntu SSH connection unavailable' }
$existing = Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue
if ($existing) {
    foreach ($l in $existing) {
        $p = Get-CimInstance Win32_Process -Filter "ProcessId=$($l.OwningProcess)"
        if ($p.Name -ne 'ssh.exe' -or $p.CommandLine -notmatch '127\.0\.0\.1:8765:127\.0\.0\.1:8765' -or $p.CommandLine -notmatch 'u2204') {
            throw 'Port 8765 is occupied by another application. No action was taken.'
        }
    }
    Write-Host 'Reusing the existing local SSH tunnel.'
} else {
    Start-Process ssh.exe -ArgumentList '-T -N -o BatchMode=yes -o ExitOnForwardFailure=yes -o ServerAliveInterval=15 -L 127.0.0.1:8765:127.0.0.1:8765 u2204'
}
$flag = if ($Headless) { '' } else { '--gui' }
$remote = "cd ~/formation_ws && FORMATION_SCENE=$Scene bash run_web_demo.sh $flag"
$quoted = '"'+$remote+'"'
Start-Process ssh.exe -ArgumentList "-T -o BatchMode=yes u2204 $quoted"
Write-Host "Launching Gazebo scene: $Scene"
$until = (Get-Date).AddSeconds(50)
do {
    $s = Read-State
    if ($s -and $s.status) {
        if ($s.scene -ne $Scene) { throw "Another scene is running: $($s.scene)" }
        Start-Process $base
        Write-Host "Web console: $base ($($s.status))"
        Write-Host 'Keep the SSH tunnel window open. Close the mission through the Web console.'
        return
    }
    Start-Sleep -Seconds 1
} while ((Get-Date) -lt $until)
throw 'Web console was not reachable. Check the simulation terminal and Ubuntu logs.'
