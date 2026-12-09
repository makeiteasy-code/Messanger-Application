import socket
import argparse
import threading

# find ip of this computer on the network, try to connect to google by udp, it retrieves the ip
# of the lcaol server it uses to comtact. in case fails, it sends local lopback address
def find_ip_server():
    temp = None
    
    try:
        temp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        temp.connect(("8.8.8.8", 53))
        sIP = temp.getsockname()[0]

        return sIP

    except OSError as err:
        print(f"ERROR: {err}, Returning Lcal IP...")
        return "127.0.0.1"
    
    finally:
        if temp is not None:
            temp.close()

# commect to client, get response, send back connec tion typee
def connect_client(cfd, clientAddress, sIP):
    
    cIP = clientAddress[0]
    cPort = clientAddress[1]
    print(f"Client Connected Sucvessfuly! IP: {cIP} | Port: {cPort}")
    
    try:
        msg = cfd.recv(1024).decode("utf-8")
        print(f"Client Sent Mesasge: {msg}")
        
        connection = "REMOTE"
        
        if cIP == "127.0.0.1" or cIP == sIP:
            connection = "LOCAL"

        response = connection
        cfd.sendall(response.encode("utf-8"))
        print(f"Client's Connection Type: {connection}")

    except OSError as error:
        print(f"ERROR: {error}!")

    finally:
        cfd.close()
        print("Closing Connection.....")

# make server socket, bind & listen to client requests and send raponses
def run_server(sHost, sPort):

    sIP = find_ip_server()
    sfd = None

    try:
        sfd = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sfd.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sfd.bind((sHost, sPort))

        print(f"Socket Created & Binded To Host: {sHost}, Port: {sPort}")
        print(f"Sarver's IP: {sIP}")
        
        sfd.listen()
        print("Listening.....")

        while (True):

            cfd, clientAddress = sfd.accept()
            print(f"Server Conected To {clientAddress}")

            try:
                cThread = threading.Thread(target = connect_client, args = (cfd, clientAddress, sIP))
                cThread.start()
            
            except RuntimeError as error:
                print(f"ERROR: {error}")
                cfd.close()

    except OSError as error:
        print(f"ERRooR: {error}")

    finally:
        if sfd is not None:
            sfd.close()
            print("Clsoing Server.....")

if __name__ == "__main__":

    parser = argparse.ArgumentParser(description = "TCP Messenger Server")

    parser.add_argument(
        "--host",
        default = "127.0.0.1",
        help = "IP To Bind Server"
    )

    parser.add_argument(
        "--port",
        type=int,
        default=9000,
        help="Port Num For Server"
    )

    args = parser.parse_args()
    run_server(args.host, args.port)
