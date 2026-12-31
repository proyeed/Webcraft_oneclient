# INJ2 reproduce: offline WebMixin.transform on Lithium's Brain/SimpleBitStorage mixins, then the SimpleBitStorage equality run.
$W = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\INJ2-lithium-brain'
$EZ = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\build\mod-engine\engine-classes.zip'
$LJ = 'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\lithium-fabric-0.25.3+mc26.2.jar'
Set-Location "$W\harness"
javac -nowarn -cp mixinrt.jar -d cls src\Inj2Harness.java src\SbsEquality.java
foreach ($side in 'client', 'server') {
  java -cp "cls;mixinrt.jar;$LJ" Inj2Harness $EZ $LJ cfg "out-$side" $side inj2-lithium.mixins.json net.minecraft.world.entity.ai.Brain net.minecraft.util.SimpleBitStorage *> "run-$side.log"
  foreach ($c in 'Brain', 'SimpleBitStorage') { javap -c -p -l "out-$side\$c-out.class" > "out-$side\$c-out.javap.txt" }
}
# the transformed class has Mixin's merged stack-map frames (WebMixin writes COMPUTE_MAXS only; the browser JVM does not verify them)
$o1 = '-XX:' + '+UnlockDiagnosticVMOptions'; $o2 = '-XX:' + '-BytecodeVerificationRemote'
java $o1 $o2 -cp "cls;mixinrt.jar" SbsEquality $EZ $LJ out-server\SimpleBitStorage-out.class *> sbs-equality.log