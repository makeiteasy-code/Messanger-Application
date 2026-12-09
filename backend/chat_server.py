import socket
import threading

# dict ofuseers and sockets
clients = {}

clients_lock = threading.Lock()

# broadcassts a message
def broadcast(msg, sender = None):
    with clients_lock:
        for username, cfd in clients.items():
            if username != sender:
                try:
                    cfd.sendall((msg + "\n").encode("utf-8"))
                except OSError:
                    print(f"ERROR: Unable To Send Message To {username}!")


# forward 1 client's messageds
def connect_client(cfd, clientAddress):
    username = ""

    try:
        reader = cfd.makefile("r", encoding = "utf-8")
        username = reader.readline().strip()

        if not username:
            return

        with clients_lock:
            if username in clients:
                cfd.sendall("Username Already Taken!\n".encode("utf-8"))
                return

            clients[username] = cfd

        print(f"{username} Connected Froom {clientAddress}")
        cfd.sendall("Connected To Chat Serveer!\n".encode("utf-8"))

        broadcast(f"{username} Joined!", sender = username)

        while (True):
            msg = reader.readline()
            if not msg:
                break

            msg = msg.strip()

            print(f"{username}: {msg}")
            broadcast(f"{username}: {msg}", sender = username)

    except OSError as error:
        print(f"ERROR: {error}")

    finally:
        if username:
            with clients_lock:
                if clients.get(username) == cfd:
                    del clients[username]

            broadcast(f"{username} Left The Chat Server!")

        cfd.close()
        print(f"Cloisng Connectiom For: {username}")

# bind sovket to server, accept incoming client messages & connect them
def run_chat_server(sHost, sPort):
    sfd = None

    try:
        sfd = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sfd.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sfd.bind((sHost, sPort))
        sfd.listen()

        print(f"Chat Server's Host: {sHost} | Port: {sPort}")
        print("Waiting For Users.....")

        while (True):
            cfd, clientAddress = sfd.accept()
            cThread = threading.Thread(target = connect_client, args = (cfd, clientAddress))
            cThread.start()

    except OSError as error:
        print(f"Error: {error}")

    finally:
        if sfd is not None:
            sfd.close()


if __name__ == "__main__":
    run_chat_server("0.0.0.0", 9001)
