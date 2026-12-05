@echo off
setlocal
set PYSHACL=.\.venv-rdf\Scripts\pyshacl.exe
set SHAPES=.\rdf\shapes\accountability-spine.shacl.ttl
set ONTOLOGY=.\rdf\ontology\accountability-spine.ttl

echo === Passing example ===
%PYSHACL% -s %SHAPES% -e %ONTOLOGY% -f human .\rdf\examples\passing-report.ttl
set PASS_EXIT=%ERRORLEVEL%

echo.
echo === Failing unresolved exception example ===
%PYSHACL% -s %SHAPES% -e %ONTOLOGY% -f human .\rdf\examples\failing-unresolved-exception.ttl
set FAIL_EXIT=%ERRORLEVEL%

echo.
echo PASS_EXIT=%PASS_EXIT%
echo FAIL_EXIT=%FAIL_EXIT%
echo Expected: PASS_EXIT=0 and FAIL_EXIT=1 because the failing fixture must not conform.
if not "%PASS_EXIT%"=="0" exit /b 10
if not "%FAIL_EXIT%"=="1" exit /b 11
exit /b 0
