import socket
import sys


server_ip = sys.argv[1] if len(sys.argv) > 1 else '127.0.0.1'
message = sys.argv[2] if len(sys.argv) > 2 else 'Hello server'
port = 9000

try:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
        client.settimeout(10)
        client.connect((server_ip, port))
        client.sendall(message.encode())
        client.shutdown(socket.SHUT_WR)
        reply = b''
        while True:
            data = client.recv(1024)
            if not data:
                break
            reply += data
        print(reply.decode())
except OSError as error:
    print(f'Connection failed: {error}')
    sys.exit(1)
