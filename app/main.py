import socket


def main():
    server_socket = socket.create_server(("localhost", 4221), reuse_port=True)
    client_socket, address = server_socket.accept()

    with client_socket:
        response = b"HTTP/1.1 200 OK\r\n\r\n"
        client_socket.sendall(response)




if __name__ == "__main__":
    main()
