# 🚀 Kurulum Kılavuzu

## Hızlı Başlangıç

### 1️⃣ Projeyi İndirin
```bash
# GitHub'dan klonlayın
git clone https://github.com/ali-3450coder/jarvis-profesyonel-hud.git
cd jarvis-profesyonel-hud

# Veya ZIP olarak indirip açın
```

### 2️⃣ Gereksinimleri Kontrol Edin
```bash
# Python versiyonunu kontrol edin (3.7+ gerekli)
python --version

# tkinter desteğini test edin
python -c "import tkinter; print('tkinter çalışıyor ✅')"
```

### 3️⃣ Bağımlılıkları Yükleyin
```bash
# pygame'i yükleyin (ses için gerekli)
python -m pip install -r requirements.txt

# Veya requirements.txt'den yükleyin
pip install -r requirements.txt
```

### 4️⃣ JARVIS'i Çalıştırın
```bash
# Ana programı çalıştırın
python JARVIS_Professional_HUD.py

# 30 saniye boyunca JARVIS deneyimini yaşayın! 🎯
```

## 🖥️ PC Başlangıcında Otomatik Çalıştırma

### Windows Kurulumu
```cmd
# 1. install_startup.bat dosyasına sağ tıklayın
# 2. "Yönetici olarak çalıştır" seçin
# 3. PC'yi yeniden başlatın

install_startup.bat
```

### Kaldırma
```cmd
# Otomatik başlangıcı kaldırmak için
uninstall_startup.bat
```

## 🔧 Sorun Giderme

### Pygame Kurulum Hatası
```bash
pip install --upgrade pip
pip install pygame
```

### Python PATH Problemi
Windows'da Python'u PATH'e ekleyin veya tam yol kullanın:
```cmd
"C:\Python39\python.exe" JARVIS_Professional_HUD.py
```

### Ses Çıkmıyor
1. `assets/jarvis.wav` dosyasının var olduğunu kontrol edin
2. Windows ses ayarlarını kontrol edin
3. Pygame kurulumunu doğrulayın: `python -c "import pygame; print('OK')"`

### Antivirus Uyarısı
Bazı antivirus programları `.bat` dosyalarını şüpheli görebilir. Güvenli dosya olarak işaretleyin.

---

**🎉 Artık JARVIS'iniz kullanıma hazır!**