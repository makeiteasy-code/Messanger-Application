import socket
import threading

# dict of groups & members
groups = {}

# dict ofuseers and sockets
clients = {}
clients_lock = threading.Lock()

# send dm
def dm(src, dest, msg, srcSocket):

    with clients_lock:
        destSocket = clients.get(dest)

    if destSocket is None:
        srcSocket.sendall(f"ERROR: {dest} Is Disconnected!\n".encode("utf-8"))
        return

    try:
        destSocket.sendall(f"[DM] {src}: {msg}\n".encode("utf-8"))

    except OSError as error:
        print(f"ERROR: Unable To Send DM: {error}")

# broadcassts a message
def broadcast(msg, sender = None):
    with clients_lock:
        for username, cfd in clients.items():
            if username != sender:
                try:
                    cfd.sendall((msg + "\n").encode("utf-8"))
                except OSError:
                    print(f"ERROR: Unable To Send Message To {username}!")

# create a new group
def create_group(username, group_name, cfd):

    with clients_lock:

        if group_name in groups:
            cfd.sendall("ERROR: Group Already Exists!\n".encode("utf-8"))
            return

        # create group and add its creator as the first member
        groups[group_name] = {username}

    cfd.sendall(f"Group {group_name} Created Successfully!\n".encode("utf-8"))

# join group
def join_group(username, groupName, cfd):

    with clients_lock:
        if groupName not in groups:
            cfd.sendall("ERROR: Group Does Not Exist!\n".encode("utf-8"))
            return

        groups[groupName].add(username)
        
    cfd.sendall(f"Joined Group {groupName}!\n".encode("utf-8"))

# leave group
def leave_group(username, groupName, cfd):

    with clients_lock:

        if (groupName not in groups) or (username not in groups[groupName]):
            cfd.sendall("ERROR: You Are Not Member Of Thsi Group!\n".encode("utf-8"))
            return

        groups[groupName].remove(username)
        if not groups[groupName]:
            del groups[groupName]

    cfd.sendall(f"You Left Group {groupName}!\n".encode("utf-8"))

# send message in grup
def group_message(username, groupName, msg, cfd):
    with clients_lock:
        if (groupName not in groups) or (username not in groups[groupName]):
            cfd.sendall("ERROR: You Are Not A Member Of This Group!\n".encode("utf-8"))
            return

        groupMembers = groups[groupName].copy()
        memberFds = {member: clients.get(member) for member in groupMembers}

    for member, memberFd in memberFds.items():
        if (member != username) and (memberFd is not None):
            try:
                memberFd.sendall(f"[{groupName}] {username}: {msg}\n".encode("utf-8"))

            except OSError as error:
                print(f"ERROR: Unable To Sed Group Message To {member}: {error}")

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
            if not msg:
                continue
            
            if msg.startswith("/create "):
                split = msg.split(" ", 1)

                if (len(split) < 2) or not split[1].strip():
                    cfd.sendall("Usage: /create groupname\n".encode("utf-8"))
                else:
                    create_group(username, split[1].strip(), cfd)

            elif msg.startswith("/join "):
                split = msg.split(" ", 1)

                if (len(split) < 2) or not split[1].strip():
                    cfd.sendall("Usage: /join groupname\n".encode("utf-8"))
                else:
                    join_group(username, split[1].strip(), cfd)

            elif msg.startswith("/leave "):
                split = msg.split(" ", 1)

                if (len(split) < 2) or not split[1].strip():
                    cfd.sendall("Usage: /leave groupname\n".encode("utf-8"))
                else:
                    leave_group(username, split[1].strip(), cfd)

            elif msg.startswith("/group "):
                split = msg.split(" ", 2)

                if (len(split) < 3):
                    cfd.sendall("Usage: /group groupname message\n".encode("utf-8"))
                else:
                    groupName = split[1]
                    groupMsg = split[2]

                    group_message(username, groupName, groupMsg, cfd)

            elif msg.startswith("/dm "):
                split = msg.split(" ", 2)

                if len(split) < 3:
                    cfd.sendall("Usage: /dm username message\n".encode("utf-8"))
                else:
                    rcv = split[1]
                    dm_msg = split[2]

                    dm(username, rcv, dm_msg, cfd)

            # broadcast normal messages
            else:
                print(f"{username}: {msg}")
                broadcast(f"{username}: {msg}", sender=username)
                
    except OSError as error:
        print(f"ERROR: {error}")

    finally:
        if username:
            with clients_lock:
                if clients.get(username) == cfd:
                    del clients[username]

                for group_name in list(groups.keys()):
                    groups[group_name].discard(username)

                    if not groups[group_name]:
                        del groups[group_name]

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
