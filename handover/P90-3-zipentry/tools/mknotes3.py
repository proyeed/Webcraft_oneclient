"""mknotes3.py OUT: b90-3 notes = b90-2 notes + what 197 fixes + clear engineTries first."""
import sys
src = open(r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b90-2-WHAT-TO-TEST.txt', encoding='utf-8').read()
s = src.replace('PREVIEW b90-2', 'PREVIEW b90-3')
s = s.replace('webcraft-v31-preview-b90-2-lithium.html', 'webcraft-v31-preview-b90-3-lithium.html')
s = s.replace('webcraft-v31-preview-b90-2.html', 'webcraft-v31-preview-b90-3.html')
s = s.replace('Your b88 and b90-1 files are\nnot changed.', 'Your b88, b90-1 and b90-2 files are\nnot changed.')
s = s.replace('AFTER b90-2 works', 'AFTER b90-3 works').replace('something b90-2 did not, go back to b90-2', 'something b90-3 did not, go back to b90-3')
a = s.index('FIRST, before you open it the first time'); b = s.index('The reload loop')
new_first = '''FIRST, before you open it the first time
----------------------------------------
Your b90-1 run failed several starts, and Webcraft counted them. Clear the
counts first, or b90-3 may give up and start without mods:
1. Close every tab that has a Webcraft file open. Don't press F5 in them.
2. Open a new tab. Press F12, then go to Application > Local storage >
   file://. Delete ONLY these keys, where they exist:
   - minecraft.webmods.engineTries
   - any key that starts with minecraft.webmods.engineTries:
   - minecraft.webmods.session.fb
   Delete nothing else. Your worlds, settings, mod list and mod configs are
   stored elsewhere and are not touched.
   (Or paste this line in the Console tab and press Enter. It deletes
   exactly those keys:
     Object.keys(localStorage).filter(k=>k==="minecraft.webmods.session.fb"||k.startsWith("minecraft.webmods.engineTries")).forEach(k=>localStorage.removeItem(k))
   )
3. In F12, Console > gear icon, tick "Preserve log".
4. In that same tab, open webcraft-v31-preview-b90-3.html.


What b90-3 fixes (recipe 197): the start failure in your b90-1 Console
----------------------------------------------------------------------
In b90-1 the game failed to build itself ("[26.3-web] construction failed"
with "Cannot invoke java/util/zip/ZipEntry.isDirectory()Z on null"), then
restarted without one mod and failed the same way again. The cause: Quick
Pack and Polydium read the game's resource-pack zip files and ask Java's
ZipFile.getEntry for files in them. Webcraft answered that on only one of
its call paths. On the others it printed "The engine has no
java.util.zip.ZipFile.getEntry" and gave back nothing, and the resource
reload crashed on that empty answer. Now every call path answers getEntry
(and the other zip methods mods use) from the zip file itself, the way
normal Java does. Quick Pack, Polydium and the other mods run their own
code unchanged.
In the Console you should now see:
- NO "The engine has no java.util.zip.ZipFile.getEntry" line.
- NO "ZipEntry.isDirectory()Z on null" line.
- One new line, which is expected: "[P90-197] engine ZipFile.<method> for
  mods answered by the zip view (call path without an inline cache)".
If "construction failed" still shows, send Kiro the lines around it.


'''
s = s[:a] + new_first + s[b:]
s = s.replace('What is new since preview 3\n---------------------------\n',
              'What is new since preview 3\n---------------------------\n- The zip fix (recipe 197, new in b90-3): see above.\n')
left = [l for l in s.splitlines() if 'b90-2' in l and 'b90-1 and b90-2 files' not in l]
assert not left, left
open(sys.argv[1], 'w', encoding='utf-8').write(s)
print(len(s))
