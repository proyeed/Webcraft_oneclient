# S34 equality proof: full dumps of old / new / broken variants on the 140 real jars and the synthetic jars.
param([string]$mods = "C:\Users\JJ\Desktop\OneClient_Decompile\input_mods")
$ErrorActionPreference = "Continue"
Set-Location (Split-Path $PSScriptRoot)
$out = "logs\prove.txt"
"S34 prove $(Get-Date -Format s)  mods=$mods" | Out-File -Encoding utf8 $out
foreach ($v in "old", "new", "brokenAll", "brokenDeep", "brokenCount") {
	java -Xmx6g -cp build\$v net.minecraft.client.web.mods.Run dump $mods logs\dump-real-$v.txt
	java -cp build\$v net.minecraft.client.web.mods.Run dump synth logs\dump-synth-$v.txt
}
foreach ($set in "real", "synth") {
	$ref = (Get-FileHash "logs\dump-$set-old.txt").Hash
	"$set old  sha256 $ref  bytes $((Get-Item "logs\dump-$set-old.txt").Length)" | Out-File -Append -Encoding utf8 $out
	foreach ($v in "new", "brokenAll", "brokenDeep", "brokenCount") {
		$h = (Get-FileHash "logs\dump-$set-$v.txt").Hash
		$n = (git diff --no-index -U0 "logs\dump-$set-old.txt" "logs\dump-$set-$v.txt" | Select-String '^[-+][^-+]').Count
		"$set $v sha256 $h  same=$($h -eq $ref)  changed lines=$n" | Out-File -Append -Encoding utf8 $out
		if ($h -ne $ref) {
			git diff --no-index -U0 "logs\dump-$set-old.txt" "logs\dump-$set-$v.txt" | Out-File -Encoding utf8 "logs\diff-$set-$v.txt"
		}
	}
}
Get-Content $out
