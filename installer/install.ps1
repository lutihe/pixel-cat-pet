param(
    [string]$InstallDir,
    [switch]$Silent,
    [switch]$NoShortcut
)

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

# ===== 下载源：GitHub 仓库压缩包 =====
$RepoOwner = 'lutihe'
$RepoName = 'pixel-cat-pet'
$Branch = 'main'
$ZipUrl = "https://github.com/$RepoOwner/$RepoName/archive/refs/heads/$Branch.zip"

function Find-Pythonw {
    $cmd = Get-Command pythonw.exe -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    $patterns = @(
        (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python*\pythonw.exe'),
        (Join-Path $env:ProgramFiles 'Python*\pythonw.exe'),
        'C:\Python*\pythonw.exe'
    )
    foreach ($pattern in $patterns) {
        $found = Get-ChildItem -Path $pattern -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($found) { return $found.FullName }
    }
    $pyw = Get-Command pyw.exe -ErrorAction SilentlyContinue
    if ($pyw) { return $pyw.Source }
    return $null
}

function New-DesktopShortcut([string]$InstallPath, [string]$Pythonw) {
    $shell = New-Object -ComObject WScript.Shell
    $linkPath = Join-Path ([Environment]::GetFolderPath('Desktop')) '桌面小猫.lnk'
    $shortcut = $shell.CreateShortcut($linkPath)
    $shortcut.TargetPath = $Pythonw
    $shortcut.Arguments = '"' + (Join-Path $InstallPath 'main.py') + '"'
    $shortcut.WorkingDirectory = $InstallPath
    $icon = Join-Path $InstallPath 'assets\cat.ico'
    if (Test-Path -LiteralPath $icon) { $shortcut.IconLocation = "$icon,0" }
    $shortcut.Description = '像素风桌面小猫（右键小猫可退出）'
    $shortcut.Save()
    return $linkPath
}

function Install-Pet([string]$Dir, [bool]$MakeShortcut, [scriptblock]$Report) {
    $Report.Invoke('正在从 GitHub 下载程序文件…')
    $work = Join-Path $env:TEMP ('pixelcat_' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Force -Path $work | Out-Null
    try {
        $zip = Join-Path $work 'pet.zip'
        Invoke-WebRequest -Uri $ZipUrl -OutFile $zip -UseBasicParsing

        $Report.Invoke('正在解压安装包…')
        $extract = Join-Path $work 'extracted'
        Expand-Archive -LiteralPath $zip -DestinationPath $extract -Force
        $src = Join-Path $extract "$RepoName-$Branch"
        if (-not (Test-Path -LiteralPath (Join-Path $src 'main.py'))) {
            throw '下载的压缩包内容不完整（未找到 main.py）。'
        }

        $Report.Invoke('正在写入安装目录…')
        New-Item -ItemType Directory -Force -Path $Dir | Out-Null
        foreach ($item in @('main.py', 'pixel_cat', 'assets')) {
            $source = Join-Path $src $item
            if (Test-Path -LiteralPath $source) {
                Copy-Item -LiteralPath $source -Destination $Dir -Recurse -Force
            }
        }

        $pythonw = Find-Pythonw
        $link = $null
        if ($MakeShortcut -and $pythonw) {
            $Report.Invoke('正在创建桌面快捷方式…')
            $link = New-DesktopShortcut -InstallPath $Dir -Pythonw $pythonw
        }
        return [pscustomobject]@{
            InstallDir = $Dir
            Pythonw    = $pythonw
            Shortcut   = $link
        }
    }
    finally {
        Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
    }
}

# ================= 静默模式（用于自动测试） =================
if ($Silent) {
    if (-not $InstallDir) { Write-Output 'ERROR: 缺少 -InstallDir'; exit 2 }
    $result = Install-Pet -Dir $InstallDir -MakeShortcut (-not $NoShortcut.IsPresent) -Report {
        param($message) Write-Output $message
    }
    Write-Output ('INSTALL_OK ' + $result.InstallDir)
    Write-Output ('PYTHONW ' + $result.Pythonw)
    Write-Output ('SHORTCUT ' + $result.Shortcut)
    exit 0
}

# ================= 图形界面 =================
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
[System.Windows.Forms.Application]::EnableVisualStyles()

$defaultDir = 'D:\PixelCatPet'
if (-not (Test-Path -LiteralPath 'D:\')) {
    $defaultDir = Join-Path $env:LOCALAPPDATA 'PixelCatPet'
}

$form = New-Object System.Windows.Forms.Form
$form.Text = '像素小猫 安装程序'
$form.ClientSize = New-Object System.Drawing.Size(540, 330)
$form.StartPosition = 'CenterScreen'
$form.FormBorderStyle = 'FixedDialog'
$form.MaximizeBox = $false
$form.MinimizeBox = $false
$form.Font = New-Object System.Drawing.Font('Microsoft YaHei', 9)

$lblTitle = New-Object System.Windows.Forms.Label
$lblTitle.Text = '像素风桌面小猫'
$lblTitle.Font = New-Object System.Drawing.Font('Microsoft YaHei', 15, [System.Drawing.FontStyle]::Bold)
$lblTitle.AutoSize = $true
$lblTitle.Location = New-Object System.Drawing.Point(24, 18)

$lblDesc = New-Object System.Windows.Forms.Label
$lblDesc.Text = "安装程序会从 GitHub 下载小猫程序，并安装到你选择的目录（任意盘符均可）。"
$lblDesc.AutoSize = $false
$lblDesc.Size = New-Object System.Drawing.Size(490, 24)
$lblDesc.Location = New-Object System.Drawing.Point(24, 58)

$lblDir = New-Object System.Windows.Forms.Label
$lblDir.Text = '安装目录：'
$lblDir.AutoSize = $true
$lblDir.Location = New-Object System.Drawing.Point(24, 104)

$txtDir = New-Object System.Windows.Forms.TextBox
$txtDir.Text = $defaultDir
$txtDir.Location = New-Object System.Drawing.Point(24, 128)
$txtDir.Size = New-Object System.Drawing.Size(384, 26)

$btnBrowse = New-Object System.Windows.Forms.Button
$btnBrowse.Text = '浏览…'
$btnBrowse.Location = New-Object System.Drawing.Point(420, 126)
$btnBrowse.Size = New-Object System.Drawing.Size(94, 28)

$lblHint = New-Object System.Windows.Forms.Label
$lblHint.Text = '提示：想装在 D 盘就选 D 盘的某个文件夹，也可以用浏览按钮切换其他盘符。'
$lblHint.ForeColor = [System.Drawing.Color]::Gray
$lblHint.AutoSize = $false
$lblHint.Size = New-Object System.Drawing.Size(490, 22)
$lblHint.Location = New-Object System.Drawing.Point(24, 160)

$chkShortcut = New-Object System.Windows.Forms.CheckBox
$chkShortcut.Text = '在桌面创建快捷方式'
$chkShortcut.Checked = $true
$chkShortcut.AutoSize = $true
$chkShortcut.Location = New-Object System.Drawing.Point(26, 192)

$lblStatus = New-Object System.Windows.Forms.Label
$lblStatus.Text = '等待安装。'
$lblStatus.AutoSize = $false
$lblStatus.Size = New-Object System.Drawing.Size(490, 44)
$lblStatus.Location = New-Object System.Drawing.Point(24, 220)

$btnInstall = New-Object System.Windows.Forms.Button
$btnInstall.Text = '开始安装'
$btnInstall.Location = New-Object System.Drawing.Point(24, 272)
$btnInstall.Size = New-Object System.Drawing.Size(150, 36)

$btnClose = New-Object System.Windows.Forms.Button
$btnClose.Text = '关闭'
$btnClose.Location = New-Object System.Drawing.Point(364, 272)
$btnClose.Size = New-Object System.Drawing.Size(150, 36)

$form.Controls.AddRange(@($lblTitle, $lblDesc, $lblDir, $txtDir, $btnBrowse, $lblHint, $chkShortcut, $lblStatus, $btnInstall, $btnClose))

$btnBrowse.Add_Click({
    $dialog = New-Object System.Windows.Forms.FolderBrowserDialog
    $dialog.Description = '选择像素小猫的安装目录（可以选择任意盘符）'
    $dialog.ShowNewFolderButton = $true
    if ($txtDir.Text -and (Test-Path -LiteralPath $txtDir.Text)) { $dialog.SelectedPath = $txtDir.Text }
    if ($dialog.ShowDialog() -eq 'OK') { $txtDir.Text = $dialog.SelectedPath }
})

$btnClose.Add_Click({ $form.Close() })

$btnInstall.Add_Click({
    $dir = $txtDir.Text.Trim()
    if (-not $dir) {
        [System.Windows.Forms.MessageBox]::Show('请先选择安装目录。', '提示') | Out-Null
        return
    }
    if (Test-Path -LiteralPath $dir) {
        $existing = @(Get-ChildItem -LiteralPath $dir -Force -ErrorAction SilentlyContinue)
        if ($existing.Count -gt 0) {
            $answer = [System.Windows.Forms.MessageBox]::Show(
                "目录 $dir 中已有文件，继续安装会覆盖同名文件，是否继续？",
                '确认', 'YesNo', 'Question')
            if ($answer -ne 'Yes') { return }
        }
    }
    $btnInstall.Enabled = $false
    $lblStatus.Text = '准备中…'
    $form.Refresh()
    [System.Windows.Forms.Application]::DoEvents()
    try {
        $result = Install-Pet -Dir $dir -MakeShortcut $chkShortcut.Checked -Report {
            param($message)
            $lblStatus.Text = $message
            $form.Refresh()
            [System.Windows.Forms.Application]::DoEvents()
        }
        $message = "安装完成！`n`n安装位置：$dir"
        if ($result.Shortcut) {
            $message += "`n`n已在桌面创建快捷方式：桌面小猫"
        }
        elseif ($chkShortcut.Checked -and -not $result.Pythonw) {
            $message += "`n`n注意：没有找到 Python（pythonw.exe），无法创建启动快捷方式。`n请先安装 Python 3（勾选 Add python.exe to PATH）后重新运行安装程序。"
        }
        $message += "`n`n双击桌面上的小猫快捷方式即可启动，右键小猫可以退出。"
        [System.Windows.Forms.MessageBox]::Show($message, '安装成功', 'OK', 'Information') | Out-Null
        $lblStatus.Text = '安装完成，可以关闭本窗口。'
    }
    catch {
        $lblStatus.Text = '安装失败。'
        [System.Windows.Forms.MessageBox]::Show("安装失败：`n" + $_.Exception.Message, '错误', 'OK', 'Error') | Out-Null
    }
    finally {
        $btnInstall.Enabled = $true
    }
})

[void]$form.ShowDialog()
