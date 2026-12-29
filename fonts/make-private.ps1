#requires -Version 7.5
# Produce two named, editor-only OFL derivatives. Input files are pinned and
# never rewritten. No toolchain extensions, system installs or rasterization.
param([switch]$Verify,[Alias('WangExe')][string]$Wang)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
if ($Verify) {
    $options=@{}
    if ($PSBoundParameters.ContainsKey('Wang')) { $options.WangExe=$Wang }
    $Wang=& "$PSScriptRoot/../scripts/resolve-wang.ps1" @options
    if (!$IsWindows) { throw 'The private font GDI probe requires Windows.' }
}
function Read-U16([byte[]]$Buf,[int]$At) {$Buf[$At]*256+$Buf[$At+1]}
function Read-U32([byte[]]$Buf,[int]$At) {(Read-U16 $Buf $At)*65536L+(Read-U16 $Buf ($At+2))}
function Set-U16([byte[]]$Buf,[int]$At,[int]$Value) {
    if ($Value -gt 65535 -or $Value -lt 0) {throw 'u16 overflow'}
    $Buf[$At]=$Value -shr 8
    $Buf[$At+1]=$Value -band 255
}
function Set-U32([byte[]]$Buf,[int]$At,[long]$Value) {
    Set-U16 $Buf $At (($Value -shr 16) -band 65535)
    Set-U16 $Buf ($At+2) ($Value -band 65535)
}
function Name-Table([byte[]]$Data,[int]$Start,[string]$Face) {
    if ((Read-U16 $Data $Start) -ne 0) {throw 'Expected format 0 name table'}
    $family="BlackEngine $Face"
    $postScript="BlackEngine$Face"
    $count=Read-U16 $Data ($Start+2)
    $offset=Read-U16 $Data ($Start+4)
    if ($offset -ne 6+12*$count) {throw 'Unexpected name record layout'}
    $prefix=[byte[]]::new($offset)
    [Array]::Copy($Data,$Start,$prefix,0,$offset)
    $utf=[Text.Encoding]::BigEndianUnicode
    $store=[IO.MemoryStream]::new()
    try {
        for ($i=0;$i -lt $count;$i++) {
            $at=6+12*$i
            if ((Read-U16 $prefix $at) -ne 3) {throw 'Expected UTF-16 Windows records'}
            $id=Read-U16 $prefix ($at+6)
            $length=Read-U16 $prefix ($at+8)
            $source=$Start+$offset+(Read-U16 $prefix ($at+10))
            $text=$utf.GetString($Data,$source,$length)
            if ($id -in 1,16,21) {$text=$family}
            elseif ($id -eq 3) {$text="BlackEngine;1.000;$postScript-Regular"}
            elseif ($id -in 4,18) {$text="$family Regular"}
            elseif ($id -in 6,20) {$text="$postScript-Regular"}
            elseif ($id -eq 25) {$text=$postScript}
            elseif ($id -eq 5) {$text+='; BlackEngine Editor private naming revision 1'}
            elseif ($id -eq 10) {$text+='; Modified for BlackEngine Editor: name records and checksums only. Original outlines and coverage retained.'}
            elseif ($id -ge 256) {$text=$text.Replace("Noto$($Face)SC",$postScript)}
            # Preserve all original author, copyright, trademark and license records.
            $next=$utf.GetBytes($text)
            Set-U16 $prefix ($at+8) $next.Length
            Set-U16 $prefix ($at+10) $store.Length
            $store.Write($next)
        }
        return ,[byte[]]($prefix+$store.ToArray())
    } finally {$store.Dispose()}
}
function Checksum([byte[]]$Bytes,[int]$Length) {
    [long]$total=0
    for ($i=0;$i -lt $Length;$i+=4) {$total+=Read-U32 $Bytes $i}
    return $total -band 4294967295L
}
function Private-Font([string]$Face,[string]$Original) {
    $base="Noto$($Face)SC"
    $name="$base-Regular.ttf"
    $path=Join-Path $PSScriptRoot $name
    $data=[IO.File]::ReadAllBytes($path)
    if ([Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($data)) -cne $Original) {throw "Unrecognized source: $name"}
    $count=Read-U16 $data 4
    $directory=12+16*$count
    $items=for ($i=0;$i -lt $count;$i++) {
        $p=12+16*$i
        [ordered]@{
            tag=[Text.Encoding]::ASCII.GetString($data,$p,4)
            pos=$p
            sum=Read-U32 $data ($p+4)
            start=Read-U32 $data ($p+8)
            length=Read-U32 $data ($p+12)
        }
    }
    $source=$items|Where-Object tag -ceq 'name'
    $labels=Name-Table $data $source.start $Face
    $expanded=[byte[]]::new(($labels.Length+3) -band -4)
    $labels.CopyTo($expanded,0)
    $font=[byte[]]::new($data.Length+$expanded.Length-(($source.length+3) -band -4))
    [Array]::Copy($data,$font,$directory)
    $cursor=$directory
    [long]$sum=0
    $head=0
    foreach ($table in $items|Sort-Object { $_.start }) {
        $length=$table.length
        $at=$table.pos
        if ($table.tag -ceq 'name') {
            $length=$labels.Length
            $expanded.CopyTo($font,$cursor)
            $table.sum=Checksum $expanded $expanded.Length
            Set-U32 $font ($at+4) $table.sum
            Set-U32 $font ($at+12) $length
        } else {
            [Array]::Copy($data,$table.start,$font,$cursor,$length)
            if ($table.tag -ceq 'head') {
                $head=$cursor
                Set-U32 $font ($cursor+8) 0
            }
        }
        # Pinned unchanged tables retain their own directory checksums.
        $sum+=$table.sum
        Set-U32 $font ($at+8) $cursor
        $cursor+=(($length+3) -band -4)
    }
    if (!$head -or $cursor -ne $font.Length) {throw 'Malformed sfnt offsets'}
    $sum+=Checksum $font $directory
    $adjustment=(0xB1B0AFBAL-$sum) -band 4294967295L
    Set-U32 $font ($head+8) $adjustment
    $output=Join-Path $dest $name
    $tmp=Join-Path $dest ([guid]::NewGuid().ToString('N')+'.tmp')
    [IO.File]::WriteAllBytes($tmp,$font)
    [IO.File]::Move($tmp,$output,$true)
    $license="OFL-$base.txt"
    [IO.File]::WriteAllBytes($tmp,[IO.File]::ReadAllBytes("$PSScriptRoot/$license"))
    [IO.File]::Move($tmp,"$dest/$license",$true)
    [ordered]@{family="BlackEngine $Face";file=$name;original=$Original;sha256=(Get-FileHash -LiteralPath $output).Hash;adjustment=$adjustment;license=$license}
}
$dest=[IO.Directory]::CreateDirectory("$PSScriptRoot/private").FullName
if ((Get-Item -LiteralPath $dest).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Refusing linked output folder'}
$fonts=@(
    Private-Font Sans D45F67F0A7C0CA3F256950777CE6A61CC7CE5F9696D02900CBBAAC25F8AA7D16
    Private-Font Serif C358A69DE3DF5F423A8946A7B03E3126FB6BA116F1130A463455B4E39E1F0742
)
$fonts | ConvertTo-Json | Set-Content -LiteralPath "$dest/manifest.json" -Encoding utf8NoBOM
$fonts | ConvertTo-Json
if ($Verify) {
    $build=[IO.Directory]::CreateDirectory("$PSScriptRoot/../build/private-$([guid]::NewGuid().ToString('N'))").FullName
    Push-Location -LiteralPath (Split-Path $PSScriptRoot)
    try {
        & $Wang build-bin fonts/verify-private.wang --backend native --no-plugins -o $build
        if ($LASTEXITCODE){throw 'Font probe build failed'}
        $probe=(Get-ChildItem -LiteralPath $build -Filter '*.exe' -File).FullName
        $result=& $probe
        $result | Tee-Object -FilePath "$build/selection.log"
        if ($LASTEXITCODE) {throw 'Font probe failed'}
        foreach ($item in $fonts) {
            if ($result -cnotcontains "$($item.family):$($item.sha256)") {throw "GetFontData selected a different face: $($item.family)"}
        }
        "Verified GDI selections: $build/selection.log"
    } finally {Pop-Location}
}
