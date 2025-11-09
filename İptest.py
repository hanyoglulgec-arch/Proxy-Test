# Gurmaly:
# pip install pyfiglet colorama

import pyfiglet
from colorama import Fore, Style, init
import time
import os
import ipaddress
import subprocess
import itertools
import threading
import random

# Colorama başla
init(autoreset=True)
stop_spinner = False

def spinner_anim(ip):
    """Reňkli spinner + hereketli ýazgy."""
    dots = itertools.cycle([".", "..", "..."])
    renkler = [Fore.CYAN, Fore.YELLOW, Fore.GREEN, Fore.MAGENTA]
    for i, belgi in enumerate(itertools.cycle(["|", "/", "-", "\\"])):
        if stop_spinner:
            break
        color = renkler[i % len(renkler)]
        print(color + f"\r[•] {ip} Barlanýar{next(dots)} {belgi}", end="", flush=True)
        time.sleep(0.2)

def arassala():
    os.system('cls' if os.name == 'nt' else 'clear')

def banner():
    banner_text = pyfiglet.figlet_format("K I N G  O F F")
    for setir in banner_text.split("\n"):
        print(random.choice([Fore.CYAN, Fore.YELLOW, Fore.MAGENTA]) + setir)
        time.sleep(0.01)
    print(Fore.CYAN + "-" * 60)

def menu():
    print(Fore.GREEN + "\nMENU:")
    print(Fore.WHITE + "1. Faýldaky IP/Host-y barlaýa")
    print("2. IP aralygyny barlaýa (Başlamaly / Gutarmaly)")
    print("3. Çykmak")
    return input(Fore.CYAN + "~~~> " + Fore.WHITE)

