@echo off
REM JARVIS HUD Otomatik Başlatma Dosyası
REM Bu dosya PC açılışında çalışır ve JARVIS HUD'ını başlatır

REM Geçerli dizini script'in bulunduğu klasöre değiştir
cd /d "%~dp0"

REM Python'ın yüklü olduğunu kontrol et
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python yüklü değil! Lütfen Python'ı yükleyiniz.
    pause
    exit /b 1
)

REM JARVIS HUD'ını başlat
echo JARVIS HUD başlatılıyor...
python JARVIS_Professional_HUD.py

REM HUD kapandıktan sonra 3 saniye bekle
timeout /t 3 /nobreak >nul

REM Bu pencereyi kapat
exit