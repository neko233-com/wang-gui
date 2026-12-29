# Native Windows PowerShell 7 scoped acceptance, no installation or true token.
param([Parameter(Mandatory)][string]$NativeExe,[Parameter(Mandatory)][string]$NativeSha256)
$ErrorActionPreference='Stop'
if(-not $IsWindows){throw 'Native Windows only'}
$exe=(Resolve-Path -LiteralPath $NativeExe).ProviderPath
if((Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLower() -ne $NativeSha256.ToLower()){throw 'PE hash mismatch'}
$parent=(Resolve-Path -LiteralPath ([IO.Path]::GetTempPath())).ProviderPath
$r=Join-Path $parent ('wang-gui-native-acl-'+[guid]::NewGuid().ToString('N'))
$sid=[Security.Principal.WindowsIdentity]::GetCurrent().User
function NewPrivate([string]$path){
    $acl=[Security.AccessControl.DirectorySecurity]::new();$acl.SetOwner($sid);$acl.SetAccessRuleProtection($true,$false)
    $rule=[Security.AccessControl.FileSystemAccessRule]::new($sid,'FullControl','ContainerInherit,ObjectInherit','None','Allow');$acl.AddAccessRule($rule)
    [IO.FileSystemAclExtensions]::CreateDirectory($acl,$path)|Out-Null
    if(-not (Get-Acl -LiteralPath $path).AreAccessRulesProtected){throw 'test ACL not protected'}
}
function Make([string]$name,[bool]$protected,[bool]$bad,[string]$token){
    $folder=Join-Path $r $name
    if($protected){NewPrivate $folder}else{New-Item -ItemType Directory -Path $folder|Out-Null}
    foreach($n in @('data','cache','tmp')){
        $dir=Join-Path $folder $n
        if($bad -and $n -eq 'cache'){New-Item -ItemType Directory -Path $dir|Out-Null}else{NewPrivate $dir}
    }
    [IO.File]::WriteAllText((Join-Path $folder 'token'),$token,[Text.Encoding]::ASCII)
}
$i=0
function Gate([string]$name,[string]$expected){
    $folder=Join-Path $r $name;$script:i++
    $out=Join-Path $r ('out'+$i+'.txt');$err=Join-Path $r ('err'+$i+'.txt')
    # One exact child, hidden and bounded; no process-name discovery.
    $p=Start-Process -FilePath $exe -ArgumentList @('"'+$folder+'"',$expected) -WorkingDirectory $r -WindowStyle Hidden -PassThru -RedirectStandardOutput $out -RedirectStandardError $err
    try{
        if(-not $p.WaitForExit(8000)){$p.Kill();$p.WaitForExit();throw 'native timeout'}
        $p.Refresh();if($p.ExitCode -ne 0){throw ('native refusal gate failed: '+$name)}
        if((Get-Content -LiteralPath $out -Raw).Trim() -ne ('windows-private-session-'+$expected)){throw 'invalid result'}
        Write-Output ($name+' '+$expected+' exit=0')
    }finally{$p.Dispose()}
}
NewPrivate $r
try{
    Make 'good' $true $false ('a'*64);Make 'bad-child' $true $true ('a'*64);Make 'inherited' $false $false ('a'*64);Make 'short' $true $false ('a'*63);Make 'nonhex' $true $false ('G'*64)
    Gate 'good' 'accept';Gate 'bad-child' 'refuse';Gate 'inherited' 'refuse';Gate 'short' 'refuse';Gate 'nonhex' 'refuse'
    $token=Join-Path $r 'good\token';$link=Join-Path $r 'hardlink';New-Item -ItemType HardLink -Path $link -Target $token|Out-Null
    Gate 'good' 'refuse';Remove-Item -LiteralPath $link;Gate 'good' 'accept'
    Gate 'missing-root' 'refuse';Remove-Item -LiteralPath (Join-Path $r 'short\token');Gate 'short' 'refuse'
    $alias=Join-Path $r 'junction';New-Item -ItemType Junction -Path $alias -Target (Join-Path $r 'good')|Out-Null
    Gate 'junction' 'refuse';Remove-Item -LiteralPath $alias -Force;if(-not(Test-Path -LiteralPath $token)){throw 'fixture alias removed target'}
    # Deliberate extra ACE on this synthetic repeated-character file only.
    $acl=Get-Acl -LiteralPath $token;$acl.SetAccessRuleProtection($true,$true)
    $everyone=[Security.Principal.SecurityIdentifier]::new('S-1-1-0');$acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($everyone,'Read','Allow'))
    Set-Acl -LiteralPath $token -AclObject $acl;Gate 'good' 'refuse'
    Write-Output 'windows-native-private-session-ok 11/11'
}finally{
    $alias=Join-Path $r 'junction';if(Test-Path -LiteralPath $alias){if((Get-Item -LiteralPath $alias -Force).Attributes.HasFlag([IO.FileAttributes]::ReparsePoint)){Remove-Item -LiteralPath $alias -Force}}
    $resolved=(Resolve-Path -LiteralPath $r).ProviderPath
    if($resolved -ne $r -or (Get-Item -LiteralPath $r).Attributes.HasFlag([IO.FileAttributes]::ReparsePoint)){throw 'cleanup scope mismatch'}
    if(Get-ChildItem -LiteralPath $r -Force -Recurse|Where-Object{$_.Attributes.HasFlag([IO.FileAttributes]::ReparsePoint)}|Select-Object -First 1){throw 'reparse remained; refuse recursive cleanup'}
    Remove-Item -LiteralPath $resolved -Recurse -Force
}
