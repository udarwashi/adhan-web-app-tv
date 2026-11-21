<#
  Run this ONCE, from an Administrator PowerShell window
  (Start -> type PowerShell -> right-click -> "Run as administrator").

  It makes the Prayer Clock web app start automatically and stay reachable
  from your TV. All changes are narrow and reversible (see
  remove_autostart.ps1 to undo):

   1. Sets your Wi-Fi network category to Private (Windows had it as
      Public, which blocks the firewall rule below). Private is the normal
      setting for a home network.

   2. Adds a Windows Firewall rule allowing inbound TCP 8099 (the web app)
      on the Private profile only.

   3. Registers a Task Scheduler entry that starts server\app_server.py,
      hidden, whenever you log in -- so the TV tile always has something to
      load from.

   4. Cleans up the old install-bridge firewall rules (ports 53/443) if
      they are still present -- those were only for the one-time install
      attempt and are no longer used.

  Nothing here touches your TV or your router.
#>

$ErrorActionPreference = 'Stop'

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$pythonw = "C:\Users\usama\AppData\Local\Programs\Python\Python311\pythonw.exe"
$script = Join-Path $here "server\app_server.py"

if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltinRole]::Administrator)) {
    Write-Host "This needs to run elevated. Right-click PowerShell, 'Run as administrator', then run this script again." -ForegroundColor Yellow
    exit 1
}

# 1) Network category -> Private
$prof = Get-NetConnectionProfile -InterfaceAlias Wi-Fi -ErrorAction SilentlyContinue
if ($prof -and $prof.NetworkCategory -ne 'Private') {
    Set-NetConnectionProfile -InterfaceAlias Wi-Fi -NetworkCategory Private
    Write-Host "Changed Wi-Fi network '$($prof.Name)' from Public to Private."
} else {
    Write-Host "Wi-Fi network category already Private (or not found)."
}

# 2) Firewall rule for the web app
$ruleName = "Prayer Clock app server (8099)"
if (Get-NetFirewallRule -DisplayName $ruleName -ErrorAction SilentlyContinue) {
    Write-Host "Firewall rule '$ruleName' already exists."
} else {
    New-NetFirewallRule -DisplayName $ruleName `
        -Direction Inbound -Protocol TCP -LocalPort 8099 `
        -Action Allow -Profile Private | Out-Null
    Write-Host "Added firewall rule: inbound TCP 8099, Private profile only."
}

# 3) Scheduled task: start the web app, hidden, at logon
$taskName = "PrayerClockServer"
$action = New-ScheduledTaskAction -Execute $pythonw -Argument "`"$script`"" -WorkingDirectory $here
# Task Scheduler needs the full account name (COMPUTER\user), not just "user"
$me = [Security.Principal.WindowsIdentity]::GetCurrent().Name
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $me
$principal = New-ScheduledTaskPrincipal -UserId $me -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Days 0)
if (Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue) {
    Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
    Write-Host "Replaced existing '$taskName' task."
}
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Principal $principal -Settings $settings `
    -Description "Serves the Prayer Clock TV app on port 8099 while this account is logged in." | Out-Null
Write-Host "Registered scheduled task '$taskName' (starts at login)."

# 4) Remove orphaned install-bridge firewall rules (ports 53/443)
foreach ($old in @("Prayer Clock install bridge (DNS 53)", "Prayer Clock install bridge (HTTPS 443)")) {
    $r = Get-NetFirewallRule -DisplayName $old -ErrorAction SilentlyContinue
    if ($r) { $r | Remove-NetFirewallRule; Write-Host "Removed old rule: $old" }
}

# Start it now. Stop any copy already running by hand first, so the task's
# copy can take port 8099 (otherwise it would exit with "port in use").
Get-CimInstance Win32_Process -Filter "Name like 'python%'" |
    Where-Object { $_.CommandLine -match 'app_server\.py' } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force; Write-Host "Stopped running server (pid $($_.ProcessId))." }
Start-Sleep -Milliseconds 700
Start-ScheduledTask -TaskName $taskName
Start-Sleep -Seconds 1
$info = Get-ScheduledTask -TaskName $taskName | Get-ScheduledTaskInfo
$state = (Get-ScheduledTask -TaskName $taskName).State
if ($state -eq 'Running' -or $info.LastTaskResult -eq 0 -or $info.LastTaskResult -eq 267009) {
    Write-Host "Server task is $state - OK."   # 267009 = 0x41301 = 'task is currently running'
} else {
    Write-Host "Task state: $state, last result: $($info.LastTaskResult) - something went wrong." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Done. The web app is running at http://192.168.100.4:8099/" -ForegroundColor Green
Write-Host "Open that in a browser on this PC or your phone to test it."
