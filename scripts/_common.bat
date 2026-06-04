@echo off
set "ROOT=%~dp0.."
pushd "%ROOT%" >nul

if exist ".env" (
  for /f "usebackq delims=" %%L in (`python scripts\load_env.py`) do (
    %%L
  )
)

popd >nul