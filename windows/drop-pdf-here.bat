@echo off
chcp 65001 >nul
setlocal
set "EXE=%~dp0pdf2xlsx\pdf2xlsx.exe"
set FAIL=0
if "%~1"=="" (
  echo PDF 파일을 이 파일 위에 끌어다 놓으세요. 여러 개도 됩니다.
  echo 결과 엑셀은 PDF와 같은 폴더에 같은 이름의 .xlsx로 생깁니다. 이미 있으면 뒤에 번호를 붙입니다.
  pause
  exit /b 0
)
:next
if "%~1"=="" goto done
set "OUT=%~dpn1.xlsx"
set N=1
:name
if exist "%OUT%" (
  set "OUT=%~dpn1-%N%.xlsx"
  set /a N+=1
  goto name
)
echo.
echo [%~nx1]
"%EXE%" "%~f1" "%OUT%"
if errorlevel 1 (
  echo 변환하지 못했습니다. 위 메시지를 확인하세요.
  set /a FAIL+=1
)
shift
goto next
:done
echo.
if %FAIL%==0 (
  echo 끝났습니다. 결과 엑셀의 '검산' 시트에서 표와 쪽마다 OK인지 확인하세요.
) else (
  echo PDF %FAIL%개를 변환하지 못했습니다. 위 메시지를 확인하세요. 변환된 엑셀은 '검산' 시트에서 표와 쪽마다 OK인지 확인하세요.
)
pause
