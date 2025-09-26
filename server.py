import socket
import threading
import random

HOST = "127.0.0.1"
PORT = 65432

clients = {}
secret_number = random.randint(1, 100)
scores = {}

def broadcast(message):
    """Pošalji poruku svim klijentima"""
    for conn in clients.values():
        try:
            conn.sendall(message.encode())
        except:
            pass

def show_leaderboard():
    """Generiraj leaderboard kao string"""
    if not scores:
        return "Leaderboard je prazan.\n"
    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    result = "\n=== LEADERBOARD ===\n"
    for i, (player, points) in enumerate(sorted_scores, start=1):
        result += f"{i}. {player} : {points} bod(ova)\n"
    result += "===================\n"
    return result

def handle_client(conn, addr):
    global secret_number
    player_name = f"Igrač-{addr[1]}"  # npr. Igrač-50532
    clients[player_name] = conn
    scores.setdefault(player_name, 0)

    conn.sendall("Dobrodošao u Guess the Number! Pogodi broj (1-100):\n".encode())
    broadcast(f"{player_name} se priključio igri!\n")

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
                scores[player_name] += 1
                msg = f"🎉 {player_name} je pogodio broj {secret_number}!\n"
                broadcast(msg)
                broadcast(show_leaderboard())

                secret_number = random.randint(1, 100)
                broadcast("\n--- Novi broj generiran! Pogodi opet (1-100) ---\n")
            elif guess < secret_number:
                conn.sendall("Premalo!\n".encode())
            else:
                conn.sendall("Previše!\n".encode())
        except:
            break

    conn.close()
    del clients[player_name]

def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print(f"Server listening on {HOST}:{PORT}")
        while True:
            conn, addr = s.accept()
            thread = threading.Thread(target=handle_client, args=(conn, addr))
            thread.start()

if __name__ == "__main__":
    start_server()
