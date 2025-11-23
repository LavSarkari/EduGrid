Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

cd (Split-Path -Parent $MyInvocation.MyCommand.Path)

$loginBody = '{"email":"admin@college.edu","password":"admin123"}'
try {
    $login = Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8000/api/v1/auth/login/' -ContentType 'application/json' -Body $loginBody
} catch {
    Write-Host "Login failed: $($_.Exception.Message)"
    exit 1
}

$token = $login.access_token
Write-Host "Got token: $token"

$createBody = '{"email":"testhod-integration@college.edu"}'
try {
    $resp = Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8000/api/v1/hods/create/' -ContentType 'application/json' -Headers @{ Authorization = "Bearer $token" } -Body $createBody -ErrorAction Stop
    Write-Host "Create response (parsed):"
    $resp | ConvertTo-Json -Depth 5
} catch {
    # If server returned a non-2xx, Invoke-RestMethod throws - capture raw content
    $err = $_.Exception.Response
    if ($err -ne $null) {
        $stream = $err.GetResponseStream()
        $reader = New-Object System.IO.StreamReader($stream)
        $content = $reader.ReadToEnd()
        Write-Host "Create failed - HTTP response content:"
        Write-Host $content
    } else {
        Write-Host "Create failed: $($_.Exception.Message)"
    }
    exit 1
}
