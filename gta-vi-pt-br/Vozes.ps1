param([Parameter(Mandatory=$true)][string]$Plan)
$ErrorActionPreference = 'Stop'
$catalog = New-Object -ComObject SAPI.SpObjectTokenCategory
$catalog.SetId('HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Speech_OneCore\Voices',$false)
$voices = @{}
foreach ($token in $catalog.EnumerateTokens()) {
    if ($token.GetDescription() -match 'Microsoft (Maria|Daniel) - Portuguese \(Brazil\)') {
        $voices[$Matches[1]] = $token
    }
}
$speaker = New-Object -ComObject SAPI.SpVoice
foreach ($cue in (Get-Content -LiteralPath $Plan -Raw -Encoding UTF8 | ConvertFrom-Json)) {
    if (-not $voices.ContainsKey($cue.voice)) { throw "Voz ausente: $($cue.voice)" }
    $speaker.Voice = $voices[$cue.voice]
    $speaker.Rate = 2
    $stream = New-Object -ComObject SAPI.SpFileStream
    $stream.Format.Type = 22
    $stream.Open($cue.path,3,$false)
    try {
        $speaker.AudioOutputStream = $stream
        [void]$speaker.Speak($cue.text,16)
    } finally { $stream.Close() }
}
