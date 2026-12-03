import socket
import sys


host = sys.argv[1] if len(sys.argv) > 1 else '127.0.0.1'
port = 9000

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((host, port))
    server.listen()
    print(f'Server listening on {host}:{port}', flush=True)

    try:
        while True:
            client, address = server.accept()
            with client:
                client_ip, client_port = address
                server_ip = client.getsockname()[0]
                print(f'Client: {client_ip}:{client_port}', flush=True)
                client.settimeout(10)

                try:
                    client.recv(1024)
                    if client_ip == '127.0.0.1' or client_ip == server_ip:
                        reply = 'LOCAL'
                    else:
                        reply = 'REMOTE'
                    client.sendall(reply.encode())
                    print(f'Reply: {reply}', flush=True)
                except OSError as error:
                    print(f'Connection error: {error}', flush=True)
    except KeyboardInterrupt:
        print('\nServer stopped')
