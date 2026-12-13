import tkinter as tk
from tkinter import messagebox, simpledialog
import json, os, socket, threading, subprocess, sys, time

BASE = os.path.dirname(os.path.abspath(__file__))
SETTINGS_DIR = os.path.join(BASE, "settings")
SETTINGS_FILE = os.path.join(SETTINGS_DIR, "config.json")
SERVER_FILE = os.path.join(BASE, "server.py")
os.makedirs(SETTINGS_DIR, exist_ok=True)

DEFAULT_CONFIG = {
    "app_name": "Blaise Pascal WhatsApp",
    "admin_password": "admin123",
    "theme_color": "#075E54",
    "my_number": "",
    "my_name": "",
    "my_pseudo": "",
    "my_city": "",
    "server_ip": "127.0.0.1",
    "server_port": 5000,
    "contacts": []
}

def load_settings():
    if not os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(DEFAULT_CONFIG, f, indent=2, ensure_ascii=False)
    with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    for k,v in DEFAULT_CONFIG.items():
        if k not in data:
            data[k] = v
    return data

def save_settings(cfg):
    with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)

config = load_settings()

# ========== AUTO-SERVEUR : C'EST ICI LA TOUCHE IMPORTANTE ==========
# Quand on ouvre WhatsApp, on essaie de se connecter.
# Si le serveur n'est pas là, on l'allume tout seul.
def try_connect_test(ip, port):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(1)
        s.connect((ip, port))
        s.close()
        return True
    except:
        return False

def start_server_auto():
    # Si server.py existe, on le lance en arrière-plan, fenêtre cachée
    if os.path.exists(SERVER_FILE):
        try:
            # Vérifie déjà si un serveur tourne
            if try_connect_test("127.0.0.1", config.get("server_port", 5000)):
                print("Serveur déjà ouvert, on ne le relance pas.")
                return True
            print("Serveur pas trouvé, on l'allume automatiquement...")
            # Lance server.py sans ouvrir une nouvelle fenêtre noire
            if sys.platform == "win32":
                subprocess.Popen([sys.executable, SERVER_FILE], creationflags=subprocess.CREATE_NO_WINDOW)
            else:
                subprocess.Popen([sys.executable, SERVER_FILE])
            # Attend 1.5 sec que le serveur démarre
            for _ in range(10):
                time.sleep(0.3)
                if try_connect_test("127.0.0.1", config.get("server_port", 5000)):
                    print("Serveur auto-démarré ✅")
                    return True
            return True
        except Exception as e:
            print("Erreur auto-serveur:", e)
            return False
    return False

# On lance le serveur AVANT tout, en silence
start_server_auto()

# ========== CONFIG 1 SEULE FOIS ==========
if not config.get("my_number"):
    temp_root = tk.Tk()
    temp_root.title("Configuration")
    temp_root.geometry("450x520")
    temp_root.configure(bg="white")
    tk.Label(temp_root, text="👋 Bienvenue sur", font=("Segoe UI", 14), bg="white").pack(pady=10)
    tk.Label(temp_root, text="Blaise Pascal WhatsApp", font=("Segoe UI", 18, "bold"), bg="white", fg="#075E54").pack()
    tk.Label(temp_root, text="Configure UNE SEULE FOIS.\nAprès, c'est enregistré automatiquement.", font=("Segoe UI", 10), bg="white", fg="gray").pack(pady=10)
    entries = {}
    def make_entry(label, default):
        tk.Label(temp_root, text=label, font=("Segoe UI", 11, "bold"), bg="white", anchor="w").pack(fill="x", padx=30, pady=(8,2))
        e = tk.Entry(temp_root, font=("Segoe UI", 12))
        e.insert(0, default)
        e.pack(fill="x", padx=30, pady=2, ipady=6)
        entries[label] = e
    make_entry("Numéro", "+224 ")
    make_entry("Nom", "")
    make_entry("Pseudo", "@")
    make_entry("Ville", "Conakry")
    make_entry("IP Serveur", "127.0.0.1")
    def save_and_go():
        num = entries["Numéro"].get().strip()
        nom = entries["Nom"].get().strip()
        pseudo = entries["Pseudo"].get().strip()
        ville = entries["Ville"].get().strip()
        ip = entries["IP Serveur"].get().strip()
        if len(num) < 8:
            messagebox.showerror("Erreur", "Mets un vrai numéro ex: +224 622 11 11 11")
            return
        if not nom:
            messagebox.showerror("Erreur", "Mets ton nom")
            return
        config["my_number"] = num
        config["my_name"] = nom
        config["my_pseudo"] = pseudo
        config["my_city"] = ville
        config["server_ip"] = ip if ip else "127.0.0.1"
        if not config.get("contacts"):
            config["contacts"] = [{"name": "Amadou", "number": "+224 622 22 22 22"}, {"name": "Fatou", "number": "+224 622 33 33 33"}]
        save_settings(config)
        messagebox.showinfo("Enregistré", f"C'est bon {nom} !\nNuméro {num} enregistré.\nLa prochaine fois, tu entreras direct sans config.")
        temp_root.destroy()
    tk.Button(temp_root, text="✅ TERMINER", bg="#075E54", fg="white", font=("Segoe UI", 13, "bold"), pady=10, command=save_and_go).pack(fill="x", padx=30, pady=20)
    temp_root.mainloop()
    config = load_settings()

