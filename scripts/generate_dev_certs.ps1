param(
    [string]$CommonName = "localhost",
    [string[]]$DnsNames = @("localhost"),
    [string[]]$IpAddresses = @("127.0.0.1"),
    [int]$Days = 825,
    [switch]$Force
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$certDir = Join-Path $root "certs"
$caKey = Join-Path $certDir "ca.key"
$caCrt = Join-Path $certDir "ca.crt"
$serverKey = Join-Path $certDir "server.key"
$serverCsr = Join-Path $certDir "server.csr"
$serverCrt = Join-Path $certDir "server.crt"
$serialFile = Join-Path $certDir "ca.srl"
$serverConfigFile = Join-Path $certDir "openssl_server.cnf"
$caConfigFile = Join-Path $certDir "openssl_ca.cnf"
$defaultDnsNames = @("localhost")
$defaultIpAddresses = @("127.0.0.1")

function Split-EnvList([string]$value) {
    if (-not $value) {
        return @()
    }
    return @(
        $value.Split(",") |
        ForEach-Object { $_.Trim() } |
        Where-Object { $_ }
    )
}

function Apply-EnvDefaults {
    $envCommonName = $env:CERT_COMMON_NAME
    $envDnsNames = Split-EnvList $env:CERT_DNS_NAMES
    $envIpAddresses = Split-EnvList $env:CERT_IP_ADDRESSES
    $envDays = $env:CERT_DAYS

    if ($CommonName -eq "localhost" -and $envCommonName) {
        $script:CommonName = $envCommonName.Trim()
    }
    if (
        $DnsNames.Count -eq $defaultDnsNames.Count -and
        (@($DnsNames) -join ",") -eq ($defaultDnsNames -join ",") -and
        $envDnsNames.Count -gt 0
    ) {
        $script:DnsNames = $envDnsNames
    }
    if (
        $IpAddresses.Count -eq $defaultIpAddresses.Count -and
        (@($IpAddresses) -join ",") -eq ($defaultIpAddresses -join ",") -and
        $envIpAddresses.Count -gt 0
    ) {
        $script:IpAddresses = $envIpAddresses
    }
    if ($Days -eq 825 -and $envDays) {
        $script:Days = [int]$envDays
    }
}

function Require-OpenSSL {
    $cmd = Get-Command openssl -ErrorAction SilentlyContinue
    if (-not $cmd) {
        throw "OpenSSL not found. Install OpenSSL first, or run the server over HTTP for local testing."
    }
}

function Ensure-CertDir {
    if (-not (Test-Path $certDir)) {
        New-Item -ItemType Directory -Path $certDir | Out-Null
    }
}

function Ensure-CanWrite([string[]]$paths) {
    if ($Force) {
        return
    }
    $existing = $paths | Where-Object { Test-Path $_ }
    if ($existing) {
        throw "Certificate files already exist. Re-run with -Force if you want to overwrite them."
    }
}

function Write-OpenSSLConfig {
    $lines = @(
        "[ req ]",
        "default_bits = 2048",
        "prompt = no",
        "default_md = sha256",
        "distinguished_name = req_distinguished_name",
        "req_extensions = req_ext",
        "",
        "[ req_distinguished_name ]",
        "CN = $CommonName",
        "",
        "[ req_ext ]",
        "basicConstraints = CA:false",
        "keyUsage = critical, digitalSignature, keyEncipherment",
        "extendedKeyUsage = serverAuth",
        "subjectAltName = @alt_names",
        "",
        "[ alt_names ]"
    )

    $index = 1
    foreach ($name in $DnsNames) {
        if ($name) {
            $lines += "DNS.$index = $name"
            $index += 1
        }
    }

    $ipIndex = 1
    foreach ($ip in $IpAddresses) {
        if ($ip) {
            $lines += "IP.$ipIndex = $ip"
            $ipIndex += 1
        }
    }

    Set-Content -Path $serverConfigFile -Value $lines -Encoding ascii
}

function Write-CAOpenSSLConfig {
    $lines = @(
        "[ req ]",
        "default_bits = 2048",
        "prompt = no",
        "default_md = sha256",
        "distinguished_name = req_distinguished_name",
        "x509_extensions = v3_ca",
        "",
        "[ req_distinguished_name ]",
        "CN = Lecture Agent Dev CA",
        "",
        "[ v3_ca ]",
        "subjectKeyIdentifier = hash",
        "authorityKeyIdentifier = keyid:always,issuer",
        "basicConstraints = critical, CA:true",
        "keyUsage = critical, keyCertSign, cRLSign"
    )

    Set-Content -Path $caConfigFile -Value $lines -Encoding ascii
}

function Invoke-Checked([string[]]$commandArgs) {
    & openssl @commandArgs
    if ($LASTEXITCODE -ne 0) {
        throw "OpenSSL command failed: openssl $($commandArgs -join ' ')"
    }
}

Require-OpenSSL
Apply-EnvDefaults
Ensure-CertDir
Ensure-CanWrite @($caKey, $caCrt, $serverKey, $serverCrt)
Write-OpenSSLConfig
Write-CAOpenSSLConfig

try {
    Invoke-Checked @("genrsa", "-out", $caKey, "2048")
    Invoke-Checked @(
        "req", "-x509", "-new", "-nodes",
        "-key", $caKey,
        "-sha256",
        "-days", "$Days",
        "-out", $caCrt,
        "-config", $caConfigFile
    )

    Invoke-Checked @("genrsa", "-out", $serverKey, "2048")
    Invoke-Checked @(
        "req", "-new",
        "-key", $serverKey,
        "-out", $serverCsr,
        "-config", $serverConfigFile
    )
    Invoke-Checked @(
        "x509", "-req",
        "-in", $serverCsr,
        "-CA", $caCrt,
        "-CAkey", $caKey,
        "-CAcreateserial",
        "-out", $serverCrt,
        "-days", "$Days",
        "-sha256",
        "-extfile", $serverConfigFile,
        "-extensions", "req_ext"
    )

    foreach ($path in @($caCrt, $serverCrt, $serverKey)) {
        if (-not (Test-Path $path)) {
            throw "Expected output file was not created: $path"
        }
    }

    Write-Host "[OK] Generated certificates under $certDir"
    Write-Host "     - certs/ca.crt"
    Write-Host "     - certs/server.crt"
    Write-Host "     - certs/server.key"
    Write-Host "     - CN: $CommonName"
    Write-Host "     - DNS SANs: $($DnsNames -join ', ')"
    Write-Host "     - IP SANs: $($IpAddresses -join ', ')"
    Write-Host ""
    Write-Host "Next steps:"
    Write-Host "1. Start HTTPS server with scripts\teacher_run_https.bat"
    Write-Host "2. Copy certs\ca.crt to each Linux student client as client\ca.crt"
    Write-Host "3. Keep REQUESTS_CA_BUNDLE=ca.crt in client\student.env"
}
finally {
    Remove-Item $serverCsr -ErrorAction SilentlyContinue
    Remove-Item $serialFile -ErrorAction SilentlyContinue
    Remove-Item $serverConfigFile -ErrorAction SilentlyContinue
    Remove-Item $caConfigFile -ErrorAction SilentlyContinue
}
