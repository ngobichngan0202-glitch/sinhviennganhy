# ============================================================
# BanhcanhBeoBum - Thay avatar bot va user
#
# CACH DUNG 1 - dung bien co san (khuyen nghi):
#   $chatbotAvatarSrc  = "data:image/png;base64,..."
#   $customerAvatarSrc = "data:image/jpeg;base64,..."
#   . "C:\Thachthucdanhhaivietcode\banhcanh-beobum\paste_to_powershell.ps1"
#
# CACH DUNG 2 - nhap duong dan file anh:
#   . "C:\Thachthucdanhhaivietcode\banhcanh-beobum\paste_to_powershell.ps1"
#   (script se hoi duong dan file .png/.jpg)
# ============================================================

$htmlFile = "C:\Thachthucdanhhaivietcode\banhcanh-beobum\ui\index.html"

if (-not (Test-Path $htmlFile)) {
    Write-Host "Khong tim thay file: $htmlFile" -ForegroundColor Red
    return
}

function ToBase64Img($path) {
    $bytes = [System.IO.File]::ReadAllBytes($path)
    $b64   = [Convert]::ToBase64String($bytes)
    $ext   = [System.IO.Path]::GetExtension($path).ToLower().TrimStart('.')
    $mime  = if ($ext -eq 'png') { 'image/png' }
             elseif ($ext -in 'jpg','jpeg') { 'image/jpeg' }
             elseif ($ext -eq 'gif') { 'image/gif' }
             elseif ($ext -eq 'webp') { 'image/webp' }
             else { 'image/png' }
    return "data:$mime;base64,$b64"
}

Write-Host ""
Write-Host "=== BanhcanhBeoBum Avatar Updater ===" -ForegroundColor Cyan
Write-Host ""

# --- Lay gia tri chatbot avatar ---
if ($chatbotAvatarSrc) {
    Write-Host "  [BOT] Dung bien chatbotAvatarSrc co san." -ForegroundColor Cyan
    $botData = $chatbotAvatarSrc
} else {
    $botPath = Read-Host "  [BOT] Chua co bien chatbotAvatarSrc. Nhap duong dan file anh (Enter de bo qua)"
    if ($botPath -and (Test-Path $botPath)) {
        Write-Host "  [BOT] Dang chuyen anh..." -ForegroundColor Yellow
        $botData = ToBase64Img $botPath
    } elseif ($botPath) {
        Write-Host "  [BOT] Khong tim thay file: $botPath" -ForegroundColor Red
        $botData = $null
    } else {
        $botData = $null
    }
}

# --- Lay gia tri customer avatar ---
if ($customerAvatarSrc) {
    Write-Host "  [USER] Dung bien customerAvatarSrc co san." -ForegroundColor Cyan
    $userData = $customerAvatarSrc
} else {
    $userPath = Read-Host "  [USER] Chua co bien customerAvatarSrc. Nhap duong dan file anh (Enter de bo qua)"
    if ($userPath -and (Test-Path $userPath)) {
        Write-Host "  [USER] Dang chuyen anh..." -ForegroundColor Yellow
        $userData = ToBase64Img $userPath
    } elseif ($userPath) {
        Write-Host "  [USER] Khong tim thay file: $userPath" -ForegroundColor Red
        $userData = $null
    } else {
        $userData = $null
    }
}

if (-not $botData -and -not $userData) {
    Write-Host "Khong co avatar nao duoc cap nhat." -ForegroundColor DarkGray
    Write-Host ""
    return
}

# --- Doc file HTML ---
Write-Host ""
Write-Host "  Doc file HTML..." -ForegroundColor Yellow
$lines = Get-Content $htmlFile -Encoding UTF8
$changed = $false

# --- Cap nhat BOT avatar ---
if ($botData) {
    $botTag = "<img src=`"$botData`" alt=`"bot`" style=`"width:100%;height:100%;object-fit:cover`"/>"
    for ($i = 0; $i -lt $lines.Count; $i++) {
        if ($lines[$i] -match 'class="av"') {
            $lines[$i] = "      <div class=`"av`">$botTag</div>"
            Write-Host "  [BOT] Da cap nhat header avatar (dong $($i+1))." -ForegroundColor Green
            break
        }
    }
    for ($i = 0; $i -lt $lines.Count; $i++) {
        if ($lines[$i].TrimStart().StartsWith('const BOT_AV')) {
            $lines[$i] = "const BOT_AV = '$botTag';"
            Write-Host "  [BOT] Da cap nhat const BOT_AV (dong $($i+1))." -ForegroundColor Green
            break
        }
    }
    $changed = $true
}

# --- Cap nhat USER avatar ---
if ($userData) {
    $userTag = "<img src=`"$userData`" alt=`"user`" style=`"width:100%;height:100%;object-fit:cover`"/>"
    for ($i = 0; $i -lt $lines.Count; $i++) {
        if ($lines[$i].TrimStart().StartsWith('const USER_AV')) {
            $lines[$i] = "const USER_AV = '$userTag';"
            Write-Host "  [USER] Da cap nhat const USER_AV (dong $($i+1))." -ForegroundColor Green
            break
        }
    }
    $changed = $true
}

# --- Ghi lai file ---
if ($changed) {
    Set-Content $htmlFile -Value $lines -Encoding UTF8
    Write-Host ""
    Write-Host "  Xong! Avatars da duoc cap nhat trong ui\index.html" -ForegroundColor Green
    Write-Host "  Mo http://localhost:8000 de kiem tra." -ForegroundColor Cyan
}
Write-Host ""
