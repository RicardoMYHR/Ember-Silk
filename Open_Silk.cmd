@echo off
setlocal
set "BLENDER=D:\Steam\steamapps\common\Blender\blender.exe"
if not exist "%BLENDER%" set "BLENDER=blender.exe"
set "PROFILE=%~dp0..\..\Saved\EmberSilkSession"
set "STARTUP=--factory-startup"
if exist "%PROFILE%\config\userpref.blend" (
  set "BLENDER_USER_CONFIG=%PROFILE%\config"
  set "BLENDER_USER_DATAFILES=%PROFILE%\datafiles"
  set "BLENDER_USER_SCRIPTS=%PROFILE%\scripts"
  set "STARTUP="
)
start "" "%BLENDER%" %STARTUP% --disable-autoexec "%~dp0EmberVeil_Silk.blend" --python "%~dp0Source\ember_tools.py"
endlocal
