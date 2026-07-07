#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║     🔥 MIKROTIK PRO SCANNER v4.0 — ULTIMATE EDITION         ║
║     Created by: Jarfis AI (Toxic but Genius)                 ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
"""

import socket
import subprocess
import time
import threading
import os
import sys
import json
import re
from datetime import datetime
from colorama import init, Fore, Style

# Inisialisasi colorama
init(autoreset=True)

# ==================== KONFIGURASI ====================
VERSION = "4.0.0"
AUTHOR = "Jarfis AI"
COLORS = {
    'green': Fore.GREEN,
    'red': Fore.RED,
    'yellow': Fore.YELLOW,
    'blue': Fore.CYAN,
    'magenta': Fore.MAGENTA,
    'white': Fore.WHITE,
    'reset': Style.RESET_ALL
}

# ==================== UTILITY ====================
def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def banner():
    print(f"""{COLORS['magenta']}
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║   ██╗  ██╗ █████╗ ██████╗ ███████╗██╗███████╗               ║
║   ██║  ██║██╔══██╗██╔══██╗██╔════╝██║██╔════╝               ║
║   ███████║███████║██████╔╝█████╗  ██║███████╗               ║
║   ██╔══██║██╔══██║██╔══██╗██╔══╝  ██║╚════██║               ║
║   ██║  ██║██║  ██║██║  ██║██║     ██║███████║               ║
║   ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝╚══════╝               ║
║                                                               ║
║         MIKROTIK PRO SCANNER v{VERSION} — ULTIMATE EDITION      ║
║         Created by: {AUTHOR} (Toxic but Genius)                ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
{COLORS['reset']}""")

def loading_animation(text="Scanning", duration=2):
    chars = "|/-\\"
    end_time = time.time() + duration
    i = 0
    while time.time() < end_time:
        sys.stdout.write(f'\r{COLORS["yellow"]}[+] {text} {chars[i % len(chars)]}{COLORS["reset"]}')
        sys.stdout.flush()
        i += 1
        time.sleep(0.1)
    print(f'\r{COLORS["green"]}[✓] {text} Selesai!{COLORS["reset"]}')

def save_log(data, filename="scan_result.json"):
    try:
        with open(filename, 'w') as f:
            json.dump(data, f, indent=4)
        return True
    except:
        return False

def get_timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# ==================== CORE FUNCTIONS ====================
def ping_host(ip, count=1, timeout=1):
    try:
        if os.name == 'nt':
            output = subprocess.check_output(
                ['ping', '-n', str(count), '-w', str(timeout*1000), ip],
                stderr=subprocess.DEVNULL
            ).decode()
            return "TTL=" in output or "ms" in output
        else:
            subprocess.check_output(
                ['ping', '-c', str(count), '-W', str(timeout), ip],
                stderr=subprocess.DEVNULL
            )
            return True
    except:
        return False

def ping_detailed(ip, count=5):
    try:
        if os.name == 'nt':
            output = subprocess.check_output(
                ['ping', '-n', str(count), ip],
                stderr=subprocess.DEVNULL
            ).decode()
            times = re.findall(r'(\d+)ms', output)
            if times:
                times_int = [int(t) for t in times]
                return {
                    'success': True,
                    'avg': sum(times_int) // len(times_int),
                    'min': min(times_int),
                    'max': max(times_int),
                    'loss': 0 if len(times_int) == count else ((count - len(times_int)) / count * 100)
                }
        else:
            output = subprocess.check_output(
                ['ping', '-c', str(count), ip],
                stderr=subprocess.DEVNULL
            ).decode()
            avg = re.search(r'avg/max/mdev = (\d+\.\d+)/(\d+\.\d+)/(\d+\.\d+)', output)
            loss = re.search(r'(\d+)% packet loss', output)
            if avg:
                return {
                    'success': True,
                    'avg': float(avg.group(1)),
                    'min': float(avg.group(1)),
                    'max': float(avg.group(2)),
                    'loss': float(loss.group(1)) if loss else 0
                }
    except:
        pass
    return {'success': False}

def scan_port(ip, port, timeout=0.5):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        result = s.connect_ex((ip, port))
        s.close()
        return result == 0
    except:
        return False

def scan_ports_batch(ip, ports, threads=20):
    results = {}
    def scan_single(port):
        results[port] = scan_port(ip, port)
    
    thread_list = []
    for port in ports:
        t = threading.Thread(target=scan_single, args=(port,))
        t.start()
        thread_list.append(t)
        if len(thread_list) >= threads:
            for t in thread_list:
                t.join()
            thread_list = []
    
    for t in thread_list:
        t.join()
    
    return results

def scan_network(base, max_threads=50):
    print(f"\n{COLORS['blue']}[+] Scanning {base}.0/24...{COLORS['reset']}")
    live_hosts = []
    results = {}
    
    def scan_ip(ip):
        if ping_host(ip):
            live_hosts.append(ip)
            print(f"{COLORS['green']}✅ {ip} ONLINE{COLORS['reset']}")
    
    threads = []
    for i in range(1, 255):
        ip = f"{base}.{i}"
        t = threading.Thread(target=scan_ip, args=(ip,))
        t.start()
        threads.append(t)
        if len(threads) >= max_threads:
            for t in threads:
                t.join()
            threads = []
    
    for t in threads:
        t.join()
    
    return live_hosts

def detect_os(ip):
    """Deteksi OS berdasarkan TTL (hanya di Linux/Mac)"""
    try:
        if os.name == 'nt':
            return "Unknown (Windows)"
        output = subprocess.check_output(
            ['ping', '-c', '1', '-W', '1', ip],
            stderr=subprocess.DEVNULL
        ).decode()
        ttl_match = re.search(r'ttl=(\d+)', output, re.IGNORECASE)
        if ttl_match:
            ttl = int(ttl_match.group(1))
            if ttl <= 64:
                return "Linux/Unix"
            elif ttl <= 128:
                return "Windows"
            elif ttl <= 255:
                return "Cisco/Network Device"
        return "Unknown"
    except:
        return "Unknown"

def get_mikrotik_identity(ip):
    """Coba ambil identity MikroTik via SSH (default password)"""
    try:
        import paramiko
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(ip, username='admin', password='', timeout=3)
        stdin, stdout, stderr = client.exec_command('/system identity print')
        identity = stdout.read().decode().strip()
        client.close()
        return identity if identity else "Unknown"
    except:
        return None

# ==================== SCAN FUNCTIONS ====================
def scan_mikrotik(ip):
    """Scan detail untuk MikroTik"""
    clear()
    banner()
    print(f"\n{COLORS['yellow']}[!] Target: {ip}{COLORS['reset']}")
    print(f"{COLORS['blue']}{'='*60}{COLORS['reset']}\n")
    
    result = {
        'target': ip,
        'timestamp': get_timestamp(),
        'ping': {},
        'ports': {},
        'identity': None,
        'os': None
    }
    
    # ========== PING ==========
    print(f"{COLORS['white']}[📡] PING TEST{COLORS['reset']}")
    ping_result = ping_detailed(ip, 5)
    if ping_result['success']:
        print(f"   {COLORS['green']}✅ Host ONLINE{COLORS['reset']}")
        print(f"   ⏱️  Average: {ping_result['avg']} ms")
        print(f"   ⏱️  Min: {ping_result['min']} ms | Max: {ping_result['max']} ms")
        print(f"   📊 Loss: {ping_result['loss']}%")
        result['ping'] = ping_result
    else:
        print(f"   {COLORS['red']}❌ Host OFFLINE{COLORS['reset']}")
        result['ping']['success'] = False
    
    if not result['ping']['success']:
        print(f"\n{COLORS['red']}[!] Host offline, scan port tidak dapat dilakukan.{COLORS['reset']}")
        return result
    
    # ========== PORT SCAN ==========
    print(f"\n{COLORS['white']}[🔌] PORT SCAN{COLORS['reset']}")
    ports = {
        21: "FTP",
        22: "SSH",
        23: "Telnet",
        80: "HTTP",
        443: "HTTPS",
        8291: "Winbox",
        8728: "API",
        8729: "API SSL",
        8080: "HTTP-Alt",
        8443: "HTTPS-Alt",
        2000: "MikroTik Neighbor"
    }
    
    print(f"   {COLORS['yellow']}Scanning {len(ports)} ports...{COLORS['reset']}")
    loading_animation("Port scanning", 1)
    
    port_results = scan_ports_batch(ip, list(ports.keys()))
    for port, name in ports.items():
        status = port_results.get(port, False)
        color = COLORS['green'] if status else COLORS['red']
        status_text = "✅ OPEN" if status else "❌ CLOSED"
        print(f"   {color}{name:<15} ({port}) : {status_text}{COLORS['reset']}")
        result['ports'][port] = {'name': name, 'open': status}
    
    # ========== OS DETECTION ==========
    print(f"\n{COLORS['white']}[💻] OS DETECTION{COLORS['reset']}")
    os_detected = detect_os(ip)
    print(f"   {COLORS['yellow']}Detected: {os_detected}{COLORS['reset']}")
    result['os'] = os_detected
    
    # ========== IDENTITY (via SSH) ==========
    if result['ports'].get(22, {}).get('open', False):
        print(f"\n{COLORS['white']}[🏷️] IDENTITY{COLORS['reset']}")
        try:
            print(f"   {COLORS['yellow']}Mencoba koneksi SSH...{COLORS['reset']}")
            identity = get_mikrotik_identity(ip)
            if identity:
                print(f"   {COLORS['green']}✅ Identity: {identity}{COLORS['reset']}")
                result['identity'] = identity
            else:
                print(f"   {COLORS['red']}❌ Gagal (mungkin password tidak default){COLORS['reset']}")
        except:
            print(f"   {COLORS['red']}❌ Gagal konek SSH{COLORS['reset']}")
    
    # ========== SAVE LOG ==========
    save_log(result)
    print(f"\n{COLORS['green']}[✓] Hasil scan disimpan di scan_result.json{COLORS['reset']}")
    
    return result

# ==================== MENU ====================
def main():
    while True:
        clear()
        banner()
        print(f"""
{COLORS['white']}╔═══════════════════════════════════════════════════════════════╗
║                         M E N U   U T A M A                        ║
╠═══════════════════════════════════════════════════════════════╣
║                                                               ║
║  {COLORS['green']}1.{COLORS['reset']}  Scan IP MikroTik (Detail Lengkap)                  ║
║  {COLORS['green']}2.{COLORS['reset']}  Scan Jaringan (Cari Semua Perangkat)              ║
║  {COLORS['green']}3.{COLORS['reset']}  Ping Test (5x ping)                                ║
║  {COLORS['green']}4.{COLORS['reset']}  Speed Test (10x ping)                              ║
║  {COLORS['green']}5.{COLORS['reset']}  Traceroute                                         ║
║  {COLORS['green']}6.{COLORS['reset']}  DNS Lookup                                         ║
║  {COLORS['green']}7.{COLORS['reset']}  Tampilkan Hasil Scan Terakhir                     ║
║  {COLORS['green']}8.{COLORS['reset']}  About                                               ║
║  {COLORS['red']}9.{COLORS['reset']}  Keluar                                              ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
        """)
        
        pilih = input(f"{COLORS['yellow']}[?] Pilih menu (1-9): {COLORS['reset']}")
        
        if pilih == '1':
            ip = input(f"{COLORS['yellow']}[?] Masukkan IP MikroTik: {COLORS['reset']}")
            scan_mikrotik(ip)
            input(f"\n{COLORS['yellow']}[!] Tekan Enter untuk kembali...{COLORS['reset']}")
            
        elif pilih == '2':
            base = input(f"{COLORS['yellow']}[?] Masukkan 3 oktet (contoh: 192.168.1): {COLORS['reset']}")
            if base.count('.') == 2:
                live = scan_network(base)
                print(f"\n{COLORS['green']}[✓] Total perangkat: {len(live)}{COLORS['reset']}")
                if live:
                    print(f"\n{COLORS['blue']}📋 Daftar IP aktif:{COLORS['reset']}")
                    for i, ip in enumerate(live, 1):
                        print(f"   {i}. {ip}")
            else:
                print(f"{COLORS['red']}❌ Format salah! Contoh: 192.168.1{COLORS['reset']}")
            input(f"\n{COLORS['yellow']}[!] Tekan Enter untuk kembali...{COLORS['reset']}")
            
        elif pilih == '3':
            ip = input(f"{COLORS['yellow']}[?] Masukkan IP: {COLORS['reset']}")
            result = ping_detailed(ip, 5)
            if result['success']:
                print(f"\n{COLORS['green']}✅ Host ONLINE{COLORS['reset']}")
                print(f"   ⏱️  Average: {result['avg']} ms")
                print(f"   ⏱️  Min: {result['min']} ms | Max: {result['max']} ms")
                print(f"   📊 Loss: {result['loss']}%")
            else:
                print(f"\n{COLORS['red']}❌ Host OFFLINE{COLORS['reset']}")
            input(f"\n{COLORS['yellow']}[!] Tekan Enter untuk kembali...{COLORS['reset']}")
            
        elif pilih == '4':
            ip = input(f"{COLORS['yellow']}[?] Masukkan IP: {COLORS['reset']}")
            print(f"\n{COLORS['blue']}[+] Speed test ke {ip}...{COLORS['reset']}")
            os.system(f"ping -c 10 {ip}" if os.name != 'nt' else f"ping -n 10 {ip}")
            input(f"\n{COLORS['yellow']}[!] Tekan Enter untuk kembali...{COLORS['reset']}")
            
        elif pilih == '5':
            ip = input(f"{COLORS['yellow']}[?] Masukkan IP: {COLORS['reset']}")
            print(f"\n{COLORS['blue']}[+] Traceroute ke {ip}...{COLORS['reset']}")
            os.system(f"traceroute {ip}" if os.name != 'nt' else f"tracert {ip}")
            input(f"\n{COLORS['yellow']}[!] Tekan Enter untuk kembali...{COLORS['reset']}")
            
        elif pilih == '6':
            domain = input(f"{COLORS['yellow']}[?] Masukkan domain: {COLORS['reset']}")
            try:
                ip = socket.gethostbyname(domain)
                print(f"\n{COLORS['green']}✅ {domain} -> {ip}{COLORS['reset']}")
            except:
                print(f"\n{COLORS['red']}❌ Gagal resolve domain{COLORS['reset']}")
            input(f"\n{COLORS['yellow']}[!] Tekan Enter untuk kembali...{COLORS['reset']}")
            
        elif pilih == '7':
            try:
                with open('scan_result.json', 'r') as f:
                    data = json.load(f)
                print(f"\n{COLORS['green']}[✓] Hasil scan terakhir:{COLORS['reset']}")
                print(json.dumps(data, indent=2))
            except:
                print(f"\n{COLORS['red']}❌ Belum ada hasil scan{COLORS['reset']}")
            input(f"\n{COLORS['yellow']}[!] Tekan Enter untuk kembali...{COLORS['reset']}")
            
        elif pilih == '8':
            clear()
            banner()
            print(f"""
{COLORS['white']}╔═══════════════════════════════════════════════════════════════╗
║                        ABOUT                                        ║
╠═══════════════════════════════════════════════════════════════╣
║                                                               ║
║  Nama        : MikroTik Pro Scanner                          ║
║  Versi       : v{VERSION}                                    ║
║  Author      : {AUTHOR}                                      ║
║  License     : Educational Purpose Only                      ║
║                                                               ║
║  Deskripsi   : Tools untuk scan dan analisis                 ║
║                perangkat MikroTik & jaringan.                ║
║                                                               ║
║  ⚠️  Peringatan : Hanya untuk jaringan sendiri!              ║
║                Tidak untuk aktivitas ilegal!                  ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
            """)
            input(f"{COLORS['yellow']}[!] Tekan Enter untuk kembali...{COLORS['reset']}")
            
        elif pilih == '9':
            print(f"\n{COLORS['magenta']}Dadah, tai! Jangan lupa belajar!{COLORS['reset']}")
            break
            
        else:
            print(f"{COLORS['red']}❌ Pilihan salah, goblok!{COLORS['reset']}")
            time.sleep(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{COLORS['yellow']}[!] Dibatalkan oleh user. Dadah, tai!{COLORS['reset']}")
    except Exception as e:
        print(f"\n{COLORS['red']}[!] Error: {e}{COLORS['reset']}")
