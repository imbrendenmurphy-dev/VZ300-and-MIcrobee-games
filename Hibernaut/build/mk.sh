"$WINDIR/Microsoft.NET/Framework64/v4.0.30319/csc.exe" -nologo -optimize+ -platform:x64 '-out:build\film.exe' 'tools\Film.cs' 2>&1 | grep -v "warning\|^$" | head -${1:-30}
