# 🔥 MIKROTIK PRO SCANNER v4.0

<div align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/License-Educational-yellow.svg" alt="License">
  <img src="https://img.shields.io/badge/Platform-Termux%20%7C%20Linux%20%7C%20Windows-lightgrey.svg" alt="Platform">
  <img src="https://img.shields.io/badge/Status-Active-brightgreen.svg" alt="Status">
</div>

<br>

**MikroTik Pro Scanner** adalah tools jaringan berbasis Python untuk scanning perangkat MikroTik, analisis port, deteksi OS, dan monitoring jaringan. Dibuat untuk tujuan edukasi dan testing jaringan sendiri.

---

## ✨ Features

| Fitur | Keterangan |
|-------|------------|
| 📡 **Scan MikroTik** | Ping + 11 port khas MikroTik + OS detection + SSH identity |
| 🌐 **Scan Jaringan** | Cari semua perangkat di jaringan (1-254 IP) |
| 📶 **Ping Test** | 5x ping dengan statistik lengkap (avg, min, max, loss) |
| 🚀 **Speed Test** | 10x ping untuk cek stabilitas koneksi |
| 🗺️ **Traceroute** | Lacak rute jaringan ke target |
| 🔍 **DNS Lookup** | Resolve domain ke IP address |
| 💾 **Save Log** | Hasil scan otomatis tersimpan di JSON |
| 🎨 **Colorful UI** | Tampilan warna-warni yang keren |

---

## 📦 Instalasi

### Termux (Android)
```bash
pkg update && pkg upgrade -y
pkg install python python-pip git -y
pip install colorama paramiko
git clone https://github.com/wayahajipradhipto0-maker/mikrotik-scanner.git
cd mikrotik-scanner
python mikrotik_pro.py
