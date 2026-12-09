import socket
import threading

# receive messages from  server
def receive_messages(reader):
    try:
        while (True):
            msg = reader.readline()
            
            if not msg:
                print("Discnnected From Chat Server!")
                break

            print(msg.strip())

    except OSError as error:
        print(f"ERROR: {error}")

# connect with c hat server
def connect_chat_server(sIP, sPort):
    cfd = None

    try:
        cfd = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        cfd.connect((sIP, sPort))
        print(f"Connected To Server, IP: {sIP} | Port: {sPort}")

        username = input("Enter Yuur Username: ")
        cfd.sendall((username + "\n").encode("utf-8"))
        
        reader = cfd.makefile("r", encoding="utf-8")
        response = reader.readline().strip()
        print(response)
        
        if response == "Username Already Taken!":
            return
                
        print("Commands:")
        print("/dm username message - Send dm")
        print("/create groupname - Create Group")
        print("/join groupname - Join Group")
        print("/leave groupname - Leave Group")
        print("/group groupname message - Send Group Nessage")
        print("/addcontact username - Add Cntact")
        print("/removecontact username - Remove Contact")
        print("/contacts - View Cntacts")
        print("/quit - Disconnect")
        
        rcvThread = threading.Thread(target = receive_messages, args = (reader,), daemon = True)
        rcvThread.start()
        
        while (True):
            msg = input()

            if msg.lower() == "/quit":
                break
            
            cfd.sendall((msg + "\n").encode("utf-8"))

    except OSError as error:
        print(f"ERROR: {error}")

    finally:
        if cfd is not None:
            cfd.close()
            print("Closing Connection.....")

if __name__ == "__main__":
    
    sIP = input("Enter Server IP: ")
    connect_chat_server(sIP, 9001)
