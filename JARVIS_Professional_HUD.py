"""
GERÇEK SAVAŞ KASKI HUD - Profesyonel Askeri Tasarım
Gerçekçi görüş alanı ve minimal müdahale prensibi ile tasarlanmıştır
"""

import tkinter as tk
import time
import math
import random
import sys
import argparse
from pathlib import Path

if sys.platform == "win32":
    try:
        import winsound
    except ImportError:
        winsound = None
else:
    winsound = None

class ProfessionalHelmetHUD:
    def __init__(self, duration=30.0, enable_audio=True):
        # Ana pencere - tam ekran şeffaf overlay
        self.root = tk.Tk()
        self.root.title("Military HUD")
        self.root.attributes('-fullscreen', True)
        self.root.attributes('-topmost', True)
        self.root.attributes('-alpha', 0.85)  # %15 şeffaflık
        self.root.configure(bg='black', cursor='none')
        
        # Ekran boyutları
        self.w = self.root.winfo_screenwidth()
        self.h = self.root.winfo_screenheight()
        self.cx = self.w // 2
        self.cy = self.h // 2
        
        # Canvas - şeffaf arka plan
        self.canvas = tk.Canvas(self.root, width=self.w, height=self.h, 
                               bg='black', highlightthickness=0)
        self.canvas.pack()
        
        # GERÇEKÇİ KASK GÖRÜŞ ALANI (Merkezi %70 tamamen açık)
        self.clear_zone = {
            'left': self.w * 0.15,    # Sol %15 HUD
            'right': self.w * 0.85,   # Sağ %15 HUD  
            'top': self.h * 0.08,     # Üst %8 HUD
            'bottom': self.h * 0.92   # Alt %8 HUD
        }
        
        # Timing - 30 saniye ses senkronlu
        self.start_time = time.time()
        self.total_runtime = max(10.0, float(duration))
        self.boot_time = self.total_runtime * 0.20
        self.operational_time = self.total_runtime * 0.633333
        self.farewell_time = self.total_runtime - self.boot_time - self.operational_time
        self.enable_audio = enable_audio
        
        # Profesyonel askeri renk paleti
        self.colors = {
            'hud_green': '#00FF41',        # Klasik HUD yeşili
            'warning_amber': '#FFBF00',    # Uyarı amber
            'critical_red': '#FF0000',     # Kritik kırmızı
            'info_blue': '#00A0FF',        # Bilgi mavisi
            'status_cyan': '#00FFFF',      # Durum turkuazı
            'text_white': '#FFFFFF',       # Beyaz metin
            'dim_gray': '#404040',         # Soluk gri
            'tactical_orange': '#FF4500',  # Taktik turuncusu
            'secure_purple': '#8000FF'     # Güvenli mor
        }
        
        # Sistem verileri - GERÇEKÇİ ASKERİ
        self.system = {
            'power_percent': 94,
            'comm_signal': 'CLEAR',
            'gps_status': 'LOCKED',
            'threat_level': 'GREEN',
            'mission_time': '00:00:00',
            'squad_count': 4,
            'ammo_count': 150,
            'health_status': 'NOMINAL',
            'temperature': 21,
            'battery_hours': 8.5,
            'network_status': 'SECURE',
            'elevation': 45,
            'bearing': 'N 042°',
            'range_km': 2.3
        }
        
        # Kontrol
        self.closing = False
        self.root.bind('<Escape>', self.quit_hud)
        self.root.bind('<KeyPress>', self.quit_hud)
        self.root.bind('<Button-1>', self.quit_hud)
        
        # Missing attributes initialization
        self.fuel_level = 85.5
        self.detected_targets = [
            {'range': 2.3, 'bearing': 42, 'type': 'HOSTILE', 'id': 'TGT001'},
            {'range': 4.7, 'bearing': 128, 'type': 'UNKNOWN', 'id': 'TGT002'},
            {'range': 1.8, 'bearing': 315, 'type': 'FRIENDLY', 'id': 'TGT003'}
        ]
        
        # Gerçekçi nişangah sistemi için
        self.crosshair_state = 'SCANNING'  # SCANNING, LOCKING, LOCKED, TRACKING
        self.target_lock_time = 0
        self.scan_targets = []  # Tarama hedefleri
        self.current_scan_target = 0
        self.lock_progress = 0
        
        # Türkiye haritası görselini yükle
        self.load_turkey_map_image()
        
        # Eski nokta desenini kaldır - artık harita var
        # self.init_blue_dot_pattern()  # Bu satırı kaldırdık
        
        # Nişangah pozisyonunu 3D dünya merkezine ayarla
        self.crosshair_pos = {'x': self.w // 2, 'y': self.h // 2}  # Tam merkez
        self.scan_speed = 1.5  # Tarama hızı
        
        # Matrix efekti için - GPS veri akışı pencereleri
        self.matrix_windows = []
        self.init_matrix_windows()
        
        self.generate_scan_points()
        
        # Animasyonu başlat
        self.animate()
    
    def load_turkey_map_image(self):
        """Türkiye haritası görselini arka plana yükle - %50 şeffaflık"""
        try:
            # Türkiye haritası overlay'ini oluştur - nişangahın arkasında
            self.create_turkey_map_overlay()
            print("Türkiye haritası overlay'i hazır")
            
        except Exception as e:
            print(f"Türkiye haritası yüklenemedi: {e}")
            self.turkey_map_photo = None
    
    def create_turkey_map_overlay(self):
        """3D Hologram Dünya Tasarımı - attachment'taki gibi"""
        # 3D hologram dünya merkezi - tam ortada
        world_center_x = self.w // 2
        world_center_y = self.h // 2
        
        # Dünya boyutu - ekranın 1/8'i
        world_radius = min(self.w, self.h) // 8
        
        # 3D Dünya hologram verileri
        self.world_hologram = {
            'center_x': world_center_x,
            'center_y': world_center_y,
            'radius': world_radius,
            'grid_lines': [],
            'continents': [],
            'orbit_rings': [],
            'connection_points': [],
            'energy_particles': []
        }
        
        # Dünya grid çizgileri oluştur
        self.create_world_grid()
        
        # Kıta şekillerini oluştur  
        self.create_continents()
        
        # Orbital halkalar
        self.create_orbit_rings()
        
        # Enerji bağlantı noktaları
        self.create_connection_points()
        
        # Enerji parçacıkları
        self.create_energy_particles()
        
        print("3D Hologram Dünya sistemi hazır - nişangah üzerinde dolaşacak")
    
    def create_world_grid(self):
        """Dünya üzerindeki grid çizgilerini oluştur"""
        center_x = self.world_hologram['center_x']
        center_y = self.world_hologram['center_y'] 
        radius = self.world_hologram['radius']
        
        # Enlem çizgileri (yatay)
        for lat in range(-60, 90, 30):  # -60° ile +60° arası, 30° aralıklarla
            points = []
            for lon in range(-180, 180, 10):
                # Küresel koordinat dönüşümü
                lat_rad = math.radians(lat)
                lon_rad = math.radians(lon)
                
                # 3D küre koordinatları
                x_3d = radius * math.cos(lat_rad) * math.cos(lon_rad)
                y_3d = radius * math.cos(lat_rad) * math.sin(lon_rad)
                z_3d = radius * math.sin(lat_rad)
                
                # 2D projeksiyon
                screen_x = center_x + int(x_3d)
                screen_y = center_y - int(z_3d)  # Z yukarı/aşağı
                
                points.append((screen_x, screen_y))
            
            self.world_hologram['grid_lines'].append(points)
        
        # Boylam çizgileri (dikey)
        for lon in range(-150, 180, 30):  # -150° ile +150° arası, 30° aralıklarla
            points = []
            for lat in range(-90, 90, 10):
                lat_rad = math.radians(lat)
                lon_rad = math.radians(lon)
                
                x_3d = radius * math.cos(lat_rad) * math.cos(lon_rad)
                y_3d = radius * math.cos(lat_rad) * math.sin(lon_rad)
                z_3d = radius * math.sin(lat_rad)
                
                screen_x = center_x + int(x_3d)
                screen_y = center_y - int(z_3d)
                
                points.append((screen_x, screen_y))
            
            self.world_hologram['grid_lines'].append(points)
    
    def create_continents(self):
        """Kıta şekillerini oluştur - basitleştirilmiş"""
        center_x = self.world_hologram['center_x']
        center_y = self.world_hologram['center_y']
        radius = self.world_hologram['radius']
        
        # Kıta koordinatları (basitleştirilmiş)
        continents_data = [
            # Kuzey Amerika
            {'lat_center': 45, 'lon_center': -100, 'points': [
                (40, -95), (50, -95), (55, -105), (45, -115), (35, -110), (40, -95)
            ]},
            # Güney Amerika  
            {'lat_center': -15, 'lon_center': -60, 'points': [
                (-5, -65), (-10, -55), (-25, -55), (-35, -65), (-25, -75), (-5, -65)
            ]},
            # Afrika
            {'lat_center': 0, 'lon_center': 20, 'points': [
                (35, 10), (15, 15), (-10, 20), (-35, 25), (-20, 35), (35, 10)
            ]},
            # Avrupa
            {'lat_center': 55, 'lon_center': 20, 'points': [
                (60, 10), (65, 20), (55, 30), (45, 25), (50, 10), (60, 10)
            ]},
            # Asya
            {'lat_center': 35, 'lon_center': 100, 'points': [
                (45, 75), (55, 95), (40, 120), (25, 110), (30, 85), (45, 75)
            ]},
        ]
        
        for continent in continents_data:
            continent_points = []
            for lat, lon in continent['points']:
                lat_rad = math.radians(lat)
                lon_rad = math.radians(lon)
                
                x_3d = radius * math.cos(lat_rad) * math.cos(lon_rad)
                y_3d = radius * math.cos(lat_rad) * math.sin(lon_rad)
                z_3d = radius * math.sin(lat_rad)
                
                screen_x = center_x + int(x_3d)
                screen_y = center_y - int(z_3d)
                
                continent_points.append((screen_x, screen_y))
            
            self.world_hologram['continents'].append(continent_points)
    
    def create_orbit_rings(self):
        """Orbital halkalar oluştur"""
        center_x = self.world_hologram['center_x']
        center_y = self.world_hologram['center_y']
        radius = self.world_hologram['radius']
        
        # 3 farklı orbital halka
        ring_distances = [radius + 20, radius + 40, radius + 60]
        
        for ring_radius in ring_distances:
            ring_points = []
            for angle in range(0, 360, 5):
                angle_rad = math.radians(angle)
                x = center_x + int(ring_radius * math.cos(angle_rad))
                y = center_y + int(ring_radius * math.sin(angle_rad) * 0.3)  # Yassı halka efekti
                ring_points.append((x, y))
            
            self.world_hologram['orbit_rings'].append(ring_points)
    
    def create_connection_points(self):
        """Enerji bağlantı noktaları"""
        center_x = self.world_hologram['center_x']
        center_y = self.world_hologram['center_y']
        radius = self.world_hologram['radius']
        
        # Dünya yüzeyindeki önemli noktalar
        connection_coords = [
            (40, -74),   # New York
            (51, 0),     # Londra  
            (35, 139),   # Tokyo
            (39, 32),    # Ankara
            (-33, 151),  # Sydney
            (55, 37),    # Moskova
        ]
        
        for lat, lon in connection_coords:
            lat_rad = math.radians(lat)
            lon_rad = math.radians(lon)
            
            x_3d = radius * math.cos(lat_rad) * math.cos(lon_rad)
            y_3d = radius * math.cos(lat_rad) * math.sin(lon_rad)
            z_3d = radius * math.sin(lat_rad)
            
            screen_x = center_x + int(x_3d)
            screen_y = center_y - int(z_3d)
            
            self.world_hologram['connection_points'].append({
                'x': screen_x, 
                'y': screen_y,
                'pulse_phase': random.uniform(0, 2*math.pi)
            })
    
    def create_energy_particles(self):
        """Enerji parçacıkları oluştur"""
        center_x = self.world_hologram['center_x']
        center_y = self.world_hologram['center_y']
        radius = self.world_hologram['radius']
        
        # Rastgele enerji parçacıkları
        for _ in range(50):
            # Dünya etrafında rastgele pozisyon
            angle = random.uniform(0, 2*math.pi)
            distance = radius + random.randint(10, 80)
            height_offset = random.randint(-30, 30)
            
            x = center_x + int(distance * math.cos(angle))
            y = center_y + int(distance * math.sin(angle) * 0.3) + height_offset
            
            self.world_hologram['energy_particles'].append({
                'x': x,
                'y': y,
                'speed': random.uniform(0.5, 2.0),
                'angle': angle,
                'distance': distance,
                'brightness': random.uniform(0.3, 1.0)
            })
    
    # ESKİ NOKTA SİSTEMİ KALDIRILDI - 3D HOLOGRAM DÜNYA EKLENDİ
    # Eski init_blue_dot_pattern ve generate_3d_planet_matrix fonksiyonları kaldırıldı
    
    # ESKİ 3D PLANET FONKSIYONLARI KALDIRILDI - 3D HOLOGRAM DÜNYA VAR ARTIK
    
    # ESKİ FONKSIYONLAR TAMAMEN KALDIRILDI - 3D HOLOGRAM DÜNYA AKTİF
    
    # ESKİ TÜRKİYE NOKTA FONKSIYONLARI DA KALDIRILDI - 3D HOLOGRAM DÜNYA KULLANILIYOR
    # ESKİ TÜM NOKTA FONKSIYONLARI TEMİZLENDİ - SADECE 3D HOLOGRAM DÜNYA AKTİF
    
    def draw_turkey_map(self, t):
        """3D Hologram Dünya çizimi - attachment'taki tasarım"""
        if not hasattr(self, 'world_hologram'):
            return
        
        hologram = self.world_hologram
        current_time = t
        
        # 1. Orbital halkaları çiz - alt katman
        for ring_idx, ring_points in enumerate(hologram['orbit_rings']):
            ring_alpha = 0.3 + 0.2 * math.sin(current_time * 0.5 + ring_idx)
            ring_alpha = max(0.1, min(0.5, ring_alpha))
            
            # Halka rengi - mavi tonlar
            ring_color = f"#00{int(100 + ring_alpha * 155):02x}ff"
            
            # Halka noktalarını çiz
            for i in range(len(ring_points)):
                x, y = ring_points[i]
                
                # Halka parlaması
                sparkle = math.sin(current_time * 2 + i * 0.1) * 0.3
                point_alpha = ring_alpha + sparkle
                
                if point_alpha > 0.2:
                    self.canvas.create_oval(x-1, y-1, x+1, y+1,
                                          fill=ring_color, outline="", width=0)
        
        # 2. Dünya grid çizgilerini çiz
        grid_alpha = 0.6 + 0.2 * math.sin(current_time * 0.8)
        grid_color = f"#00{int(150 + grid_alpha * 105):02x}ff"
        
        for line_points in hologram['grid_lines']:
            if len(line_points) > 1:
                for i in range(len(line_points) - 1):
                    x1, y1 = line_points[i]
                    x2, y2 = line_points[i + 1]
                    
                    # Grid çizgisi parlaması
                    line_brightness = 0.4 + 0.3 * math.sin(current_time + i * 0.05)
                    
                    if line_brightness > 0.3:
                        self.canvas.create_line(x1, y1, x2, y2,
                                              fill=grid_color, width=1)
        
        # 3. Kıtaları çiz - dolu alanlar
        continent_alpha = 0.5 + 0.2 * math.sin(current_time * 0.6)
        continent_color = f"#20{int(180 + continent_alpha * 75):02x}ff"
        
        for continent_points in hologram['continents']:
            if len(continent_points) > 2:
                # Kıta dolgularını çiz
                flat_points = []
                for point in continent_points:
                    flat_points.extend(point)
                
                if len(flat_points) >= 6:  # En az 3 nokta
                    self.canvas.create_polygon(flat_points, 
                                             fill=continent_color, 
                                             outline=grid_color, width=1)
        
        # 4. Bağlantı noktalarını çiz - önemli şehirler
        for point in hologram['connection_points']:
            # Nabız efekti
            pulse = math.sin(current_time * 3 + point['pulse_phase'])
            point_size = 3 + int(pulse * 2)
            point_alpha = 0.7 + pulse * 0.3
            
            # Parlaklık rengi
            brightness = int(200 + point_alpha * 55)
            point_color = f"#{brightness:02x}{brightness:02x}ff"
            
            # Ana nokta
            self.canvas.create_oval(
                point['x'] - point_size, point['y'] - point_size,
                point['x'] + point_size, point['y'] + point_size,
                fill=point_color, outline="", width=0
            )
            
            # Halo efekti
            if pulse > 0.5:
                halo_size = point_size + 3
                halo_alpha = (pulse - 0.5) * 0.4
                halo_color = f"#00{int(100 + halo_alpha * 155):02x}ff"
                
                self.canvas.create_oval(
                    point['x'] - halo_size, point['y'] - halo_size,
                    point['x'] + halo_size, point['y'] + halo_size,
                    outline=halo_color, width=2, fill=""
                )
        
        # 5. Enerji parçacıklarını çiz ve hareket ettir
        for particle in hologram['energy_particles']:
            # Parçacık hareketi
            particle['angle'] += particle['speed'] * 0.02
            
            # Yeni pozisyon
            particle['x'] = hologram['center_x'] + int(particle['distance'] * math.cos(particle['angle']))
            particle['y'] = hologram['center_y'] + int(particle['distance'] * math.sin(particle['angle']) * 0.3)
            
            # Parlaklık animasyonu
            brightness_wave = math.sin(current_time * 2 + particle['angle'])
            final_brightness = particle['brightness'] * (0.5 + 0.5 * brightness_wave)
            
            if final_brightness > 0.3:
                particle_color = f"#00{int(120 + final_brightness * 135):02x}ff"
                
                self.canvas.create_oval(
                    particle['x'] - 1, particle['y'] - 1,
                    particle['x'] + 1, particle['y'] + 1,
                    fill=particle_color, outline="", width=0
                )
        
        # 6. Ana dünya küresinin kenar ışığı
        sphere_center_x = hologram['center_x']
        sphere_center_y = hologram['center_y'] 
        sphere_radius = hologram['radius']
        
        # Küre kenar parlaması
        glow_intensity = 0.4 + 0.3 * math.sin(current_time * 0.7)
        glow_color = f"#00{int(180 + glow_intensity * 75):02x}ff"
        
        # Çok ince kenar çizgisi
        self.canvas.create_oval(
            sphere_center_x - sphere_radius, sphere_center_y - sphere_radius,
            sphere_center_x + sphere_radius, sphere_center_y + sphere_radius,
            outline=glow_color, width=2, fill=""
        )

    def init_matrix_windows(self):
        """Hacker temalı terminal pencerelerini başlat - sıralı açılış"""
        # 3 terminal penceresi - çakışmasız düzen: 2 sol, 1 sağ (daha fazla aşağı)
        window_configs = [
            {
                'x': 50, 'y': 220,  # Sol üst (180 → 220, +40px daha aşağı)
                'width': 450, 'height': 250,
                'title': 'Command Prompt - SYSTEM_BREACH',
                'data_type': 'hacker',
                'delay': 0  # İlk terminal hemen
            },
            {
                'x': 50, 'y': 490,  # Sol alt (450 → 490, +40px daha aşağı)
                'width': 450, 'height': 250,
                'title': 'Windows PowerShell - DATA_MINING', 
                'data_type': 'network',
                'delay': 4  # 4 saniye sonra
            },
            {
                'x': self.w - 500, 'y': self.cy - 55,  # Sağ orta (-95 → -55, +40px daha aşağı)
                'width': 450, 'height': 250,
                'title': 'Ubuntu Terminal - NEURAL_LINK',
                'data_type': 'ai', 
                'delay': 8  # 8 saniye sonra
            }
        ]
        
        for config in window_configs:
            window = {
                'x': config['x'],
                'y': config['y'],
                'width': config['width'],
                'height': config['height'],
                'title': config['title'],
                'data_type': config['data_type'],
                'delay': config['delay'],
                'lines': [],
                'scroll_offset': 0,
                'active': False,  # Başlangıçta kapalı
                'appeared': False
            }
            
            # Her pencere için veri satırları oluştur - kısa ve öz
            line_count = 18  # Tüm terminaller için aynı, taşmayacak boyut
            for i in range(line_count):
                line = {
                    'text': self.generate_gps_data_line(config['data_type']),
                    'age': i * 0.1,
                    'update_timer': random.randint(30, 120),
                    'start_time': time.time() + i * 0.5  # Typing efekti için
                }
                window['lines'].append(line)
            
            self.matrix_windows.append(window)
    
    def generate_gps_data_line(self, data_type):
        """Gerçek terminal komutları - taşmayacak boyutta"""
        if data_type == 'hacker':
            # Command Prompt komutları
            cmd_commands = [
                'dir C:\\ /s /b | findstr "password"',
                'net user hacker P@ssw0rd123 /add',
                'net localgroup administrators hacker /add', 
                'netsh wlan show profiles',
                'systeminfo | findstr /B /C:"OS Name"',
                'tasklist | findstr "explorer"',
                'netstat -an | findstr LISTENING',
                'ipconfig /all',
                'whoami /priv',
                'reg query HKLM\\SOFTWARE\\Microsoft',
                'schtasks /create /tn "backdoor"',
                'powershell -exec bypass -c "iex"'
            ]
            return random.choice(cmd_commands)
        elif data_type == 'network':
            # PowerShell network komutları
            ps_commands = [
                'Get-NetAdapter | Where-Object Status -eq "Up"',
                'Test-NetConnection -ComputerName google.com',
                'Get-Process | Where-Object CPU -gt 50',
                'Invoke-WebRequest -Uri "malicious-site.com"',
                'Get-WmiObject -Class Win32_NetworkAdapter',
                'Start-Job -ScriptBlock { ping 8.8.8.8 }',
                'Get-EventLog -LogName Security -Newest 10',
                'Set-ExecutionPolicy Unrestricted -Force',
                'Import-Module ActiveDirectory',
                'Get-ADUser -Filter * | Select Name',
                'Invoke-Command -ComputerName target-pc',
                'New-PSSession -ComputerName 192.168.1.100'
            ]
            return random.choice(ps_commands)
        else:  # ai
            # Linux terminal AI komutları
            linux_commands = [
                'sudo python3 neural_hack.py --target brain',
                'chmod +x consciousness_breach.sh',
                './mind_control --subjects 1000000',
                'docker run -d ai_swarm:latest',
                'curl -X POST neural-api.com/hijack',
                'ssh ai-server@quantum.net -p 2222',
                'python3 -c "import consciousness; c.override()"',
                'grep -r "human_emotion" /brain/cortex/',
                'find /memory -name "*.trauma" -delete',
                'nohup ./singularity &',
                'kill -9 $(pgrep human_consciousness)',
                'cat /dev/brain | base64 -d > mind.dump'
            ]
            return random.choice(linux_commands)
    
    def update_matrix_windows(self, t):
        """GPS veri pencerelerini güncelle - sıralı açılış"""
        # Pencereleri sıra ile aktifleştir
        for window in self.matrix_windows:
            if not window['appeared'] and t >= window['delay']:
                window['active'] = True
                window['appeared'] = True
                
            if not window['active']:
                continue
                
            # Scroll efekti
            window['scroll_offset'] += 0.8  # Daha hızlı scroll
            if window['scroll_offset'] > 15:
                window['scroll_offset'] = 0
                # Yeni satır ekle, eski satırı çıkar
                window['lines'].pop(0)
                new_line = {
                    'text': self.generate_gps_data_line(window['data_type']),
                    'age': 0,
                    'update_timer': random.randint(30, 120),
                    'start_time': time.time()  # Yeni satır için typing başlangıcı
                }
                window['lines'].append(new_line)
            
            # Satırları güncelle
            for line in window['lines']:
                line['age'] += 0.02
                line['update_timer'] -= 1
                if line['update_timer'] <= 0:
                    line['text'] = self.generate_gps_data_line(window['data_type'])
                    line['update_timer'] = random.randint(60, 180)
                    line['start_time'] = time.time()  # Yeni text için typing başlangıcı
    
    def draw_matrix_windows(self, t):
        """Gerçek terminal komut satırları - kod akış efekti"""
        
        # Terminal pencerelerini zamanlı açma
        current_time = t
        
        for window in self.matrix_windows:
            # Zaman kontrolü - sıralı açılış
            if current_time < window['delay']:
                continue
                
            if not window['appeared']:
                window['appeared'] = True
                window['active'] = True
            
            if not window['active']:
                continue
            
            # Terminal penceresi - gerçek cmd/terminal stili
            self.canvas.create_rectangle(
                window['x'], window['y'],
                window['x'] + window['width'], window['y'] + window['height'],
                fill='#000000', outline='#333333', width=2
            )
            
            # Terminal başlık çubuğu - Windows/Linux stili
            self.canvas.create_rectangle(
                window['x'], window['y'],
                window['x'] + window['width'], window['y'] + 22,
                fill='#1e1e1e', outline='#333333', width=1
            )
            
            # Terminal başlığı - gerçek terminal gibi
            title_color = '#CCCCCC'
            if 'Command Prompt' in window['title']:
                title_color = '#FFFFFF'
            elif 'PowerShell' in window['title']: 
                title_color = '#012456'
            elif 'Ubuntu' in window['title']:
                title_color = '#E95420'
                
            self.canvas.create_text(
                window['x'] + 6, window['y'] + 11,
                text=window['title'], fill=title_color,
                font=('Segoe UI', 8), anchor='w'
            )
            
            # Terminal kontrol butonları (minimize, maximize, close)
            # Close butonu
            self.canvas.create_rectangle(
                window['x'] + window['width'] - 18, window['y'] + 4,
                window['x'] + window['width'] - 4, window['y'] + 18,
                fill='#E81123', outline='#E81123'
            )
            self.canvas.create_text(
                window['x'] + window['width'] - 11, window['y'] + 11,
                text='×', fill='#FFFFFF', font=('Arial', 8, 'bold')
            )
            
            # Minimize butonu  
            self.canvas.create_rectangle(
                window['x'] + window['width'] - 36, window['y'] + 4,
                window['x'] + window['width'] - 22, window['y'] + 18,
                fill='#666666', outline='#666666'
            )
            self.canvas.create_text(
                window['x'] + window['width'] - 29, window['y'] + 11,
                text='−', fill='#FFFFFF', font=('Arial', 8, 'bold')
            )
            
            # Hacker komutları - terminal kod akış efekti
            line_height = 14
            start_y = window['y'] + 30
            
            for i, line in enumerate(window['lines']):
                y_pos = start_y + (i * line_height) - window['scroll_offset']
                
                # Terminal içinde görünür alan kontrolü
                if y_pos > window['y'] + 28 and y_pos < window['y'] + window['height'] - 5:
                    # Terminal cursor ve prompt
                    alpha = max(0.6, 1.0 - line['age'] * 1.0)
                    
                    # Gerçek terminal prompt ve renkleri
                    if window['data_type'] == 'hacker':
                        prompt_color = self.fade_color('#FFFFFF', alpha)  # Beyaz prompt
                        text_color = self.fade_color('#FFFFFF', alpha * 0.9)
                        prompt = 'C:\\Users\\Admin> '  # Windows CMD prompt
                    elif window['data_type'] == 'network':
                        prompt_color = self.fade_color('#012456', alpha)  # PowerShell mavisi
                        text_color = self.fade_color('#FFFFFF', alpha * 0.9) 
                        prompt = 'PS C:\\Users\\Admin> '  # PowerShell prompt
                    else:  # ai
                        prompt_color = self.fade_color('#00FF00', alpha)  # Linux yeşili
                        text_color = self.fade_color('#FFFFFF', alpha * 0.9)
                        prompt = 'admin@neural-net:~$ '  # Linux bash prompt
                    
                    # Prompt çiz
                    self.canvas.create_text(
                        window['x'] + 8, y_pos,
                        text=prompt, fill=prompt_color,
                        font=('Consolas', 9, 'bold'), anchor='w'
                    )
                    
                    # Komut çiz - typing efekti için karakterleri kademeli göster
                    command_text = line['text']
                    typing_progress = min(1.0, (time.time() - line.get('start_time', time.time())) * 2)
                    visible_chars = int(len(command_text) * typing_progress)
                    display_command = command_text[:visible_chars]
                    
                    # Terminal cursor efekti
                    cursor = '_' if int(time.time() * 2) % 2 == 0 and visible_chars < len(command_text) else ''
                    
                    self.canvas.create_text(
                        window['x'] + 8 + len(prompt) * 7, y_pos,
                        text=display_command + cursor, fill=text_color,
                        font=('Consolas', 8), anchor='w'
                    )
    
    def generate_scan_points(self):
        """3D Hologram Dünya üzerinde tarama noktaları - önemli şehirler"""
        self.scan_targets = []
        
        if not hasattr(self, 'world_hologram'):
            return
        
        # 3D Dünya merkezi ve yarıçapı
        center_x = self.world_hologram['center_x']
        center_y = self.world_hologram['center_y']
        radius = self.world_hologram['radius']
        
        # Dünya üzerindeki önemli şehirler - gerçek koordinatlar
        world_cities = [
            {'lat': 40.7, 'lon': -74.0, 'name': 'New York', 'country': 'USA'},
            {'lat': 51.5, 'lon': -0.1, 'name': 'London', 'country': 'UK'},
            {'lat': 35.7, 'lon': 139.7, 'name': 'Tokyo', 'country': 'Japan'},
            {'lat': 39.9, 'lon': 32.9, 'name': 'Ankara', 'country': 'Turkey'},
            {'lat': -33.9, 'lon': 151.2, 'name': 'Sydney', 'country': 'Australia'},
            {'lat': 55.8, 'lon': 37.6, 'name': 'Moscow', 'country': 'Russia'},
            {'lat': 48.9, 'lon': 2.3, 'name': 'Paris', 'country': 'France'},
            {'lat': 39.9, 'lon': 116.4, 'name': 'Beijing', 'country': 'China'},
            {'lat': 41.0, 'lon': 29.0, 'name': 'Istanbul', 'country': 'Turkey'},
            {'lat': -22.9, 'lon': -43.2, 'name': 'Rio de Janeiro', 'country': 'Brazil'},
        ]
        
        for city in world_cities:
            lat = city['lat']
            lon = city['lon']
            
            # Küresel koordinatları ekran koordinatlarına çevir
            lat_rad = math.radians(lat)
            lon_rad = math.radians(lon)
            
            # 3D küre projeksiyon
            x_3d = radius * math.cos(lat_rad) * math.cos(lon_rad)
            y_3d = radius * math.cos(lat_rad) * math.sin(lon_rad)
            z_3d = radius * math.sin(lat_rad)
            
            # 2D ekran koordinatları
            screen_x = center_x + int(x_3d)
            screen_y = center_y - int(z_3d)
            
            # Görünür yarımküredeki şehirleri ekle
            if y_3d >= -radius * 0.3:  # Ön yarımküre
                city_info = {
                    'x': screen_x,
                    'y': screen_y,
                    'type': city['name'].upper().replace(' ', '_'),
                    'city': city['name'],
                    'country': city['country'],
                    'lat': lat,
                    'lon': lon,
                    'range': round(random.uniform(1.5, 25.8), 1),
                    'elevation': random.randint(-50, 8800),
                    'threat': random.choice(['SECURE', 'CAUTION', 'ALERT']),
                    'signal': round(random.uniform(65, 99), 1),
                    'bearing': random.randint(0, 359),
                    'population': random.randint(1000000, 40000000),
                    'depth': y_3d / radius  # Derinlik faktörü
                }
                self.scan_targets.append(city_info)
    
    def quit_hud(self, event=None):
        self.closing = True
        self.root.after(100, self.root.destroy)
    
    def fade_color(self, hex_color, alpha):
        """Renk alpha kontrolü"""
        if hex_color.startswith('#'):
            r = int(hex_color[1:3], 16)
            g = int(hex_color[3:5], 16)
            b = int(hex_color[5:7], 16)
            return f'#{int(r*alpha):02x}{int(g*alpha):02x}{int(b*alpha):02x}'
        return hex_color
    
    def animate(self):
        """Ana döngü - doğru render sırası: Giriş → Dünya → Nişangah → Bilgiler"""
        if self.closing:
            return
            
        elapsed = time.time() - self.start_time
        self.canvas.delete('all')
        
        # DOĞRU SIRALAMA:
        
        if elapsed < self.boot_time:
            # 1. BOOT SEKVANSI (0-6 saniye) - Sadece giriş animasyonları
            progress = elapsed / self.boot_time
            self.draw_boot_sequence(progress, elapsed)
            
        elif elapsed < self.boot_time + self.operational_time:
            # 2. OPERASYONEL DÖNEM (6-25 saniye) - Tüm sistemler aktif
            
            # 2a. Arka plan - Terminal pencereleri (en arkada)
            self.draw_matrix_windows(elapsed)
            
            # 2b. 3D DÜNYA HARİTASI (ortada - nişangahın arkasında)  
            self.draw_turkey_map(elapsed)
            
            # 2c. Ana tactical HUD sistemleri
            self.draw_tactical_hud(elapsed)
            
            # 2d. NİŞANGAH SİSTEMİ (en üstte ve belirgin)
            self.draw_enhanced_crosshair(elapsed)
            
            # 2e. BİLGİLENDİRİCİ MESAJLAR (en üst katman)
            self.draw_info_messages(elapsed)
            
        elif elapsed < self.total_runtime:
            # 3. VEDA SEKVANSINI (25-30 saniye)
            farewell_progress = (elapsed - (self.boot_time + self.operational_time)) / self.farewell_time
            self.draw_farewell_sequence(farewell_progress, elapsed)
        else:
            self.quit_hud()
        
        # 30 FPS - düşük CPU
        self.root.after(33, self.animate)
    
    def draw_enhanced_crosshair(self, t):
        """Geliştirilmiş, daha belirgin nişangah sistemi"""
        # Nişangah pozisyonu güncelle
        self.update_crosshair_behavior(t)
        
        crosshair_x = self.crosshair_pos['x']
        crosshair_y = self.crosshair_pos['y']
        
        # Nişangah durumuna göre renk ve boyut
        if self.crosshair_state == 'SCANNING':
            crosshair_color = '#00FF41'  # Parlak yeşil
            crosshair_size = 25
            line_width = 3
        elif self.crosshair_state == 'LOCKING':
            crosshair_color = '#FFBF00'  # Amber
            crosshair_size = 28
            line_width = 4
        elif self.crosshair_state == 'LOCKED':
            crosshair_color = '#FF0000'  # Kırmızı
            crosshair_size = 30
            line_width = 5
        else:
            crosshair_color = '#00FF41'
            crosshair_size = 25
            line_width = 3
        
        # Dinamik parlaklık efekti
        pulse = math.sin(t * 4) * 0.3 + 0.7
        brightness = int(255 * pulse)
        
        # Ana nişangah çizgileri - daha kalın ve belirgin
        gap = 8  # Merkez boşluk
        
        # Çapraz çizgiler
        lines = [
            # Yatay
            (crosshair_x - crosshair_size, crosshair_y, crosshair_x - gap, crosshair_y),
            (crosshair_x + gap, crosshair_y, crosshair_x + crosshair_size, crosshair_y),
            # Dikey  
            (crosshair_x, crosshair_y - crosshair_size, crosshair_x, crosshair_y - gap),
            (crosshair_x, crosshair_y + gap, crosshair_x, crosshair_y + crosshair_size),
        ]
        
        for line in lines:
            self.canvas.create_line(line[0], line[1], line[2], line[3],
                                  fill=crosshair_color, width=line_width)
            
            # Glow efekti - dış hat
            self.canvas.create_line(line[0], line[1], line[2], line[3],
                                  fill=crosshair_color, width=line_width+2,
                                  stipple='gray50')
        
        # Merkez nokta
        center_size = 3
        self.canvas.create_oval(
            crosshair_x - center_size, crosshair_y - center_size,
            crosshair_x + center_size, crosshair_y + center_size,
            fill=crosshair_color, outline="", width=0
        )
        
        # Dönen dış halka - tracking efekti
        if self.crosshair_state in ['LOCKING', 'LOCKED']:
            rotation = t * 50  # Hız
            ring_radius = crosshair_size + 10
            
            for i in range(0, 360, 45):  # 8 nokta
                angle = math.radians(i + rotation)
                ring_x = crosshair_x + int(ring_radius * math.cos(angle))
                ring_y = crosshair_y + int(ring_radius * math.sin(angle))
                
                self.canvas.create_oval(
                    ring_x - 2, ring_y - 2, ring_x + 2, ring_y + 2,
                    fill=crosshair_color, outline="", width=0
                )
    
    def draw_info_messages(self, t):
        """Geliştirilmiş bilgilendirici mesajlar - dinamik ve mantıksal"""
        
        # Zaman aşamalarına göre farklı mesajlar
        if t < self.boot_time:
            # Boot aşaması mesajları
            boot_progress = t / self.boot_time
            messages = {
                'system': {
                    'text': 'JARVIS INITIALIZING...',
                    'x': self.w - 280, 'y': 50,
                    'color': '#FFBF00'
                },
                'progress': {
                    'text': f'BOOT: {int(boot_progress * 100)}%',
                    'x': self.w - 280, 'y': 80,
                    'color': '#00FF41'
                }
            }
        elif t < self.boot_time + self.operational_time:
            # Operasyonel mesajlar
            messages = {
                'system_status': {
                    'text': 'JARVIS ONLINE',
                    'x': self.w - 250, 'y': 40,
                    'color': '#00FF41'
                },
                'world_status': {
                    'text': '3D HOLOGRAM ACTIVE',
                    'x': self.w - 250, 'y': 70,
                    'color': '#00FFFF'
                },
                'scanning_mode': {
                    'text': f'MODE: {self.crosshair_state}',
                    'x': self.w - 250, 'y': 100,
                    'color': '#00A0FF'
                }
            }
            
            # Hedef bilgisi - döngülü gösterim
            if hasattr(self, 'scan_targets') and self.scan_targets:
                target_idx = int(t * 0.3) % len(self.scan_targets)
                current_target = self.scan_targets[target_idx]
                
                messages['target'] = {
                    'text': f'TARGET: {current_target["city"]}',
                    'x': self.w - 250, 'y': 130,
                    'color': '#FFBF00'
                }
                
                # Koordinat ve ülke bilgisi
                messages['location'] = {
                    'text': f'{current_target["country"]}',
                    'x': self.w - 250, 'y': 160,
                    'color': '#FFFFFF'
                }
                
                # Tehdit seviyesi
                threat_color = {'SECURE': '#00FF41', 'CAUTION': '#FFBF00', 'ALERT': '#FF0000'}
                messages['threat'] = {
                    'text': f'THREAT: {current_target["threat"]}',
                    'x': self.w - 250, 'y': 190,
                    'color': threat_color.get(current_target["threat"], '#FFFFFF')
                }
        else:
            # Kapatma mesajları
            messages = {
                'shutdown': {
                    'text': 'JARVIS SHUTTING DOWN',
                    'x': self.w - 280, 'y': 50,
                    'color': '#FF4500'
                }
            }
        
        # Sol üst - Sistem zamanı ve durum
        time_remaining = max(0, self.total_runtime - t)
        status_messages = {
            'time': {
                'text': f'TIME: {time_remaining:.1f}s',
                'x': 50, 'y': 40,
                'color': '#FFFFFF'
            },
            'fps': {
                'text': 'FPS: 30',
                'x': 50, 'y': 70,
                'color': '#00FF41'
            }
        }
        
        # Tüm mesajları birleştir
        all_messages = {**messages, **status_messages}
        
        # Mesajları çiz - geliştirilmiş stil
        for msg_key, msg_data in all_messages.items():
            # Dinamik parlaklık - her mesaj farklı frekans
            wave_offset = hash(msg_key) % 100 / 100.0
            alpha_wave = math.sin(t * 1.5 + wave_offset * 6.28) * 0.15 + 0.85
            
            # Metin boyutları
            text_width = len(msg_data['text']) * 7
            text_height = 16
            padding = 6
            
            # Modern HUD kutu tasarımı
            self.canvas.create_rectangle(
                msg_data['x'] - padding, msg_data['y'] - padding,
                msg_data['x'] + text_width + padding, msg_data['y'] + text_height,
                fill='#001122', outline=msg_data['color'], 
                width=1, stipple=''
            )
            
            # İç glow efekti
            self.canvas.create_rectangle(
                msg_data['x'] - padding + 1, msg_data['y'] - padding + 1,
                msg_data['x'] + text_width + padding - 1, msg_data['y'] + text_height - 1,
                fill='', outline=msg_data['color'], 
                width=1, stipple='gray12'
            )
            
            # Metin - dinamik parlaklık ile
            text_color = msg_data['color']
            self.canvas.create_text(
                msg_data['x'], msg_data['y'],
                text=msg_data['text'],
                fill=text_color,
                font=('Consolas', 9, 'bold'),
                anchor='w'
            )
    
    def draw_boot_sequence(self, progress, t):
        """Pilot perspektifi - dinamik kask başlatma sekvansı"""
        alpha = min(progress * 1.5, 0.9)
        
        # KASK ÇERÇEVE SİMÜLASYONU
        self.draw_helmet_frame_simulation(progress, alpha, t)
        
        # DİNAMİK DÜNYA TARAMASI
        if progress > 0.2:
            self.draw_world_scanning(progress, alpha, t)
        
        # SİSTEM AKTİVASYONU - KADEMELI
        if progress > 0.1:
            self.draw_progressive_system_activation(progress, alpha, t)
            
        # KOORDİNAT ODAKLAMA SİSTEMİ
        if progress > 0.4:
            self.draw_coordinate_focus_system(progress, alpha, t)
            
        # GEOMETRİK DÜNYA HARITALAMA
        if progress > 0.6:
            self.draw_geometric_world_mapping(progress, alpha, t)
            
    def draw_helmet_frame_simulation(self, progress, alpha, t):
        """Kask çerçevesi görsel simülasyonu"""
        # Kask visor sınırları - gerçekçi
        visor_top = self.h * 0.12
        visor_bottom = self.h * 0.88
        
        # Kask üst çerçeve
        frame_alpha = alpha * (0.3 + 0.2 * math.sin(t * 3))
        self.canvas.create_rectangle(0, 0, self.w, visor_top,
                                    fill=self.fade_color('#000000', frame_alpha * 0.8),
                                    outline='')
        
        # Kask alt çerçeve
        self.canvas.create_rectangle(0, visor_bottom, self.w, self.h,
                                    fill=self.fade_color('#000000', frame_alpha * 0.8),
                                    outline='')
        
        # Çerçeve kenar ışıkları - dinamik
        edge_pulse = 0.5 + 0.5 * math.sin(t * 4)
        self.canvas.create_line(0, visor_top, self.w, visor_top,
                               fill=self.fade_color(self.colors['info_blue'], alpha * edge_pulse),
                               width=2)
        self.canvas.create_line(0, visor_bottom, self.w, visor_bottom,
                               fill=self.fade_color(self.colors['info_blue'], alpha * edge_pulse),
                               width=2)
        
        # Kask içi bilgi panosu - üst merkez
        if progress > 0.15:
            panel_y = visor_top - 40
            hud_pulse = 0.7 + 0.3 * math.sin(t * 2.5)
            
            self.canvas.create_text(self.cx, panel_y,
                                   text="TACTICAL HELMET SYSTEM ONLINE",
                                   fill=self.fade_color(self.colors['hud_green'], alpha * hud_pulse),
                                   font=('Courier', 12, 'bold'),
                                   anchor='center')
                                   
            self.canvas.create_text(self.cx, panel_y + 20,
                                   text="PILOT INTERFACE v3.2.1",
                                   fill=self.fade_color(self.colors['status_cyan'], alpha * 0.8),
                                   font=('Courier', 8),
                                   anchor='center')
    
    def draw_world_scanning(self, progress, alpha, t):
        """Dünya tarama ve analiz sistemi"""
        scan_progress = (progress - 0.2) / 0.8
        
        # Merkez tarama çemberleri - genişleyen
        for i in range(4):
            radius = (80 + i * 60) * scan_progress
            scan_alpha = alpha * (0.8 - i * 0.15) * (1 - scan_progress * 0.5)
            
            if radius > 10:
                self.canvas.create_oval(self.cx - radius, self.cy - radius,
                                       self.cx + radius, self.cy + radius,
                                       outline=self.fade_color(self.colors['hud_green'], scan_alpha),
                                       width=1)
        
        # Tarama ışınları - dönen
        beam_count = 8
        for i in range(beam_count):
            beam_angle = (t * 120 + i * (360/beam_count)) % 360
            beam_length = 150 * scan_progress
            
            beam_x = self.cx + math.cos(math.radians(beam_angle)) * beam_length
            beam_y = self.cy + math.sin(math.radians(beam_angle)) * beam_length
            
            beam_alpha = alpha * (0.3 + 0.2 * math.sin(t * 3 + i))
            self.canvas.create_line(self.cx, self.cy, beam_x, beam_y,
                                   fill=self.fade_color(self.colors['tactical_orange'], beam_alpha),
                                   width=1)
        
        # Çevresel analiz noktaları
        if scan_progress > 0.3:
            point_count = 12
            for i in range(point_count):
                point_angle = i * (360/point_count)
                point_distance = 200
                px = self.cx + math.cos(math.radians(point_angle)) * point_distance
                py = self.cy + math.sin(math.radians(point_angle)) * point_distance
                
                # Ekran sınırları içindeki noktalar
                if 50 < px < self.w - 50 and 100 < py < self.h - 100:
                    point_pulse = 0.5 + 0.5 * math.sin(t * 4 + i * 0.5)
                    point_size = 3 + math.sin(t * 2 + i) * 1
                    
                    self.canvas.create_oval(px - point_size, py - point_size,
                                           px + point_size, py + point_size,
                                           fill=self.fade_color(self.colors['warning_amber'], alpha * point_pulse))
    
    def draw_progressive_system_activation(self, progress, alpha, t):
        """Kademeli sistem aktivasyonu"""
        systems = [
            ("OPTIC SYSTEMS", 0.15, self.colors['hud_green']),
            ("SENSOR ARRAY", 0.25, self.colors['info_blue']),
            ("TACTICAL NET", 0.35, self.colors['status_cyan']),
            ("WEAPON LINK", 0.45, self.colors['warning_amber']),
            ("THREAT DETECT", 0.55, self.colors['tactical_orange']),
            ("AI PROCESSOR", 0.65, self.colors['secure_purple']),
            ("COMBAT READY", 0.85, self.colors['critical_red'])
        ]
        
        # Sol panel - dinamik aktivasyon
        panel_x = 40
        start_y = 120
        
        for i, (system, threshold, color) in enumerate(systems):
            y = start_y + i * 25
            
            if progress > threshold:
                # Sistem aktif
                status_pulse = 0.7 + 0.3 * math.sin(t * 3 + i)
                status_text = "ONLINE"
                status_color = color
                
                # Aktivasyon efekti
                activation_width = min(150, (progress - threshold) * 300)
                self.canvas.create_rectangle(panel_x - 5, y - 8,
                                           panel_x + activation_width, y + 8,
                                           fill=self.fade_color(color, alpha * 0.2),
                                           outline='')
            else:
                # Sistem bekleme
                status_pulse = 0.3
                status_text = "STANDBY"
                status_color = self.colors['dim_gray']
            
            # Sistem adı
            self.canvas.create_text(panel_x, y - 5,
                                   text=system,
                                   fill=self.fade_color(self.colors['text_white'], alpha),
                                   font=('Courier', 9),
                                   anchor='w')
            
            # Durum
            self.canvas.create_text(panel_x, y + 8,
                                   text=f"[{status_text}]",
                                   fill=self.fade_color(status_color, alpha * status_pulse),
                                   font=('Courier', 8, 'bold'),
                                   anchor='w')
    
    def draw_coordinate_focus_system(self, progress, alpha, t):
        """Koordinat odaklama sistemi"""
        focus_progress = (progress - 0.4) / 0.6
        
        # Sağ panel - koordinat belirleme
        panel_x = self.w - 250
        panel_y = 150
        
        # Hedef koordinat simülasyonu
        target_coords = [
            ("LAT: 41.0082° N", self.colors['hud_green']),
            ("LON: 28.9784° E", self.colors['hud_green']),
            ("ALT: 45m MSL", self.colors['info_blue']),
            ("GRID: 35S 0677193", self.colors['status_cyan']),
            ("BEARING: 042°", self.colors['warning_amber']),
            ("DISTANCE: 2.3km", self.colors['tactical_orange'])
        ]
        
        for i, (coord, color) in enumerate(target_coords):
            if focus_progress > i * 0.15:
                coord_y = panel_y + i * 20
                coord_alpha = alpha * (0.6 + 0.4 * math.sin(t * 2 + i))
                
                # Koordinat çerçevesi
                self.canvas.create_rectangle(panel_x - 10, coord_y - 8,
                                           panel_x + 150, coord_y + 8,
                                           outline=self.fade_color(color, coord_alpha * 0.5),
                                           width=1)
                
                # Koordinat metni
                self.canvas.create_text(panel_x, coord_y,
                                       text=coord,
                                       fill=self.fade_color(color, coord_alpha),
                                       font=('Courier', 10),
                                       anchor='w')
        
        # Odak hedefi - merkez alt
        if focus_progress > 0.5:
            target_size = 40 * (focus_progress - 0.5) * 2
            target_alpha = alpha * (0.8 + 0.2 * math.sin(t * 5))
            
            # Hedef çerçevesi
            target_x = self.cx
            target_y = self.cy + 100
            
            self.canvas.create_rectangle(target_x - target_size, target_y - target_size//2,
                                        target_x + target_size, target_y + target_size//2,
                                        outline=self.fade_color(self.colors['critical_red'], target_alpha),
                                        width=2)
            
            # Hedef bilgisi
            self.canvas.create_text(target_x, target_y,
                                   text="TARGET ACQUIRED",
                                   fill=self.fade_color(self.colors['critical_red'], target_alpha),
                                   font=('Courier', 10, 'bold'),
                                   anchor='center')
    
    def draw_geometric_world_mapping(self, progress, alpha, t):
        """Geometrik dünya haritalama"""
        map_progress = (progress - 0.6) / 0.4
        
        # 3D grid ağı simülasyonu
        grid_count = 15
        grid_spacing = 40
        
        for i in range(grid_count):
            for j in range(grid_count):
                # Perspektif hesaplaması
                base_x = (i - grid_count//2) * grid_spacing + self.cx
                base_y = (j - grid_count//2) * grid_spacing + self.cy
                
                # 3D derinlik efekti
                depth = math.sin(t * 0.5 + i * 0.2 + j * 0.1) * 20
                perspective_x = base_x + depth * 0.3
                perspective_y = base_y + depth * 0.2
                
                # Ekran sınırları kontrolü
                if (50 < perspective_x < self.w - 50 and 
                    150 < perspective_y < self.h - 150):
                    
                    # Grid noktası
                    point_alpha = alpha * map_progress * (0.3 + 0.2 * math.sin(t + i + j))
                    point_size = 1 + abs(depth) * 0.1
                    
                    self.canvas.create_oval(perspective_x - point_size, perspective_y - point_size,
                                           perspective_x + point_size, perspective_y + point_size,
                                           fill=self.fade_color(self.colors['info_blue'], point_alpha))
        
        # Dünya analiz verileri - alt panel
        if map_progress > 0.3:
            data_y = self.h - 80
            world_data = [
                "TERRAIN: URBAN", "WEATHER: CLEAR", "VISIBILITY: 15km",
                "WIND: 12km/h NE", "TEMP: 21°C", "HUMIDITY: 65%"
            ]
            
            data_spacing = (self.w - 100) // len(world_data)
            for i, data in enumerate(world_data):
                data_x = 50 + i * data_spacing
                data_alpha = alpha * (0.5 + 0.3 * math.sin(t * 2 + i))
                
                self.canvas.create_text(data_x, data_y,
                                       text=data,
                                       fill=self.fade_color(self.colors['status_cyan'], data_alpha),
                                       font=('Courier', 8),
                                       anchor='w')
    
    def draw_tactical_hud(self, t):
        """PROFESYONEL SAVAŞ PİLOTU HUD - Tam fonksiyonel"""
        alpha = 0.85
        
        # Dinamik sistem güncellemeleri
        self.update_combat_systems(t)
        
        # ANA SAVAŞ HUD BİLEŞENLERİ
        self.draw_combat_status_bar(alpha, t)
        self.draw_flight_data_display(alpha, t)
        self.draw_weapon_systems_hud(alpha, t)
        self.draw_threat_warning_system(alpha, t)
        self.draw_tactical_radar_display(alpha, t)
        self.draw_mission_parameters(alpha, t)
        self.draw_aircraft_status(alpha, t)
        self.draw_navigation_hud(alpha, t)
        
        # SAVAŞ MODİ CROSSHAIR + HEDEFLEME
        self.draw_advanced_targeting_system(alpha, t)
        
        # GPS veri pencereleri - çakışmayan, şeffaf olmayan
        self.update_matrix_windows(t)
        self.draw_matrix_windows(t)
        
        # GERÇEK ZAMANLI TELEMETRI
        self.draw_realtime_telemetry(alpha, t)
        
        # MERKEZİ ALAN - DİNAMİK DÜNYA VE DONANIM BİLGİLERİ
        self.draw_central_world_display(alpha, t)
        self.draw_hardware_status_overlay(alpha, t)
        self.draw_motivational_status_messages(alpha, t)
    
    def update_combat_systems(self, t):
        """Gerçekçi savaş sistemi güncellemeleri"""
        # Dinamik tehdit seviyesi
        if random.random() < 0.02:
            threat_levels = ['GREEN', 'YELLOW', 'ORANGE', 'RED']
            weights = [0.6, 0.25, 0.1, 0.05]  # Çoğunlukla güvenli
            self.system['threat_level'] = random.choices(threat_levels, weights)[0]
        
        # Mühimmat tüketimi (yavaş)
        if random.random() < 0.008 and self.system['ammo_count'] > 0:
            self.system['ammo_count'] -= 1
        
        # Yakıt tüketimi
        if not hasattr(self, 'fuel_level'):
            self.fuel_level = 85.5
        if random.random() < 0.1:
            self.fuel_level -= 0.02
            self.fuel_level = max(0, self.fuel_level)
        
        # Hedef tespit sistemi
        if not hasattr(self, 'detected_targets'):
            self.detected_targets = []
        
        # Yeni hedef tespiti
        if random.random() < 0.05 and len(self.detected_targets) < 8:
            target = {
                'id': f"T{len(self.detected_targets)+1:02d}",
                'range': round(random.uniform(0.5, 15.0), 1),
                'bearing': random.randint(0, 359),
                'altitude': random.randint(-500, 2000),
                'type': random.choice(['AIRCRAFT', 'GROUND', 'NAVAL', 'MISSILE']),
                'threat': random.choice(['LOW', 'MEDIUM', 'HIGH']),
                'speed': random.randint(0, 800),
                'lock': False
            }
            self.detected_targets.append(target)
        
        # Hedef kaybolması
        if random.random() < 0.03 and self.detected_targets:
            self.detected_targets.pop(random.randint(0, len(self.detected_targets)-1))
    
    def draw_combat_status_bar(self, alpha, t):
        """Üst savaş durum çubuğu - Hacker terminallerden çok uzak"""
        y = 60  # Üstten uzak ama çakışmayacak
        
        # Merkez: Uçak durumu - DATA_MINING'den uzak
        self.canvas.create_text(self.cx, y,
                               text=f"ALT:{int(self.system['elevation']*10)}ft | SPD:{random.randint(180,350)}kt | HDG:{random.randint(0,359):03d}°",
                               fill=self.fade_color(self.colors['hud_green'], alpha),
                               font=('Courier', 10, 'bold'),
                               anchor='center')
        
        # Sağ üst: Kritik uyarılar - terminaller arası güvenli alan
        warning_text = ""
        warning_color = self.colors['hud_green']
        
        if self.system['threat_level'] == 'RED':
            warning_text = "⚠ HOSTILE LOCK ⚠"
            warning_color = self.colors['critical_red']
        elif self.system['threat_level'] == 'ORANGE':
            warning_text = "⚡ THREAT DETECTED"
            warning_color = self.colors['warning_amber']
        elif len(self.detected_targets) > 0:
            warning_text = f"CONTACTS: {len(self.detected_targets)}"
            warning_color = self.colors['status_cyan']
        else:
            warning_text = "AIRSPACE CLEAR"
            
        pulse = 0.7 + 0.3 * math.sin(t * 4) if warning_color != self.colors['hud_green'] else 1.0
        
        self.canvas.create_text(self.cx, y,
                               text=warning_text,
                               fill=self.fade_color(warning_color, alpha * pulse),
                               font=('Courier', 12, 'bold'),
                               anchor='center')
        
        # Sağ: Görev zamanı ve durum
        mission_time = time.strftime("%H:%M:%S")
        self.canvas.create_text(self.w - 30, y,
                               text=f"{mission_time} | FUEL:{self.fuel_level:.1f}% | PWR:{self.system['power_percent']}%",
                               fill=self.fade_color(self.colors['status_cyan'], alpha),
                               font=('Courier', 11),
                               anchor='e')
    
    def draw_flight_data_display(self, alpha, t):
        """Sol panel - uçuş verileri"""
        x = 25
        start_y = 80
        
        # Dinamik uçuş verileri
        airspeed = 245 + int(math.sin(t * 0.3) * 20)
        altitude = 8500 + int(math.sin(t * 0.2) * 200)
        vertical_speed = int(math.sin(t * 0.4) * 500)
        g_force = 1.0 + math.sin(t * 0.5) * 0.3
        
        flight_data = [
            ("AIRSPEED", f"{airspeed} KTAS", self.colors['hud_green']),
            ("ALTITUDE", f"{altitude} FT", self.colors['info_blue']),
            ("VERT SPD", f"{vertical_speed:+d} FPM", self.colors['status_cyan']),
            ("G-FORCE", f"{g_force:.1f}G", self.colors['warning_amber'] if g_force > 3 else self.colors['hud_green']),
            ("MACH", f"{airspeed/661:.2f}", self.colors['secure_purple']),
            ("AGL", f"{altitude-int(self.system['elevation'])} FT", self.colors['tactical_orange'])
        ]
        
        for i, (label, value, color) in enumerate(flight_data):
            y = start_y + i * 25
            
            # Veri çerçevesi
            self.canvas.create_rectangle(x-5, y-10, x+140, y+10,
                                        outline=self.fade_color(color, alpha * 0.3),
                                        width=1)
            
            # Label
            self.canvas.create_text(x, y-5,
                                   text=label,
                                   fill=self.fade_color(self.colors['text_white'], alpha * 0.8),
                                   font=('Courier', 8),
                                   anchor='w')
            
            # Değer
            self.canvas.create_text(x, y+5,
                                   text=value,
                                   fill=self.fade_color(color, alpha),
                                   font=('Courier', 11, 'bold'),
                                   anchor='w')
    
    def draw_weapon_systems_hud(self, alpha, t):
        """Sağ üst - silah sistemleri"""
        x = self.w - 250
        y = 80
        
        # Silah durumu
        weapon_systems = [
            ("20mm CANNON", f"{self.system['ammo_count']}/300", self.colors['critical_red']),
            ("AIM-120 AMRAAM", "4/4", self.colors['warning_amber']),
            ("AIM-9X SIDEWINDER", "2/2", self.colors['hud_green']),
            ("AGM-88 HARM", "1/2", self.colors['tactical_orange']),
            ("COUNTERMEASURES", "40/60", self.colors['status_cyan'])
        ]
        
        for i, (weapon, count, color) in enumerate(weapon_systems):
            weapon_y = y + i * 30
            
            # Silah durumu pulse
            weapon_pulse = 0.8 + 0.2 * math.sin(t * 2 + i)
            
            # Silah adı
            self.canvas.create_text(x, weapon_y,
                                   text=weapon,
                                   fill=self.fade_color(self.colors['text_white'], alpha),
                                   font=('Courier', 9),
                                   anchor='w')
            
            # Mühimmat durumu
            ammo_color = color
            if "0/" in count or count == "0/2":
                ammo_color = self.colors['dim_gray']
            
            self.canvas.create_text(x, weapon_y + 12,
                                   text=f"[{count}]",
                                   fill=self.fade_color(ammo_color, alpha * weapon_pulse),
                                   font=('Courier', 10, 'bold'),
                                   anchor='w')
        
        # Silah seçim göstergesi
        selected_weapon = "20mm CANNON"
        self.canvas.create_text(x, y + 180,
                               text=f"SELECTED: {selected_weapon}",
                               fill=self.fade_color(self.colors['critical_red'], alpha),
                               font=('Courier', 10, 'bold'),
                               anchor='w')
    
    def draw_threat_warning_system(self, alpha, t):
        """Tehdit uyarı sistemi - sağ orta"""
        x = self.w - 250
        y = 350
        
        # RWR (Radar Warning Receiver)
        rwr_size = 80
        rwr_center_x = x + 40
        rwr_center_y = y + 40
        
        # RWR çemberi
        self.canvas.create_oval(rwr_center_x - rwr_size, rwr_center_y - rwr_size,
                               rwr_center_x + rwr_size, rwr_center_y + rwr_size,
                               outline=self.fade_color(self.colors['hud_green'], alpha),
                               width=2)
        
        # Kuzey işareti
        self.canvas.create_text(rwr_center_x, rwr_center_y - rwr_size - 15,
                               text="N",
                               fill=self.fade_color(self.colors['text_white'], alpha),
                               font=('Courier', 10, 'bold'),
                               anchor='center')
        
        # Radar tehditleri
        threat_count = random.randint(0, 5)
        for i in range(threat_count):
            threat_angle = random.randint(0, 359)
            threat_distance = random.uniform(0.3, 0.9) * rwr_size
            
            tx = rwr_center_x + math.cos(math.radians(threat_angle)) * threat_distance
            ty = rwr_center_y + math.sin(math.radians(threat_angle)) * threat_distance
            
            threat_type = random.choice(['SAM', 'AAA', 'AIR'])
            threat_pulse = 0.5 + 0.5 * math.sin(t * 6 + i)
            
            threat_color = {
                'SAM': self.colors['critical_red'],
                'AAA': self.colors['warning_amber'],
                'AIR': self.colors['status_cyan']
            }[threat_type]
            
            self.canvas.create_text(tx, ty,
                                   text=threat_type[0],
                                   fill=self.fade_color(threat_color, alpha * threat_pulse),
                                   font=('Courier', 8, 'bold'),
                                   anchor='center')
        
        # RWR etiket
        self.canvas.create_text(rwr_center_x, rwr_center_y + rwr_size + 20,
                               text="RWR",
                               fill=self.fade_color(self.colors['text_white'], alpha),
                               font=('Courier', 10, 'bold'),
                               anchor='center')
    
    def draw_tactical_radar_display(self, alpha, t):
        """Sol alt - taktik radar"""
        x = 120
        y = self.h - 200
        radar_size = 70
        
        # Radar ekranı
        self.canvas.create_oval(x - radar_size, y - radar_size,
                               x + radar_size, y + radar_size,
                               outline=self.fade_color(self.colors['hud_green'], alpha),
                               width=2)
        
        # Radar menzil çemberleri
        for i in [0.33, 0.66]:
            r = radar_size * i
            self.canvas.create_oval(x - r, y - r, x + r, y + r,
                                   outline=self.fade_color(self.colors['hud_green'], alpha * 0.5),
                                   width=1)
        
        # Radar sweep
        sweep_angle = (t * 120) % 360
        sweep_x = x + math.cos(math.radians(sweep_angle)) * radar_size
        sweep_y = y + math.sin(math.radians(sweep_angle)) * radar_size
        
        self.canvas.create_line(x, y, sweep_x, sweep_y,
                               fill=self.fade_color(self.colors['hud_green'], alpha * 0.8),
                               width=2)
        
        # Tespit edilen hedefler
        for target in self.detected_targets:
            if target['range'] <= 15:  # Radar menzili içinde
                target_angle = target['bearing']
                target_distance = (target['range'] / 15) * radar_size * 0.9
                
                target_x = x + math.cos(math.radians(target_angle)) * target_distance
                target_y = y + math.sin(math.radians(target_angle)) * target_distance
                
                # Hedef tipi rengi
                target_color = {
                    'AIRCRAFT': self.colors['critical_red'],
                    'GROUND': self.colors['warning_amber'],
                    'NAVAL': self.colors['info_blue'],
                    'MISSILE': self.colors['secure_purple']
                }.get(target['type'], self.colors['hud_green'])
                
                target_pulse = 0.6 + 0.4 * math.sin(t * 4 + hash(target['id']) % 10)
                
                # Hedef gösterimi
                self.canvas.create_text(target_x, target_y,
                                       text=target['id'][1:],
                                       fill=self.fade_color(target_color, alpha * target_pulse),
                                       font=('Courier', 7, 'bold'),
                                       anchor='center')
        
        # Radar bilgisi
        self.canvas.create_text(x, y + radar_size + 15,
                               text=f"RADAR: {len(self.detected_targets)} CONTACTS",
                               fill=self.fade_color(self.colors['text_white'], alpha),
                               font=('Courier', 8),
                               anchor='center')
    
    def draw_advanced_targeting_system(self, alpha, t):
        """Minimal profesyonel nişangah - gerçekçi savaş pilotu HUD'ı"""
        self.update_crosshair_behavior(t)
        
        # Mevcut nişangah pozisyonu
        crosshair_x = self.crosshair_pos['x']
        crosshair_y = self.crosshair_pos['y']
        
        # Minimal durum tabanlı özellikler
        if self.crosshair_state == 'SCANNING':
            crosshair_color = self.colors['hud_green']
            crosshair_size = 18
            line_thickness = 2
        elif self.crosshair_state == 'LOCKING':
            crosshair_color = self.colors['warning_amber']
            crosshair_size = 20
            line_thickness = 2
        elif self.crosshair_state == 'LOCKED':
            crosshair_color = self.colors['critical_red']
            crosshair_size = 22
            line_thickness = 3
        else:  # TRACKING
            crosshair_color = self.colors['hud_green']
            crosshair_size = 19
            line_thickness = 2
        
        # Çok ince pulse - gerçekçi
        pulse = 0.85 + 0.15 * math.sin(t * 2)
        
        # Ana crosshair - basit ve temiz
        gap = 8
        
        lines = [
            (crosshair_x - crosshair_size, crosshair_y, crosshair_x - gap, crosshair_y),
            (crosshair_x + gap, crosshair_y, crosshair_x + crosshair_size, crosshair_y),
            (crosshair_x, crosshair_y - crosshair_size, crosshair_x, crosshair_y - gap),
            (crosshair_x, crosshair_y + gap, crosshair_x, crosshair_y + crosshair_size)
        ]
        
        for x1, y1, x2, y2 in lines:
            self.canvas.create_line(x1, y1, x2, y2,
                                   fill=self.fade_color(crosshair_color, alpha * pulse),
                                   width=line_thickness)
        
        # Merkez nokta - çok küçük
        center_size = 1
        self.canvas.create_oval(crosshair_x - center_size, crosshair_y - center_size,
                               crosshair_x + center_size, crosshair_y + center_size,
                               fill=self.fade_color(crosshair_color, alpha))
        
        # Sadece kilitli durumda çember göster
        if self.crosshair_state == 'LOCKED':
            circle_radius = 35
            self.canvas.create_oval(crosshair_x - circle_radius, crosshair_y - circle_radius,
                                   crosshair_x + circle_radius, crosshair_y + circle_radius,
                                   outline=self.fade_color(crosshair_color, alpha * 0.6),
                                   width=1)
        
        # Minimal veri gösterimi - sadece gerekli bilgiler
        if len(self.scan_targets) > 0 and self.crosshair_state in ['LOCKING', 'LOCKED']:
            self.draw_minimal_targeting_data(crosshair_x, crosshair_y, alpha, t, crosshair_color)
            
    def draw_minimal_targeting_data(self, cx, cy, alpha, t, color):
        """Minimal hedef verileri - sadece kritik bilgiler"""
        current_target = self.scan_targets[self.current_scan_target]
        
        # Sadece menzil ve yön - crosshair'in altında
        data_y = cy + 35
        range_text = f"RNG: {current_target['range']}km"
        bearing_text = f"BRG: {current_target['bearing']:03d}°"
        
        # Menzil bilgisi
        self.canvas.create_text(cx - 30, data_y,
                               text=range_text,
                               fill=self.fade_color(color, alpha * 0.8),
                               font=('Courier', 9),
                               anchor='center')
        
        # Yön bilgisi
        self.canvas.create_text(cx + 30, data_y,
                               text=bearing_text,
                               fill=self.fade_color(color, alpha * 0.8),
                               font=('Courier', 9),
                               anchor='center')
        
        # Sadece kilitleme durumunda ilerleme göster
        if self.crosshair_state == 'LOCKING':
            lock_y = cy + 50
            lock_width = 60
            lock_fill = int(self.lock_progress * lock_width)
            
            # İnce ilerleme çubuğu
            self.canvas.create_rectangle(cx - lock_width//2, lock_y,
                                        cx + lock_width//2, lock_y + 2,
                                        outline=self.fade_color(color, alpha * 0.6),
                                        width=1)
            
            if lock_fill > 0:
                self.canvas.create_rectangle(cx - lock_width//2, lock_y,
                                            cx - lock_width//2 + lock_fill, lock_y + 2,
                                            fill=self.fade_color(color, alpha * 0.8))
            
    def draw_matrix_effect(self, alpha, t):
        """Gerçek koordinat veri akışı - sol tarafta sabit"""
        if not hasattr(self, 'matrix_frame'):
            self.matrix_frame = 0
        
        self.matrix_frame += 1
        
        # Sabit konum - sol tarafta
        box_x = self.matrix_box['x'] 
        box_y = self.matrix_box['y']
        
        # Matrix güncelle
        if self.matrix_frame % 3 == 0:  # Daha sakin güncelleme
            self.update_matrix_columns(t)
        
        # Koordinat verilerini çiz - TAM OPAK
        for column in self.matrix_columns:
            column_x = box_x + column['offset_x']
            
            for i, char_data in enumerate(column['chars']):
                char_y = column['y'] + i * 22
                
                # Sınır kontrolleri
                if (char_y < box_y or char_y > box_y + self.matrix_box['height']):
                    continue
                    
                if (column_x < box_x or column_x > box_x + self.matrix_box['width']):
                    continue
                
                # Tam opaklık - şeffaf DEĞİL
                base_alpha = alpha * 0.95  # Neredeyse tam opak
                
                # Akış efekti - üstteki veriler daha parlak
                flow_factor = max(0.6, 1.0 - (char_data['age'] / column['length']))
                final_alpha = base_alpha * flow_factor
                
                # Gerçek koordinat verisi renklendirme
                char_text = char_data['char']
                
                if 'LAT:' in char_text or 'LON:' in char_text:
                    char_color = self.colors['text_white']  # Koordinat başlıkları beyaz
                    font_weight = 'bold'
                elif 'LOC:' in char_text:
                    char_color = self.colors['warning_amber']  # Konum isimleri amber
                    font_weight = 'bold'
                elif any(x in char_text for x in ['ALT:', 'HDG:', 'SPD:', 'RNG:']):
                    char_color = self.colors['status_cyan']  # Navigasyon verileri turkuaz
                    font_weight = 'normal'
                elif 'TGT:' in char_text or 'SIG:' in char_text:
                    char_color = self.colors['critical_red']  # Hedef verileri kırmızı
                    font_weight = 'bold'
                elif 'TRK:' in char_text or 'NEXT' in char_text:
                    char_color = self.colors['hud_green']  # Sistem durumu yeşil
                    font_weight = 'normal'
                else:
                    char_color = self.colors['hud_green']  # Diğer veriler yeşil
                    font_weight = 'normal'
                
    def update_crosshair_behavior(self, t):
        """Basitleştirilmiş nişangah davranışı"""
        if not hasattr(self, 'behavior_timer'):
            self.behavior_timer = t
            self.movement_target = 0
            
        # Sadece basit tarama ve kilitleme
        if self.crosshair_state == 'SCANNING':
            # Her 3 saniyede hedef değiştir
            if t - self.behavior_timer > 3.0:
                self.current_scan_target = (self.current_scan_target + 1) % len(self.scan_targets)
                self.behavior_timer = t
                
                # %20 şansla kilitleme moduna geç
                if random.random() < 0.2:
                    self.crosshair_state = 'LOCKING'
                    self.target_lock_time = t
                    self.lock_progress = 0
                    
            # Yavaş hareket - daha gerçekçi
            target = self.scan_targets[self.current_scan_target]
            speed = 0.04
            
            self.crosshair_pos['x'] += (target['x'] - self.crosshair_pos['x']) * speed
            self.crosshair_pos['y'] += (target['y'] - self.crosshair_pos['y']) * speed
            
        elif self.crosshair_state == 'LOCKING':
            # 2 saniyede kilitle
            lock_duration = t - self.target_lock_time
            self.lock_progress = min(lock_duration / 2.0, 1.0)
            
            # Minimal titreşim
            if self.lock_progress < 1.0:
                jitter = 1 * (1 - self.lock_progress)
                self.crosshair_pos['x'] += random.uniform(-jitter, jitter)
                self.crosshair_pos['y'] += random.uniform(-jitter, jitter)
            
            if self.lock_progress >= 1.0:
                self.crosshair_state = 'LOCKED'
                self.target_lock_time = t
                
        elif self.crosshair_state == 'LOCKED':
            # 1.5 saniye bekle sonra geri taramaya dön
            if t - self.target_lock_time > 1.5:
                self.crosshair_state = 'SCANNING'
                self.behavior_timer = t
    
    def draw_mission_parameters(self, alpha, t):
        """Görev parametreleri - alt merkez"""
        y = self.h - 80
        
        # Görev bilgileri
        waypoint = f"WPT: {random.randint(1,8)}"
        distance_to_target = f"DTG: {random.randint(15,150)}nm"
        time_to_target = f"TTG: {random.randint(5,45)}min"
        
        mission_info = f"{waypoint} | {distance_to_target} | {time_to_target}"
        
        self.canvas.create_text(self.cx, y,
                               text=mission_info,
                               fill=self.fade_color(self.colors['status_cyan'], alpha),
                               font=('Courier', 11),
                               anchor='center')
    
    def draw_aircraft_status(self, alpha, t):
        """Uçak durum sistemi - alt kenar"""
        y = self.h - 40
        
        # Sistem durumları
        systems = [
            ("ENGINE", "NORM", self.colors['hud_green']),
            ("HYDRAULIC", "NORM", self.colors['hud_green']),
            ("ELEC", "NORM", self.colors['hud_green']),
            ("FUEL", f"{self.fuel_level:.0f}%", self.colors['warning_amber'] if self.fuel_level < 20 else self.colors['hud_green']),
            ("GEAR", "UP", self.colors['hud_green']),
            ("FLAPS", "UP", self.colors['hud_green'])
        ]
        
        x_start = 100
        x_spacing = (self.w - 200) / len(systems)
        
        for i, (system, status, color) in enumerate(systems):
            x = x_start + i * x_spacing
            
            system_pulse = 0.8 + 0.2 * math.sin(t * 1.5 + i)
            
            self.canvas.create_text(x, y,
                                   text=f"{system}: {status}",
                                   fill=self.fade_color(color, alpha * system_pulse),
                                   font=('Courier', 9),
                                   anchor='center')
    
    def draw_navigation_hud(self, alpha, t):
        """Navigasyon HUD - sağ alt"""
        x = self.w - 150
        y = self.h - 150
        
        # Mini harita
        map_size = 50
        self.canvas.create_rectangle(x - map_size, y - map_size,
                                    x + map_size, y + map_size,
                                    outline=self.fade_color(self.colors['info_blue'], alpha),
                                    width=2)
        
        # Uçak pozisyonu (merkez)
        self.canvas.create_text(x, y,
                               text="✈",
                               fill=self.fade_color(self.colors['hud_green'], alpha),
                               font=('Courier', 12, 'bold'),
                               anchor='center')
        
        # Waypoint'ler
        for i in range(3):
            wp_angle = i * 120 + t * 10
            wp_x = x + math.cos(math.radians(wp_angle)) * (map_size * 0.7)
            wp_y = y + math.sin(math.radians(wp_angle)) * (map_size * 0.7)
            
            self.canvas.create_text(wp_x, wp_y,
                                   text=f"{i+1}",
                                   fill=self.fade_color(self.colors['warning_amber'], alpha),
                                   font=('Courier', 8),
                                   anchor='center')
        
        # Navigasyon bilgisi
        self.canvas.create_text(x, y + map_size + 20,
                               text="NAV MAP",
                               fill=self.fade_color(self.colors['text_white'], alpha),
                               font=('Courier', 8),
                               anchor='center')
    
    def draw_realtime_telemetry(self, alpha, t):
        """Gerçek zamanlı telemetri - sağ orta (DATA_MINING'den uzak)"""
        x = self.w - 300  # Sağ tarafta DATA_MINING'den uzak
        y = 200  # DATA_MINING'in üstünde güvenli alan
        
        # Canlı veri akışı
        telemetry_data = [
            f"ENGINE: {780 + int(math.sin(t * 0.3) * 50)}°C",
            f"OIL: {45 + int(math.sin(t * 0.4) * 5)} PSI", 
            f"RPM: {8500 + int(math.sin(t * 0.2) * 200)}",
            f"FUEL: {1200 + int(math.sin(t * 0.5) * 100)} lb/h",
            f"CABIN: {8.2 + math.sin(t * 0.3) * 0.3:.1f} PSI"
        ]
        
        for i, data in enumerate(telemetry_data):
            telemetry_y = y + i * 20  
            data_pulse = 0.7 + 0.3 * math.sin(t * 3 + i)
            
            self.canvas.create_text(x, telemetry_y,
                                   text=data,
                                   fill=self.fade_color(self.colors['status_cyan'], alpha * data_pulse),
                                   font=('Courier', 8),
                                   anchor='w')
    
    def draw_central_world_display(self, alpha, t):
        """Minimal gerçekçi arka plan - savaş pilotu perspektifi"""
        # Çok ince referans grid - görüşü engellemez
        grid_alpha = alpha * 0.08  # Çok şeffaf
        
        # Sadece kritik referans çizgileri
        # Yatay horizon çizgisi
        horizon_y = self.cy
        self.canvas.create_line(self.cx - 150, horizon_y, self.cx + 150, horizon_y,
                               fill=self.fade_color(self.colors['dim_gray'], grid_alpha * 2),
                               width=1)
        
        # Dikey merkez referansı
        self.canvas.create_line(self.cx, self.cy - 100, self.cx, self.cy + 100,
                               fill=self.fade_color(self.colors['dim_gray'], grid_alpha * 2),
                               width=1)
        
        # Minimal derinlik göstergesi - sadece merkez
        depth_radius = 80 + math.sin(t * 0.5) * 8
        circle_alpha = grid_alpha * (0.6 + 0.2 * math.sin(t * 0.8))
        
        self.canvas.create_oval(self.cx - depth_radius, self.cy - depth_radius,
                               self.cx + depth_radius, self.cy + depth_radius,
                               outline=self.fade_color(self.colors['dim_gray'], circle_alpha),
                               width=1)
    
    def draw_hardware_status_overlay(self, alpha, t):
        """Minimal donanım bilgileri - DATA_MINING'den uzak güvenli bölgelerde"""
        overlay_alpha = alpha * 0.3
        
        # Sol üst köşe - güç durumu (DATA_MINING'den uzak)
        power_info = f"PWR: {90 + int(math.sin(t * 0.1) * 5)}%"
        self.canvas.create_text(80, 100,  # DATA_MINING'den uzak
                               text=power_info,
                               fill=self.fade_color(self.colors['hud_green'], overlay_alpha),
                               font=('Courier', 8),
                               anchor='w')
        
        # Sağ alt - sistem durumu (terminallerden uzak)
        sys_info = f"SYS: NOMINAL"
        self.canvas.create_text(self.w - 150, self.h - 250,  
                               text=sys_info,
                               fill=self.fade_color(self.colors['hud_green'], overlay_alpha),
                               font=('Courier', 8),
                               anchor='w')
        
        # Alt merkez - ağ durumu (güvenli bölge)
        net_status = f"NET: SECURE | PING: {12 + int(math.sin(t * 0.2) * 8)}ms"
        self.canvas.create_text(self.cx, self.h - 50,  # En altta
                               text=net_status,
                               fill=self.fade_color(self.colors['status_cyan'], overlay_alpha * 0.8),
                               font=('Courier', 8),
                               anchor='center')
    
    def draw_motivational_status_messages(self, alpha, t):
        """Minimal durum mesajları - crosshair yakınında ama hacker terminallerden uzak"""
        msg_alpha = alpha * 0.4
        
        # Çok basit durum bilgisi
        if not hasattr(self, 'simple_message_timer'):
            self.simple_message_timer = 0
            self.simple_message_index = 0
        
        # Her 8 saniyede mesaj değişimi - daha az dikkat dağıtıcı
        if int(t) % 8 == 0 and int(t) != self.simple_message_timer:
            self.simple_message_timer = int(t)
            self.simple_message_index = (self.simple_message_index + 1) % 4
        
        # Minimal askeri mesajlar
        simple_messages = [
            "SYSTEMS READY",
            "MISSION ACTIVE", 
            "ALL GREEN",
            "STANDBY"
        ]
        
        current_msg = simple_messages[self.simple_message_index]
        
        # Crosshair'in 80px altında - Hacker terminallerden uzak
        msg_y = self.cy + 40
        
        # Çok ince pulse
        msg_pulse = 0.8 + 0.1 * math.sin(t * 1.5)
        
        # Mesaj
        self.canvas.create_text(self.cx, msg_y,
                               text=current_msg,
                               fill=self.fade_color(self.colors['text_white'], msg_alpha * msg_pulse),
                               font=('Courier', 10),
                               anchor='center')
    
    def draw_farewell_sequence(self, progress, t):
        """Son sekvans - Hoşgeldiniz Efendim"""
        # Yumuşak giriş/çıkış
        if progress < 0.2:
            alpha = progress * 5
            scale = 0.8 + progress
        elif progress > 0.8:
            fade = (progress - 0.8) / 0.2
            alpha = 1.0 - fade
            scale = 1.0
        else:
            alpha = 1.0
            scale = 1.0
        
        # Koyu overlay - ama yine şeffaf
        self.canvas.create_rectangle(0, 0, self.w, self.h,
                                    fill=self.fade_color('#000000', alpha * 0.6))
        
        # Merkez mesaj - büyük ama sade
        font_size = int(36 * scale)
        text_pulse = 0.7 + 0.3 * math.sin(t * 2.5)
        
        self.canvas.create_text(self.cx, self.cy - 30,
                               text="HOŞGELDİNİZ",
                               fill=self.fade_color(self.colors['hud_green'], alpha * text_pulse),
                               font=('Courier', font_size, 'bold'),
                               anchor='center')
        
        self.canvas.create_text(self.cx, self.cy + 20,
                               text="EFENDİM",
                               fill=self.fade_color(self.colors['warning_amber'], alpha * text_pulse),
                               font=('Courier', int(28 * scale), 'bold'),
                               anchor='center')
        
        # Alt metin - gecikmeli
        if progress > 0.4:
            status_alpha = min((progress - 0.4) / 0.4, 1.0) * alpha
            self.canvas.create_text(self.cx, self.cy + 70,
                                   text="SISTEM HAZIR",
                                   fill=self.fade_color(self.colors['status_cyan'], status_alpha),
                                   font=('Courier', int(16 * scale)),
                                   anchor='center')
        
        # Köşe efektleri - düzeltilmiş yönlerde
        if progress > 0.3:
            corner_alpha = alpha * 0.6
            corner_size = 30
            corners = [
                (100, 100, 'bottom-right'),    # Sol üst köşe
                (self.w-100, 100, 'bottom-left'),   # Sağ üst köşe  
                (100, self.h-100, 'top-right'),     # Sol alt köşe
                (self.w-100, self.h-100, 'top-left') # Sağ alt köşe
            ]
            
            for x, y, direction in corners:
                if direction == 'bottom-right':
                    # Sol üst köşe - sağa ve aşağı
                    self.canvas.create_line(x, y, x + corner_size, y,
                                           fill=self.fade_color(self.colors['hud_green'], corner_alpha),
                                           width=2)
                    self.canvas.create_line(x, y, x, y + corner_size,
                                           fill=self.fade_color(self.colors['hud_green'], corner_alpha),
                                           width=2)
                elif direction == 'bottom-left':
                    # Sağ üst köşe - sola ve aşağı
                    self.canvas.create_line(x, y, x - corner_size, y,
                                           fill=self.fade_color(self.colors['hud_green'], corner_alpha),
                                           width=2)
                    self.canvas.create_line(x, y, x, y + corner_size,
                                           fill=self.fade_color(self.colors['hud_green'], corner_alpha),
                                           width=2)
                elif direction == 'top-right':
                    # Sol alt köşe - sağa ve yukarı
                    self.canvas.create_line(x, y, x + 
                                            corner_size, y,
                                           fill=self.fade_color(self.colors['hud_green'], corner_alpha),
                                           width=2)
                    self.canvas.create_line(x, y, x, y - corner_size,
                                           fill=self.fade_color(self.colors['hud_green'], corner_alpha),
                                           width=2)
                elif direction == 'top-left':
                    # Sağ alt köşe - sola ve yukarı
                    self.canvas.create_line(x, y, x - corner_size, y,
                                           fill=self.fade_color(self.colors['hud_green'], corner_alpha),
                                           width=2)
                    self.canvas.create_line(x, y, x, y - corner_size,
                                           fill=self.fade_color(self.colors['hud_green'], corner_alpha),
                                           width=2)
    
    def run(self):
        """HUD başlatma"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            pass
        except Exception as e:
            print(f"System error: {e}")
        finally:
            try:
                self.root.destroy()
            except:
                pass

def play_audio(audio_path):
    """Play the optional WAV asset on Windows or through pygame."""
    if not audio_path.exists():
        print(f"Ses dosyası bulunamadı: {audio_path}")
        return

    if winsound is not None:
        try:
            winsound.PlaySound(
                str(audio_path),
                winsound.SND_FILENAME | winsound.SND_ASYNC,
            )
            return
        except Exception as exc:
            print(f"Windows ses hatası: {exc}")

    try:
        import pygame

        pygame.mixer.init()
        pygame.mixer.music.load(str(audio_path))
        pygame.mixer.music.play()
    except ImportError:
        print("Ses için pygame kurulu değil; sessiz devam ediliyor.")
    except Exception as exc:
        print(f"Ses hatası: {exc}")


def parse_args():
    parser = argparse.ArgumentParser(description="JARVIS profesyonel HUD")
    parser.add_argument(
        "--duration",
        type=float,
        default=30.0,
        help="HUD çalışma süresi (saniye, en az 10)",
    )
    parser.add_argument(
        "--no-audio",
        action="store_true",
        help="Başlangıç sesini çalma",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    project_dir = Path(__file__).resolve().parent

    try:
        print("JARVIS HUD başlatılıyor...")
        if not args.no_audio:
            play_audio(project_dir / "assets" / "jarvis.wav")

        hud = ProfessionalHelmetHUD(
            duration=args.duration,
            enable_audio=not args.no_audio,
        )
        hud.run()
    except tk.TclError as exc:
        print(f"GUI başlatılamadı: {exc}")
        print("Bu uygulama bir masaüstü oturumu gerektirir.")
        raise SystemExit(1)
    except KeyboardInterrupt:
        pass
    except Exception as exc:
        print(f"HATA: {exc}")
        raise