MY_NUMBER = config.get("my_number", "")
MY_NAME = config.get("my_name", "")
MY_PSEUDO = config.get("my_pseudo", "")
MY_CITY = config.get("my_city", "")
SERVER_IP = config.get("server_ip", "127.0.0.1")
SERVER_PORT = config.get("server_port", 5000)
THEME = config.get("theme_color", "#075E54")

def check_admin():
    pwd = simpledialog.askstring("Admin - Settings", "Mot de passe Admin pour ouvrir Settings :", show='*')
    if pwd == config.get("admin_password", "admin123"):
        return True
    messagebox.showerror("Accès refusé", "Mot de passe incorrect !")
    return False

def open_settings():
    if check_admin():
        os.startfile(SETTINGS_DIR)

# --- APPLI ---
root = tk.Tk()
root.title(f"Blaise Pascal WhatsApp - {MY_NUMBER}")
root.geometry("1050x650")
root.configure(bg="white")

header = tk.Frame(root, bg=THEME, height=65)
header.pack(fill="x")
tk.Label(header, text="  Blaise Pascal WhatsApp", fg="white", bg=THEME, font=("Segoe UI", 16, "bold")).pack(side="left", pady=12)
status_label = tk.Label(header, text="● Démarrage serveur...", fg="#FFEB3B", bg=THEME, font=("Segoe UI", 10, "bold"))
status_label.pack(side="right", padx=10)
tk.Button(header, text="⚙ Settings", bg="white", fg=THEME, font=("Segoe UI", 10, "bold"), bd=0, command=open_settings).pack(side="right", padx=10)
tk.Label(header, text=f"{MY_NAME} ({MY_PSEUDO}) | {MY_NUMBER} | {MY_CITY}", fg="white", bg=THEME, font=("Segoe UI", 11, "bold")).pack(side="right", padx=10)

main = tk.Frame(root); main.pack(fill="both", expand=True)
left = tk.Frame(main, width=330, bg="white"); left.pack(side="left", fill="y"); left.pack_propagate(False)
right = tk.Frame(main, bg="#ECE5DD"); right.pack(side="right", fill="both", expand=True)

chat_header = tk.Frame(right, bg="#F0F2F5", height=60); chat_header.pack(fill="x")
chat_name = tk.Label(chat_header, text="Choisis un contact par son numéro", font=("Segoe UI", 13, "bold"), bg="#F0F2F5"); chat_name.pack(side="left", padx=15, pady=15)
chat_num_label = tk.Label(chat_header, text="", font=("Segoe UI", 10), bg="#F0F2F5", fg="gray"); chat_num_label.pack(side="left")

msg_box = tk.Text(right, bg="#ECE5DD", font=("Segoe UI", 12), wrap="word", state="disabled"); msg_box.pack(fill="both", expand=True, padx=15, pady=10)

