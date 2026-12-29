@echo off
cd /d "%~dp0"
echo.
echo ============================================
echo   ECO STRUCT - Actualizar Dashboard
echo ============================================
echo.
echo [1/4] Extrayendo datos y regenerando dashboards (todos los anos)...
echo.

python actualizar_datos.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: No se pudieron extraer los datos o regenerar los dashboards.
echo.
    pause
    exit /b 1
)

echo OK: Datos y dashboards actualizados.
echo.

if exist INFORME_HUERFANAS.txt (
    echo ---
    echo REVISA EL INFORME DE FACTURAS HUERFANAS:
    findstr /C:"TOTAL:" INFORME_HUERFANAS.txt
    echo Detalle en INFORME_HUERFANAS.txt ^(obras con facturas sin certificacion^)
    echo ---
    echo.
)

echo [2/4] Dashboards ya regenerados en el paso 1.
echo.

echo [3/5] Regenerando Excel de todos los anios...
echo.

python crear_excel_completo.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: No se pudo regenerar el Excel.
    echo.
    pause
    exit /b 1
)

echo.
echo OK: Excel actualizado correctamente.
echo.

echo [4/5] Actualizando copia de seguridad...
echo.

python crear_copia_drive.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo AVISO: La copia local se ha creado, pero revise la sincronizacion con Google Drive.
    echo.
)

echo [5/5] Preguntando si quieres subir a GitHub...
echo.

set /p SUBIR="Quieres subir a GitHub Pages? (S/N): "
if /I "%SUBIR%"=="S" (
    call subir_a_github.bat
) else (
    echo.
    echo Abre dashboard.html en tu navegador para ver los cambios.
)

echo.
pause
