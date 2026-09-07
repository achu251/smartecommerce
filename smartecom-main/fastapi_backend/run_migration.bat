@echo off
cd /d "%~dp0"
call venv\Scripts\activate.bat
alembic revision --autogenerate -m "Add reviews"
alembic upgrade head
echo Migration complete.
pause
