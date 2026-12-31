param(
  [Parameter(Mandatory=$true)][string]$Deck,
  [Parameter(Mandatory=$true)][string]$Directory,
  [int]$Width=1600
)
$ErrorActionPreference='Stop'
$source=(Resolve-Path -LiteralPath $Deck).Path
$folder=[System.IO.Path]::GetFullPath($Directory)
[System.IO.Directory]::CreateDirectory($folder) | Out-Null
function Hide-PictureLayers($items){
    for($j=1;$j -le $items.Count;$j++){
        $obj=$items.Item($j)
        if($obj.Type -in 11,13,28,29){$obj.Visible=0}
        elseif($obj.Type -eq 6){Hide-PictureLayers $obj.GroupItems}
    }
}
$pp=New-Object -ComObject PowerPoint.Application
$presentation=$pp.Presentations.Open($source,-1,-1,0)
try{
    $height=[Math]::Round($Width*$presentation.PageSetup.SlideHeight/$presentation.PageSetup.SlideWidth)
    foreach($slide in $presentation.Slides){
        $stem=Join-Path $folder ('slide-{0:d2}' -f $slide.SlideIndex)
        if((Test-Path -LiteralPath "$stem.png") -or (Test-Path -LiteralPath "$stem-native.png")){throw 'Use a fresh render directory'}
        $slide.Export("$stem.png",'PNG',$Width,$height)
        Hide-PictureLayers $slide.Shapes
        $slide.Export("$stem-native.png",'PNG',$Width,$height)
    }
}finally{
    $presentation.Saved=-1
    $presentation.Close()
}
