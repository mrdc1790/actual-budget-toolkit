param(
    [Parameter(Mandatory)][string]$Config,
    [Parameter(Mandatory)][string]$Xml,
    [ValidatePattern('^\d{2}:\d{2}$')][string]$Time = '18:00'
)
$ErrorActionPreference = 'Stop'
$service = New-Object -ComObject Schedule.Service
$service.Connect()
$task = $service.NewTask(0)
$task.RegistrationInfo.Description = 'Encrypt closed Actual Desktop files to the mounted backup destination.'
$task.Settings.Enabled = $false
$task.Settings.MultipleInstances = 2
$task.Settings.StartWhenAvailable = $true
$task.Settings.ExecutionTimeLimit = 'PT1H'
$task.Principal.UserId = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
$task.Principal.LogonType = 3
$trigger = $task.Triggers.Create(3)
$trigger.DaysOfWeek = 1
$trigger.WeeksInterval = 1
$trigger.StartBoundary = "$(Get-Date -Format yyyy-MM-dd)T${Time}:00"
$action = $task.Actions.Create(0)
$action.Path = (Get-Command python.exe -CommandType Application | Select-Object -First 1).Source
$action.WorkingDirectory = $PSScriptRoot
$action.Arguments = '"{0}" "{1}"' -f (Join-Path $PSScriptRoot 'backup.py'), (Resolve-Path -LiteralPath $Config).ProviderPath
$parsed = $service.NewTask(0)
$parsed.XmlText = $task.XmlText
if ($parsed.Settings.Enabled -or $parsed.Triggers.Count -ne 1) { throw 'Invalid disabled task preview' }
[IO.File]::WriteAllText($Xml, $task.XmlText, [Text.Encoding]::Unicode)
