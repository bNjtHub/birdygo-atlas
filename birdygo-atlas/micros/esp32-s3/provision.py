import sys
import time
import tkinter as tk
from tkinter import messagebox

import serial

port = sys.argv[1]
root = tk.Tk()
root.title("BirdyGo ATLAS | ESP32-S3")
root.attributes("-topmost", True)
root.geometry("480x290")
tk.Label(
    root, text="Connexion au Wi-Fi de la maison (2,4 GHz)", font=("Segoe UI", 13, "bold")
).pack(pady=12)
tk.Label(root, text="Nom exact du réseau (SSID)").pack()
ssid = tk.Entry(root, width=46)
ssid.pack(pady=4)
tk.Label(root, text="Clé Wi-Fi").pack()
pw = tk.Entry(root, width=46, show="*")
pw.pack(pady=4)
tk.Label(root, text="Enregistrement sur l’ESP32 uniquement, via USB.").pack(pady=8)
data = None


def accept():
    global data
    a, b = ssid.get().encode(), pw.get().encode()
    if not 1 <= len(a) <= 32 or not 8 <= len(b) <= 63:
        messagebox.showwarning("Wi-Fi", "Nom de 1 à 32 octets et clé de 8 à 63 octets.")
        return
    data = a.ljust(32, b"\0") + b.ljust(64, b"\0")
    root.destroy()


tk.Button(root, text="Valider pour le transfert", command=accept).pack()
root.bind("<Return>", lambda event: accept())
ssid.focus_force()
root.mainloop()
if not data:
    sys.exit("Cancelled")
s = serial.Serial(baudrate=921600, timeout=0.3)
s.port = port
s.dtr = s.rts = False
with s:
    time.sleep(2)
    s.reset_input_buffer()
    s.write(b"w")
    if not any(s.readline().strip() == b"WIFI_CONFIG" for _ in range(35)):
        sys.exit("No prompt")
    s.write(data)
    for _ in range(130):
        line = s.readline().strip()
        if line.startswith(b"ATLAS_IP "):
            import ipaddress

            print(ipaddress.IPv4Address(line.split()[1].decode()))
            break
        if line.startswith(b"ATLAS_DISCONNECT "):
            print(int(line.split()[1]), flush=True)
    else:
        sys.exit("No IP")
