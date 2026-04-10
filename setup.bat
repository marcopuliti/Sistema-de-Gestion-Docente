@echo off
echo === Configurando Sistema de Gestion Docente ===

echo.
echo [1/5] Creando entorno virtual...
python -m venv .venv

echo.
echo [2/5] Activando entorno virtual...
call .venv\Scripts\activate.bat

echo.
echo [3/5] Instalando dependencias...
pip install -r requirements.txt

echo.
echo [4/4] Configuracion de base de datos:
echo   Copie .env.example como .env y complete las credenciales de PostgreSQL
echo   Luego ejecute:
echo     python manage.py migrate
echo     python manage.py createsuperuser
echo     python manage.py runserver

echo.
echo === Setup completado ===
pause
