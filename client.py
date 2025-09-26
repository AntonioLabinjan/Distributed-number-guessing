import socket
import threading

HOST = "127.0.0.1"
PORT = 65432

def receive_messages(sock):
    while True:
        try:
            msg = sock.recv(1024).decode()
            if not msg:
                break
            print(msg, end="")
        except:
            break

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect((HOST, PORT))

    thread = threading.Thread(target=receive_messages, args=(s,))
    thread.daemon = True
    thread.start()

    while True:
        msg = input()
        s.sendall(msg.encode())
