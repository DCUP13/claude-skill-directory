param(
    [Parameter(Mandatory=$true)][string]$Deck,
    [Parameter(Mandatory=$true)][string]$Directory,
    [Parameter(Mandatory=$true)][string]$Group,
    [Parameter(Mandatory=$true)][string]$Text,
    [Parameter(Mandatory=$true)][string]$Frame,
    [int]$Page=1,
    [double]$Delta=48,
    [string]$Value='编辑验证'
)
$ErrorActionPreference='Stop'
$src=(Resolve-Path -LiteralPath $Deck).Path
$dir=[IO.Path]::GetFullPath($Directory)
[IO.Directory]::CreateDirectory($dir)|Out-Null
$copy=Join-Path $dir 'edit-test.pptx'
if(Test-Path -LiteralPath $copy){throw 'Choose a fresh test directory'}
$pp=New-Object -ComObject PowerPoint.Application
$d=$pp.Presentations.Open($src,-1,-1,0)
try{
    $slide=$d.Slides.Item($Page)
    $g=$slide.Shapes.Item($Group)
    $x=$g.Left
    $g.Left=$x+$Delta
    $g.GroupItems.Item($Text).TextFrame.TextRange.Text=$Value
    $edge=$g.GroupItems.Item($Frame)
    $edge.Line.Visible=-1
    $edge.Line.ForeColor.RGB=255
    $edge.Line.Weight=3.5
    $d.SaveCopyAs($copy,24)
}finally{$d.Saved=-1;$d.Close()}
$d=$pp.Presentations.Open($copy,-1,-1,0)
try{
    $slide=$d.Slides.Item($Page)
    $g=$slide.Shapes.Item($Group)
    if([Math]::Abs($g.Left-$x-$Delta) -gt 0.1){throw "Position mismatch"}
    if($g.GroupItems.Item($Text).TextFrame.TextRange.Text -ne $Value){throw "Text mismatch"}
    $edge=$g.GroupItems.Item($Frame)
    if(($edge.Line.ForeColor.RGB -ne 255) -or ([Math]::Abs($edge.Line.Weight-3.5) -gt .01)){throw "Stroke mismatch"}
    $slide.Export((Join-Path $dir 'edited.png'),'PNG',1600,[Math]::Round(1600*$d.PageSetup.SlideHeight/$d.PageSetup.SlideWidth))
    $g.Visible=0
    $slide.Export((Join-Path $dir 'removed.png'),'PNG',1600,[Math]::Round(1600*$d.PageSetup.SlideHeight/$d.PageSetup.SlideWidth))
    Write-Output "Passed: $Group / $Text / $Frame"
}finally{$d.Saved=-1;$d.Close()}
