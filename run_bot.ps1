param(
    [int]$RestartDelay = 5
)

Write-Output "Starting bot supervisor (restart delay ${RestartDelay}s). Ctrl+C to stop."
while ($true) {
    $started = Get-Date
    Write-Output "Starting bot at $started"
    & python .\bot.py
    $code = $LASTEXITCODE
    $stopped = Get-Date
    Write-Output "bot.py exited with code $code at $stopped"
    Write-Output "Restarting in ${RestartDelay}s..."
    Start-Sleep -Seconds $RestartDelay
}
