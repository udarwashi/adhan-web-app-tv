<#
  Undoes setup_autostart.ps1: stops and removes the scheduled task and the
  web-app firewall rule. Run elevated (Run as administrator).
  (Leaves the Wi-Fi category as Private -- change it back in Settings if you
  want to.)
#>

$ErrorActionPreference = 'Stop'
if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltinRole]::Administrator)) {
    Write-Host "This needs to run elevated. Right-click PowerShell, 'Run as administrator', then run this script again." -ForegroundColor Yellow
    exit 1
}

Get-ScheduledTask -TaskName "PrayerClockServer" -ErrorAction SilentlyContinue | Stop-ScheduledTask -ErrorAction SilentlyContinue
Get-ScheduledTask -TaskName "PrayerClockServer" -ErrorAction SilentlyContinue | Unregister-ScheduledTask -Confirm:$false

foreach ($name in @(
    "Prayer Clock app server (8099)",
    "Prayer Clock install bridge (DNS 53)",
    "Prayer Clock install bridge (HTTPS 443)"
)) {
    Get-NetFirewallRule -DisplayName $name -ErrorAction SilentlyContinue | Remove-NetFirewallRule
}

Write-Host "Removed the scheduled task and firewall rules. The web app no longer auto-starts."
