@echo off
rem Double-click to start the fraud-detection dashboard (all eight ML projects) on http://127.0.0.1:8050/
rem Uses the conda environment "fraudsuite" (conda env create -f environment.yml) when conda is available,
rem otherwise the "python" on PATH. Extra arguments go to run_dashboards.py, e.g. --dataset baf.
setlocal
cd /d "%~dp0"
where conda >nul 2>nul
if %errorlevel%==0 (
    conda run --no-capture-output -n fraudsuite python run_dashboards.py %*
) else (
    python run_dashboards.py %*
)
if errorlevel 1 (
    echo.
    echo The dashboard did not start. Create the environment first: conda env create -f environment.yml
)
pause