sticker_frame = tk.Frame(right, bg="white", height=45); sticker_frame.pack(fill="x", padx=10)
tk.Label(sticker_frame, text="Stickers :", font=("Segoe UI", 10, "bold"), bg="white").pack(side="left", padx=5)
STICKERS = ["😂","🔥","💀","😎","👻","⚡","🎯","💻","🇬🇳","🤖"]

current_to = {"number": None, "name": None}
chat_history = {}
sock = None
connected = False

def add_msg(text):
    msg_box.config(state="normal")
    msg_box.insert(tk.END, text + "\n\n")
    msg_box.config(state="disabled")
    msg_box.see(tk.END)

def select_contact(c):
    current_to["number"] = c["number"]
    current_to["name"] = c["name"]
    chat_name.config(text=c["name"])
    chat_num_label.config(text=c["number"])
    msg_box.config(state="normal"); msg_box.delete("1.0", tk.END)
    for m in chat_history.get(c["number"], []):
        msg_box.insert(tk.END, m + "\n\n")
    msg_box.config(state="disabled"); msg_box.see(tk.END)

def send_to_server(obj):
    global sock
    if sock:
        try:
            sock.sendall((json.dumps(obj) + "\n").encode())
            return True
        except: return False
    return False

def send_msg(event=None):
    txt = entry.get().strip()
    if not txt: return
    if not current_to["number"]:
        messagebox.showinfo("WhatsApp", "Choisis un contact d'abord !"); return
    if not connected:
        messagebox.showerror("Serveur", "Serveur pas encore prêt, attends 2 sec et réessaie."); return
    obj = {"type": "message", "from": MY_NUMBER, "to": current_to["number"], "text": txt}
    if send_to_server(obj):
        chat_history.setdefault(current_to["number"], []).append(f"Moi: {txt}")
        add_msg(f"Moi: {txt}")
        entry.delete(0, tk.END)

def send_sticker(s):
    if not current_to["number"]:
        messagebox.showinfo("WhatsApp", "Choisis un contact !"); return
    obj = {"type": "sticker", "from": MY_NUMBER, "to": current_to["number"], "text": s}
    if send_to_server(obj):
        chat_history.setdefault(current_to["number"], []).append(f"Moi: {s} [STICKER]")
        add_msg(f"Moi: {s} [STICKER]")

for s in STICKERS:
    tk.Button(sticker_frame, text=s, font=("Segoe UI", 15), bg="white", bd=0, cursor="hand2", command=lambda x=s: send_sticker(x)).pack(side="left", padx=2)

input_frame = tk.Frame(right, bg="#F0F2F5", height=60); input_frame.pack(fill="x")
entry = tk.Entry(input_frame, font=("Segoe UI", 12), relief="flat", bg="white"); entry.pack(side="left", fill="x", expand=True, padx=10, pady=10, ipady=8)
entry.bind("<Return>", send_msg)
tk.Button(input_frame, text="➤", bg=THEME, fg="white", font=("Segoe UI", 14, "bold"), width=3, command=send_msg).pack(side="right", padx=10)

tk.Label(left, text="Contacts - par numéro", font=("Segoe UI", 12, "bold"), bg="white").pack(anchor="w", padx=15, pady=10)
contacts_frame = tk.Frame(left, bg="white"); contacts_frame.pack(fill="both", expand=True)
online_label = tk.Label(left, text="En ligne : --", font=("Segoe UI", 10), bg="white", fg="green"); online_label.pack(side="bottom", pady=10)

def refresh_contacts():
    for w in contacts_frame.winfo_children():
        w.destroy()
    for c in config.get("contacts", []):
        f = tk.Frame(contacts_frame, bg="white", cursor="hand2"); f.pack(fill="x", padx=5, pady=2)
        tk.Label(f, text=c["name"][0].upper(), bg=THEME, fg="white", font=("Segoe UI", 13, "bold"), width=3).pack(side="left", padx=8, pady=8)
        tf = tk.Frame(f, bg="white"); tf.pack(side="left", fill="x", expand=True)
        tk.Label(tf, text=c["name"], font=("Segoe UI", 11, "bold"), bg="white", anchor="w").pack(fill="x")
        tk.Label(tf, text=c["number"], font=("Segoe UI", 10), bg="white", fg="#075E54", anchor="w").pack(fill="x")
        def mk(c=c): return lambda e: select_contact(c)
        f.bind("<Button-1>", mk())
        for ch in f.winfo_children(): ch.bind("<Button-1>", mk())
        for ch in tf.winfo_children(): ch.bind("<Button-1>", mk())

