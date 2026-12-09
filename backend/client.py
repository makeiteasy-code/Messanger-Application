import socket
import argparse

def connect_server(sIP, sPort):
    cfd = None

    try:
        cfd = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        cfd.connect((sIP, sPort))
        print(f"Conceted To Server: {sIP} | Port: {sPort}")

        msg = input("Enter Message: ")
        
        cfd.sendall(msg.encode("utf-8"))
        print(f"Mesage Sent To Server: {msg}")

        response = cfd.recv(1024).decode("utf-8")
        print(f"Server Response: {response}")

    except OSError as error:
        print(f"ERROR: {error}")

    finally:
        if cfd is not None:
            cfd.close()
            print("Colsing Connection.....")


if __name__ == "__main__":
    
    parser = argparse.ArgumentParser(description = "TCP Messenger Client")

    parser.add_argument(
        "--host",
        required = True,
        help = "Server IP"
    )

    parser.add_argument(
        "--port",
        type = int,
        default = 9000,
        help = "Servr Port"
    )

    args = parser.parse_args()
    connect_server(args.host, args.port)
