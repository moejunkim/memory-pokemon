@echo off
REM 메모리 포켓몬 - Windows exe 빌드 스크립트
REM 사전: pip install pyinstaller pyside6 psutil requests
cd /d %~dp0
echo [*] 빌드 시작...
pyinstaller --noconsole --onefile --name MemoryPokemon --icon "psyduck_icon.ico" windows_pokemon.pyw
echo.
echo [*] 완료! dist\MemoryPokemon.exe 를 확인하세요.
pause
