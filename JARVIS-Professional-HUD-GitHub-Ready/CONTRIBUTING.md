# 🤝 Projeye Katkıda Bulunma

JARVIS Professional HUD projesine katkıda bulunmak istediğiniz için teşekkürler! 

## 🎯 Katkı Türleri

### 🐛 Hata Bildirimi
- GitHub Issues bölümünü kullanın
- Hatayı detaylarıyla açıklayın
- Python versiyonu ve işletim sistemi bilgilerini ekleyin
- Hata ekran görüntüsü ekleyin (varsa)

### ✨ Özellik Önerisi
- Yeni özellik fikirlerinizi Issue olarak paylaşın
- Özelliğin amacını ve faydasını açıklayın
- Askeri/profesyonel HUD temasına uygun olmasına dikkat edin

### 🔧 Kod Katkısı
- Fork yapın ve kendi branch'inizde çalışın
- Kod stilini koruyun (PEP 8)
- Türkçe comment ve docstring kullanın
- Test edin ve çalıştığından emin olun

## 📝 Kodlama Standartları

### Python Stili
```python
# Türkçe comment'ler kullanın
def hedef_tara():
    """
    Şehirleri tarar ve hedef bilgilerini günceller.
    """
    pass

# Değişken isimleri açıklayıcı olsun
hedef_sehirler = []
nisan_durumu = "tarama"
```

### Renk Paleti (Değiştirmeyin)
- HUD Yeşil: `#00FF41`
- Uyarı Amber: `#FFBF00`
- Kritik Kırmızı: `#FF0000`
- Mavi Aksan: `#00BFFF`

## 🎨 Tasarım Prensipleri

### ✅ Yapın
- Askeri/profesyonel estetiği koruyun
- Minimal ve işlevsel tasarım
- Performans odaklı kod yazın
- Türkçe dokümantasyon

### ❌ Yapmayın
- Oyunsu efektler eklemeyin
- Gereksiz animasyonlar
- CPU yoğun işlemler
- Tema dışı özellikler

## 📊 Test Etme

### Gerekli Testler
```bash
# Temel çalışma testi
python JARVIS_Professional_HUD.py

# Startup script testi
startup_jarvis.bat

# Ses testi
python -c "import pygame; pygame.mixer.init()"
```

### Test Ortamları
- Windows 10/11
- Python 3.7+
- Farklı ekran çözünürlükleri

## 🚀 Pull Request Süreci

1. **Fork** yapın
2. **Feature branch** oluşturun (`git checkout -b yeni-ozellik`)
3. **Commit** yapın (`git commit -m 'Yeni özellik: X'`)
4. **Push** edin (`git push origin yeni-ozellik`)
5. **Pull Request** açın

### PR Checklist
- [ ] Kod çalışıyor ve test edildi
- [ ] Türkçe comment'ler eklendi
- [ ] README.md güncellendi (gerekirse)
- [ ] CHANGELOG.md'ye eklendi
- [ ] Tema ve estetik korundu

## 🏆 Katkıda Bulunanlar

Projeye katkıda bulunan herkesi README.md'de onurlandırıyoruz!

---

**Katkılarınız için teşekkürler! 🎯**