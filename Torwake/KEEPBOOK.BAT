@echo off
rem Carries your three books (and the sound setting) from an old TORWAKE.DAT into the new one beside this file.
rem Drag the OLD TORWAKE.DAT onto this file. The old one is only read.
setlocal
set "OLD=%~1"
set "NEW=%~dp0TORWAKE.DAT"
if "%~1"=="" echo Drag your OLD TORWAKE.DAT onto this file.& goto end
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; try { $o=(Resolve-Path -LiteralPath $env:OLD).ProviderPath; $n=(Resolve-Path -LiteralPath $env:NEW).ProviderPath; if ($o -eq $n) { throw 'That is the new TORWAKE.DAT itself. Drag the OLD one, from the card.' }; $at=100352; $len=4096; function Get-Books($p) { $f=[IO.File]::OpenRead($p); try { if ($f.Length -lt $at+$len) { throw ('No books in '+$p) }; [void]$f.Seek($at,0); $b=New-Object byte[] $len; $k=0; while ($k -lt $len) { $r=$f.Read($b,$k,$len-$k); if ($r -le 0) { throw 'The file did not read well.' }; $k+=$r }; return ,$b } finally { $f.Close() } }; $a=Get-Books $o; $c=Get-Books $n; for ($i=0;$i -lt 8;$i++) { for ($j=0;$j -lt 8;$j++) { if ($a[$i*512+$j] -ne $c[$i*512+$j]) { throw 'That TORWAKE.DAT is too old: its books do not fit this version.' } } }; $u=@(); for ($i=0;$i -lt 6;$i++) { if ($a[$i*512+9] -eq 3) { $u+=[int][Math]::Floor($i/2)+1 } elseif ($a[$i*512+9] -ne 0) { throw 'Those books are from a version that does not fit this one.' } }; $u=@($u | Select-Object -Unique); if ($u.Count -eq 0) { throw 'There are no saved books in that file. Nothing was changed.' }; $f=[IO.File]::OpenWrite($n); try { [void]$f.Seek($at,0); $f.Write($a,0,$len) } finally { $f.Close() }; Write-Host ('Done. Books carried over: '+($u -join ', ')+'. Now copy the new TORWAKE.VZ and TORWAKE.DAT to the card.') } catch { Write-Host $_.Exception.Message; exit 1 }"
:end
if not defined NOPAUSE pause
