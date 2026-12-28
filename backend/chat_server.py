import socket
import threading

# dict of groups & members
groups = {}

# dict ofuseers and sockets a
clients = {}
clients_lock = threading.Lock()

# self expkanatory
offline_messages = {}

# store contac ts
contacts = {}

# send dm
def dm(src, dest, msg, srcSocket):
    with clients_lock:
        destSocket = clients.get(dest)

        if destSocket is None:
            offline_messages.setdefault(dest, []).append(f"[DM] {src}: {msg}")

    if destSocket is None:
        srcSocket.sendall(f"{dest} Is Offline, DM Saved For Later Delivery!\n".encode("utf-8"))
        return

    try:
        destSocket.sendall(f"[DM] {src}: {msg}\n".encode("utf-8"))

    except OSError as error:
        print(f"ERROR: Unable To Semd DM: {error}")

# add to contact
def add_contact(username, contactName, cfd):

    with clients_lock:
        if username == contactName:
            cfd.sendall("ERROR: You Canot Add Yourself!\n".encode("utf-8"))
            return

        if contactName in contacts.get(username, set()):
            cfd.sendall("Contact Already Exists!\n".encode("utf-8"))
            return

        contacts.setdefault(username, set()).add(contactName)
    cfd.sendall(f"{contactName} Added To Your Contacts!\n".encode("utf-8"))

# remove contacts
def remove_contact(username, contactName, cfd):
    with clients_lock:
        if contactName not in contacts.get(username, set()):
            cfd.sendall("ERROR: Contact Does Not Exist!\n".encode("utf-8"))
            return

        contacts[username].remove(contactName)
    cfd.sendall(f"{contactName} Removed From   Your Contacts!\n".encode("utf-8"))

# display user's contacts
def show_contacts(username, cfd):
    with clients_lock:
        user_contacts = contacts.get(username, set()).copy()

    if not user_contacts:
        cfd.sendall("Your Con tact List Is Empty!\n".encode("utf-8"))
        return

    contact_list = ", ".join(sorted(user_contacts))
    cfd.sendall(f"Your Contacts: {contact_list}\n".encode("utf-8"))

def show_groups(username, cfd):
    with clients_lock:
        user_groups = [
            name for name, members in groups.items()
            if username in members
        ]

    if not user_groups:
        cfd.sendall("Your Groups: None\n".encode("utf-8"))
        return

    group_list = ", ".join(sorted(user_groups))
    cfd.sendall(f"Your Groups: {group_list}\n".encode("utf-8"))

# sed saved messages
def send_offline_messages(username, cfd):
    with clients_lock:
        pending = offline_messages.get(username, []).copy()

    for msg in pending:
        try:
            cfd.sendall((msg + "\n").encode("utf-8"))

            with clients_lock:
                if( username in offline_messages) and (msg in offline_messages[username]):
                    offline_messages[username].remove(msg)

                if (username in offline_messages) and not offline_messages[username]:
                    del offline_messages[username]

        except OSError as error:
            print(f"ERROR: Unable To Deliver Offline Message: {error}")
            break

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

        # send pendimg mesagges
        send_offline_messages(username, cfd)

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

            elif msg == "/create":
                cfd.sendall("Usage: /create groupname\n".encode("utf-8"))

            elif msg.startswith("/join "):
                split = msg.split(" ", 1)

                if (len(split) < 2) or not split[1].strip():
                    cfd.sendall("Usage: /join groupname\n".encode("utf-8"))
                else:
                    join_group(username, split[1].strip(), cfd)

            elif msg == "/join":
                cfd.sendall("Usage: /join groupname\n".encode("utf-8"))

            elif msg.startswith("/leave "):
                split = msg.split(" ", 1)

                if (len(split) < 2) or not split[1].strip():
                    cfd.sendall("Usage: /leave groupname\n".encode("utf-8"))
                else:
                    leave_group(username, split[1].strip(), cfd)

            elif msg == "/leave":
                cfd.sendall("Usage: /leave groupname\n".encode("utf-8"))

            elif msg.startswith("/group "):
                split = msg.split(" ", 2)

                if (len(split) < 3) or not split[1].strip() or not split[2].strip():
                    cfd.sendall("Usage: /group groupname message\n".encode("utf-8"))
                else:
                    groupName = split[1]
                    groupMsg = split[2]

                    group_message(username, groupName, groupMsg, cfd)

            elif msg == "/group":
                cfd.sendall("Usage: /group groupname message\n".encode("utf-8"))

            elif msg.startswith("/dm "):
                split = msg.split(" ", 2)

                if (len(split) < 3) or not split[1].strip() or not split[2].strip():
                    cfd.sendall("Usage: /dm username message\n".encode("utf-8"))
                else:
                    rcv = split[1]
                    dm_msg = split[2]

                    dm(username, rcv, dm_msg, cfd)

            elif msg == "/dm":
                cfd.sendall("Usage: /dm username message\n".encode("utf-8"))

            elif msg.startswith("/addcontact "):
                split = msg.split(" ", 1)

                if len(split) < 2 or not split[1].strip():
                    cfd.sendall("Usage: /addcontact username\n".encode("utf-8"))
                else:
                    add_contact(username, split[1].strip(), cfd)

            elif msg == "/addcontact":
                cfd.sendall("Usage: /addcontact username\n".encode("utf-8"))

            elif msg.startswith("/removecontact "):
                split = msg.split(" ", 1)

                if len(split) < 2 or not split[1].strip():
                    cfd.sendall("Usage: /removecontact username\n".encode("utf-8"))
                else:
                    remove_contact(username, split[1].strip(), cfd)

            elif msg == "/removecontact":
                cfd.sendall("Usage: /removecontact username\n".encode("utf-8"))

            elif msg == "/contacts":
                show_contacts(username, cfd)
            elif msg == "/groups":
                show_groups(username, cfd)
            else:
                if msg.startswith("/"):
                    cfd.sendall("ERROR: Invalid Command!\n".encode("utf-8"))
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

            broadcast(f"{username} Left The Chat Server!")

        cfd.close()
        print(f"Closing Connection For: {username}")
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
