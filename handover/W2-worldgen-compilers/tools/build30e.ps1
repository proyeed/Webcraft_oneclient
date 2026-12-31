# Step 6 variant: also the world-loading task's (E) two recipes, read-only from its folder. Build a v30 (beta.70) test HTML with task D's re-apply script (read-only, run from its folder) plus W entries.
# Usage: build30.ps1 <tag> <entries dir>   -> OUT\W2-<tag>.html. Run it through heavy.ps1 (it is an HTML build).
param([string]$Tag, [string]$Entries)
$D = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70'
$OUT = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
python "$D\tools\reapply.py" "$OUT\D-webcraft-26.3.3-beta.70.html" "$OUT\W2-$Tag.html" --recipes "$D\recipes\010-v29-hooks.json" --recipes "$D\recipes\020-updater-off.json" --recipes "C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E\recipes\030-accessor-ifaces.json" --recipes "C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E\recipes\031-jso-null-functor.json" --ports "$D\ports" --ports $Entries --gpu "$D\gpu-relocations.json" --tag "w2$Tag"

