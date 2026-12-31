@echo off
rem FB4: handler sequence + normalised bodies for base (Mojang fallback) reload and each variant's reload / web263Reload
set D=%~dp0..
set CP=%D%\..\INJ1-fabric-architectury\tools\mixin-classes-mf.jar;%D%\tools\cls
set R=reload(Lnet/minecraft/server/packs/resources/PreparableReloadListener$SharedState;Ljava/util/concurrent/Executor;Lnet/minecraft/server/packs/resources/PreparableReloadListener$PreparationBarrier;Ljava/util/concurrent/Executor;)Ljava/util/concurrent/CompletableFuture;
set W=web263Reload(Lnet/minecraft/server/packs/resources/PreparableReloadListener$SharedState;Ljava/util/concurrent/Executor;Ljava/util/concurrent/CompletableFuture;Lnet/minecraft/server/packs/resources/PreparableReloadListener$PreparationBarrier;Ljava/util/concurrent/Executor;)Ljava/util/concurrent/CompletableFuture;
if not exist %D%\work\seq mkdir %D%\work\seq
java -cp "%CP%" Seq %D%\work\h\ModelManager-client-base-out.class "%R%" %D%\work\seq\base-reload
for %%v in (good broken-reset broken-ordinal) do (
  java -cp "%CP%" Seq %D%\work\h\ModelManager-client-%%v-out.class "%R%" %D%\work\seq\%%v-reload
  java -cp "%CP%" Seq %D%\work\h\ModelManager-client-%%v-out.class "%W%" %D%\work\seq\%%v-web263Reload
)
