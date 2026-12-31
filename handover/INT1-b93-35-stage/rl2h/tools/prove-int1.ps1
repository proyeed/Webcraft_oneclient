# INT1 copy of RL2 prove.ps1: D = INT1\rl2h, src\new = ENG1 staged files (no make_new here). Otherwise unchanged.
# RL2: rebuild every variant and run every offline check. Run from any folder.
$ErrorActionPreference = 'Continue'
$D = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\INT1-b93-35-stage\rl2h'
$S34 = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S34-modjar-inflate\tools'
$TV = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\build\teavm\maven\org\teavm'
$CP = "$TV\teavm-classlib\0.12.1-browserport.1\teavm-classlib-0.12.1-browserport.1.jar;$TV\teavm-core\0.12.1-browserport.1\teavm-core-0.12.1-browserport.1.jar"
$MODS = 'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
Set-Location $D
foreach ($d in 'build', 'work') { if (Test-Path $d) { Remove-Item -Recurse -Force $d } }
# INT1: src\new = files copied from ENG1's staged tree (E\src) after RL2 was applied; make_new.py was run once beforehand for the broken variants
$out = New-Object System.Collections.Generic.List[string]

# 1. tracker: verbatim copy of each variant's tracker on TeaVM's InMemoryVirtualFileSystem
foreach ($v in 'new', 'brokenTracker') {
	python tools\mktracker.py "src\$v" "work\tr-$v\src" | Out-Null
	javac -nowarn -cp $CP -d "work\tr-$v\cls" "work\tr-$v\src\WebSaves.java" "src\$v\StoredModWrites.java" tools\TrackerTest.java
	foreach ($m in 'move', 'nomove') {
		java -cp "work\tr-$v\cls;$CP" net.minecraft.client.web.TrackerTest 20 4000 $m > "logs\tracker-$v-$m.txt" 2>&1
		$out.Add("tracker $v $m : " + ((Get-Content "logs\tracker-$v-$m.txt" | Select-Object -Last 2) -join ' | '))
	}
}

# 2. inspect sequence (fold scan, install scan, blockstate scan)
$i = "$S34\instrument.py"
foreach ($v in 'old', 'new', 'brokenNoWrites', 'brokenNoRecords') {
	$vc = $v + 'c'
	New-Item -ItemType Directory -Force "work\$vc" | Out-Null
	python $i "src\$v\ModJarInspector.java" "work\$vc\ModJarInspector.java" | Out-Null
	$extra = @()
	if ($v -ne 'old') { $extra = @("src\$v\StoredModWrites.java") }
	javac -nowarn -d "build\$v" "src\$v\ModJarInspector.java" @extra tools\Seq.java "$S34\WebModDynamicRegistry.java"
	javac -nowarn -d "build\$vc" "work\$vc\ModJarInspector.java" @extra tools\Seq.java "$S34\WebModDynamicRegistry.java" "$S34\Probe.java"
	java -cp "build\$v" net.minecraft.client.web.mods.Seq change "logs\change-$v.txt" | Out-Null
	$out.Add("change $v : " + (Get-Content "logs\change-$v.txt" | Select-Object -Last 1))
	java -Xmx3g -cp "build\$v" net.minecraft.client.web.mods.Seq real $MODS "logs\dump-real-$v.txt" | Out-Null
	java -Xmx3g -cp "build\$vc" net.minecraft.client.web.mods.Seq real $MODS "logs\dumpc-$v.txt" > "logs\count-$v.txt" 2>&1
	$h = (Get-FileHash "logs\dump-real-$v.txt").Hash
	$inst = (Get-Content "logs\count-$v.txt" | Where-Object { $_ -match '^(install|blockstates) ' } | ForEach-Object { ($_ -split '\s+')[3] } | Measure-Object -Sum).Sum
	$tot = Get-Content "logs\count-$v.txt" | Where-Object { $_ -match '^DEFLATE' }
	$out.Add("real $v : dump sha256 $h ; reads after the fold $inst ; $tot")
}
$ref = (Get-FileHash 'logs\dump-real-old.txt').Hash
foreach ($v in 'new', 'brokenNoWrites', 'brokenNoRecords') {
	$out.Add("real $v dump equals old: " + ((Get-FileHash "logs\dump-real-$v.txt").Hash -eq $ref))
}
$out | Set-Content logs\prove.txt
$out