def ping_ip(ip):
    """IP-ni barlaýar we reňkli, hereketli spinner görkezýär."""
    global stop_spinner
    stop_spinner = False
    spinner_thread = threading.Thread(target=spinner_anim, args=(ip,))
    spinner_thread.start()

    try:
        param = "-n" if os.name == "nt" else "-c"
        start_time = time.time()
        result = subprocess.run(
            ["ping", param, "1", str(ip)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        ms = int((time.time() - start_time) * 1000)
    finally:
        stop_spinner = True
        spinner_thread.join()

    print()  # spinner pozulmaz ýaly setir geçýär

    if result.returncode == 0:
        print(Fore.GREEN + f"[✓] {ip} elýeterli! ({ms} ms)")
    else:
        print(Fore.RED + f"[✗] {ip} işleýär däl ({ms} ms)")

def fayldan_barla():
    at = input("Faýl adyny giriziň (mysal: ipler.txt): ")
    if not os.path.exists(at):
        print(Fore.RED + "Faýl tapylmady!")
        return
    with open(at, "r") as f:
        for setir in f:
            ip = setir.strip()
            if ip:
                ping_ip(ip)
                time.sleep(0.3)

def aralyk_barla():
    print(Fore.CYAN + "\nBaşlamaly IP:")
    ip_bas = input(Fore.WHITE + ">>> ")
    print(Fore.CYAN + "Gutarmaly IP:")
    ip_son = input(Fore.WHITE + ">>> ")

    try:
        bas = ipaddress.IPv4Address(ip_bas)
        son = ipaddress.IPv4Address(ip_son)
        if bas > son:
            bas, son = son, bas
        print(Fore.MAGENTA + f"\nBarlama başlady: {bas} → {son}\n")
        for ip_int in range(int(bas), int(son) + 1):
            ip = ipaddress.IPv4Address(ip_int)
            ping_ip(ip)
            time.sleep(0.15)
    except Exception as e:
        print(Fore.RED + f"Ýalňyş IP formaty: {e}")

# Esasy programma
while True:
    arassala()
    banner()
    saylaw = menu()

    if saylaw == "1":
        fayldan_barla()
    elif saylaw == "2":
        aralyk_barla()
    elif saylaw == "3":
        print(Fore.YELLOW + "Sag bol, K I N G  O F F! 👑")
        break
    else:
        print(Fore.RED + "Nädogry saýlaw!")

    input(Fore.CYAN + "\nDowam etmek üçin ENTER basyň...")# IP-ni ping edýän, statusy we wagty (ms) gaýtarýan funksiýa
def ping_status(host):
    if os.name == 'nt':
        command = ['ping', '-n', '1', str(host)]
    else:
        command = ['ping', '-c', '1', '-W', '1', str(host)] 

    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=2) 
        
        is_successful_ping = False
        latency = None 
        
        if result.returncode == 0:
            if ("0% packet loss" in result.stdout) or ("Received = 1" in result.stdout):
                 is_successful_ping = True

        if is_successful_ping:
            match = re.search(r"time=(\d+\.?\d*)\s*ms", result.stdout)
            if match:
                latency = match.group(1) 

        return (is_successful_ping, latency) 
            
    except subprocess.TimeoutExpired:
        return (False, None)
    except Exception:
        return (False, None)

# Netijäni reňkli we ms bilen görkezýän kömekçi funksiýa
def print_result(host, is_working, latency):
    if is_working:
        time_str = f" ({latency} ms)" if latency else "" 
        print(f"[{COLOR_SUCCESS}IŞLEÝÄ{COLOR_RESET}] {host}{time_str}") 
    else:
        print(f"[{COLOR_FAIL}IŞLÄNOK{COLOR_RESET}] {host}")

# --- Esasy Iş Funksiýalary ---

def check_file_hosts():
    print(COLOR_PRIMARY + "\n[!] 'Fayldaky IP/Host-y barlaya' funksiýasy işledi." + COLOR_RESET)
    file_name = input(COLOR_PRIMARY + "IP/Host sanawynyň adyny ýazyň (mysal: ip_list.txt): " + COLOR_RESET)
            
    try:
        with open(file_name, 'r') as file:
            hosts = [line.strip() for line in file if line.strip()] 
                    
        if not hosts:
            print(COLOR_FAIL + f"[!] '{file_name}' boş ýa-da IP/Host tapylmady." + COLOR_RESET)
            return
                    
        print(COLOR_PRIMARY + f"\n[{len(hosts)}] IP/Host barlanylýar..." + COLOR_RESET)
        for host in hosts:
            is_working, latency = ping_status(host)
            print_result(host, is_working, latency)
                    
        print(COLOR_PRIMARY + "\n[!] Barlag gutardy." + COLOR_RESET)
            
    except FileNotFoundError:
        print(COLOR_FAIL + f"[!] Ýalňyşlyk: '{file_name}' atly faýl tapylmady!" + COLOR_RESET)
    except Exception as e:
        print(COLOR_FAIL + f"[!] Bir ýalňyşlyk ýüze çykdy: {e}" + COLOR_RESET)

def check_ip_range():
    print(COLOR_PRIMARY + "\n[!] 'IP-ñ diapazonyny barlaya' funksiýasy işledi." + COLOR_RESET)
    try:
        start_ip_str = input(COLOR_PRIMARY + "Başlamaly IP: " + COLOR_RESET)
        end_ip_str = input(COLOR_PRIMARY + "Gutarýan IP: " + COLOR_RESET)
                
        start_ip = ipaddress.ip_address(start_ip_str)
        end_ip = ipaddress.ip_address(end_ip_str)
                
        if start_ip.version != 4 or end_ip.version != 4:
             print(COLOR_FAIL + "[!] Diňe IPv4 salgylaryny ulanmaly." + COLOR_RESET)
             return
        if start_ip > end_ip:
             print(COLOR_FAIL + "[!] Başlangyç IP Gutarýan IP-den kiçi bolmaly." + COLOR_RESET)
             return

        print(COLOR_PRIMARY + f"\nScanning IP range {start_ip_str} to {end_ip_str}..." + COLOR_RESET)

        current_ip = start_ip
        while current_ip <= end_ip:
            is_working, latency = ping_status(current_ip)
            print_result(current_ip, is_working, latency)
                    
            if current_ip == end_ip:
                break
            current_ip = ipaddress.ip_address(int(current_ip) + 1) 

        print(COLOR_PRIMARY + "\n[!] Barlag gutardy." + COLOR_RESET)

    except ValueError:
        print(COLOR_FAIL + "\n[!] Ýalňyşlyk: IP salgylaryny dogry ýazyň (mysal: 91.218.142.213)." + COLOR_RESET)
    except Exception as e:
        print(COLOR_FAIL + f"\n[!] Bir ýalňyşlyk ýüze çykdy: {e}" + COLOR_RESET)


# --- Esasy Menýu Döwri ---

def main_menu():
    while True:
        display_banner()
        
        print(COLOR_PRIMARY + "MENU:" + COLOR_RESET)
        print(COLOR_MENU_NUM + "1. " + COLOR_PRIMARY + "Fayldaky IP/Host-y barlaya" + COLOR_RESET)
        print(COLOR_MENU_NUM + "2. " + COLOR_PRIMARY + "IP-ñ diapazonyny barlaya" + COLOR_RESET) 
        print(COLOR_MENU_NUM + "3. " + COLOR_PRIMARY + "Çykmak" + COLOR_RESET)
        print(COLOR_PRIMARY + "---" + COLOR_RESET)
        
        choice = input(COLOR_PRIMARY + "--> " + COLOR_RESET)
        
        if choice == '1':
            check_file_hosts()
            
        elif choice == '2':
            check_ip_range()
            
        elif choice == '3':
            print(COLOR_PRIMARY + "\nSag boluň! Programmadan çykylýar.\n" + COLOR_RESET)
            break
            
        else:
            print(COLOR_FAIL + "\n[!] Ýalňyş saýlaw. Haýyş, 1, 2, ýa-da 3 saýlaň." + COLOR_RESET)

if __name__ == "__main__":
    main_menu()
