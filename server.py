import socket
import threading
import random

HOST = "127.0.0.1"
PORT = 65432

clients = []
secret_number = random.randint(1, 100)

def broadcast(message, exclude_client=None):
    """Pošalji poruku svim klijentima"""
    for client in clients:
        if client != exclude_client:
            try:
                client.sendall(message.encode())
            except:
                clients.remove(client)

def handle_client(conn, addr):
    global secret_number
    conn.sendall("Dobrodošao u Guess the Number! Pogodi broj (1-100):\n".encode())
    while True:
        try:
            guess = conn.recv(1024).decode().strip()
            if not guess:
                break

            if not guess.isdigit():
                conn.sendall("Molim unesi broj!\n".encode())
                continue

            guess = int(guess)

            if guess == secret_number:
                msg = f"Igrač {addr} je pogodio broj {secret_number}!\n"
                broadcast(msg)
                secret_number = random.randint(1, 100)
                broadcast("Novi broj generiran! Pogodi opet (1-100):\n")
            elif guess < secret_number:
                conn.sendall("Premalo!\n".encode())
            else:
                conn.sendall("Previše!\n".encode())
        except:
            break

    conn.close()
    clients.remove(conn)

def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print(f"Server listening on {HOST}:{PORT}")
        while True:
            conn, addr = s.accept()
            print(f"Novi igrač: {addr}")
            clients.append(conn)
            thread = threading.Thread(target=handle_client, args=(conn, addr))
            thread.start()

if __name__ == "__main__":
    start_server()