refresh_contacts()

add_frame = tk.Frame(left, bg="#F0F2F5"); add_frame.pack(fill="x", padx=10, pady=10)
tk.Label(add_frame, text="Ajouter un numéro (sans code) :", font=("Segoe UI", 10, "bold"), bg="#F0F2F5").pack(anchor="w", padx=5, pady=3)
add_num = tk.Entry(add_frame, font=("Segoe UI", 11)); add_num.insert(0, "+224 "); add_num.pack(fill="x", padx=5, pady=3)
add_name = tk.Entry(add_frame, font=("Segoe UI", 11)); add_name.insert(0, "Nom"); add_name.pack(fill="x", padx=5, pady=3)
def add_contact():
    num = add_num.get().strip(); name = add_name.get().strip()
    if len(num) < 8:
        messagebox.showerror("Erreur", "Mets un vrai numéro"); return
    if not name or name=="Nom":
        messagebox.showerror("Erreur", "Mets un nom"); return
    config["contacts"].append({"name": name, "number": num})
    save_settings(config)
    refresh_contacts()
    messagebox.showinfo("Ajouté", f"{name} ({num}) ajouté !")
    add_num.delete(0, tk.END); add_num.insert(0, "+224 ")
    add_name.delete(0, tk.END)
tk.Button(add_frame, text="+ Ajouter ce numéro", bg=THEME, fg="white", font=("Segoe UI", 10, "bold"), command=add_contact).pack(fill="x", padx=5, pady=5)

def listen():
    global connected
    buffer = b""
    try:
        while True:
            data = sock.recv(4096)
            if not data: break
            buffer += data
            while b"\n" in buffer:
                line, buffer = buffer.split(b"\n", 1)
                if not line.strip(): continue
                msg = json.loads(line.decode())
                if msg.get("type") == "message":
                    frm = msg.get("from"); txt = msg.get("text")
                    chat_history.setdefault(frm, []).append(f"{frm}: {txt}")
                    if current_to["number"] == frm:
                        root.after(0, lambda t=f"{frm}: {txt}": add_msg(t))
                    else:
                        root.after(0, lambda: messagebox.showinfo("Nouveau message", f"De {frm} : {txt}"))
                elif msg.get("type") == "sticker":
                    frm = msg.get("from"); txt = msg.get("text")
                    chat_history.setdefault(frm, []).append(f"{frm}: {txt} [STICKER]")
                    if current_to["number"] == frm:
                        root.after(0, lambda t=f"{frm}: {txt} [STICKER]": add_msg(t))
                elif msg.get("type") == "online":
                    users = msg.get("users", [])
                    root.after(0, lambda: online_label.config(text=f"En ligne : {', '.join(users) if users else 'personne'}"))
    except: pass
    finally:
        connected = False
        root.after(0, lambda: status_label.config(text="● Déconnecté", fg="#FFCDD2"))

def connect():
    global sock, connected
    # Si l'IP est 127.0.0.1, le serveur est déjà auto-démarré au début
    # Si l'IP est celle d'un ami, on se connecte à son serveur
    for attempt in range(3):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((SERVER_IP, SERVER_PORT))
            connected = True
            status_label.config(text="● Connecté - Serveur auto ✅", fg="#A5D6A7")
            sock.sendall((json.dumps({"type": "login", "from": MY_NUMBER}) + "\n").encode())
            threading.Thread(target=listen, daemon=True).start()
            return
        except:
            # Si ça échoue et que c'est en local, on relance le serveur
            if SERVER_IP in ["127.0.0.1", "localhost"]:
                start_server_auto()
                time.sleep(1)
            else:
                break
    status_label.config(text="● Erreur serveur", fg="#FFCDD2")

root.after(800, connect)
root.mainloop()