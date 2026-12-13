# SERVEUR WhatsApp - Blaise Pascal
# Tu lances ce fichier en PREMIER, il reste ouvert
import socket, threading, json

HOST = "0.0.0.0"  # Écoute tout le monde sur le réseau
PORT = 5000

# number -> connexion
clients = {}
lock = threading.Lock()

def broadcast_online():
    # Envoie la liste des gens en ligne à tout le monde
    online = list(clients.keys())
    msg = json.dumps({"type": "online", "users": online}).encode() + b"\n"
    with lock:
        for conn in list(clients.values()):
            try: conn.sendall(msg)
            except: pass

def handle_client(conn, addr):
    my_number = None
    buffer = b""
    print(f"[+] Nouveau : {addr}")
    try:
        while True:
            data = conn.recv(4096)
            if not data: break
            buffer += data
            while b"\n" in buffer:
                line, buffer = buffer.split(b"\n", 1)
                if not line.strip(): continue
                try:
                    msg = json.loads(line.decode())
                except: continue

                # 1. Connexion : je m'enregistre avec mon numéro
                if msg.get("type") == "login":
                    my_number = msg.get("from")
                    with lock:
                        clients[my_number] = conn
                    print(f"[LOGIN] {my_number} est en ligne")
                    broadcast_online()
                    # Confirmation
                    conn.sendall((json.dumps({"type": "login_ok", "you": my_number}) + "\n").encode())

                # 2. Message : je veux parler à un numéro
                elif msg.get("type") == "message":
                    to = msg.get("to")
                    frm = msg.get("from")
                    text = msg.get("text")
                    print(f"[MSG] {frm} -> {to} : {text}")
                    with lock:
                        if to in clients:
                            # On transfère au destinataire
                            clients[to].sendall((json.dumps(msg) + "\n").encode())
                        else:
                            # Destinataire pas en ligne, on prévient l'envoyeur
                            conn.sendall((json.dumps({"type": "error", "text": f"{to} n'est pas en ligne pour l'instant"}) + "\n").encode())

                # 3. Sticker
                elif msg.get("type") == "sticker":
                    to = msg.get("to")
                    with lock:
                        if to in clients:
                            clients[to].sendall((json.dumps(msg) + "\n").encode())
    except Exception as e:
        print(f"Erreur {addr}: {e}")
    finally:
        if my_number:
            with lock:
                if my_number in clients:
                    del clients[my_number]
            print(f"[-] {my_number} déconnecté")
            broadcast_online()
        conn.close()

print(f"=== SERVEUR BLAISE PASCAL WHATSAPP ===")
print(f"En écoute sur {HOST}:{PORT}")
print(f"Ton IP locale : fais 'ipconfig' dans cmd pour la donner à tes amis")
print("Laisse cette fenêtre ouverte !\n")

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind((HOST, PORT))
s.listen(10)

while True:
    conn, addr = s.accept()
    threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()