import socket
import threading
import sys
import os

def get_dir():
    try:
        dir = sys.argv[sys.argv.index("--directory") + 1]
        return dir
    except (ValueError, IndexError):
        return 

def handle_client(client_socket: socket.socket):
    with client_socket:
        request = client_socket.recv(512).split(b"\r\n")

        req_line = request[0].split()
        header_end_idx = request.index(b"")
        headers = request[1:header_end_idx]
        body = request[-1]

        response = b""

        print("request line:", req_line)
        print("headers:", headers)
        print("body:", body)

        req_type = req_line[0]
        req_endpoint = req_line[1]

        if req_type == b"GET":
            print("got get req")
            if req_endpoint == b"/":
                response = b"HTTP/1.1 200 OK\r\n\r\n"

            elif b"/echo/" in req_endpoint:
                res_str = req_endpoint.split(b"/")[-1]
                response = b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: " + str(len(res_str)).encode() + b"\r\n\r\n" + res_str

            elif req_endpoint == b"/user-agent":
                ua_item = list(filter(lambda x: b"User-Agent" in x, headers))[0]
                ua = ua_item.split()[1]
                response = b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: " + str(len(ua)).encode() + b"\r\n\r\n" + ua

            elif b"/files/" in req_endpoint:
                filename = req_endpoint.split(b"/")[-1]
                dirname = get_dir()
                filepath = os.path.join(dirname, filename.decode())
                if os.path.exists(filepath):
                    f = open(filepath)
                    contents = f.read()
                    f.close()
                    response = b"HTTP/1.1 200 OK\r\nContent-Type: application/octet-stream\r\nContent-Length: " + str(len(contents)).encode() + b"\r\n\r\n" + contents.encode()
                else:
                    response = b"HTTP/1.1 404 Not Found\r\n\r\n"
            else:
                response = b"HTTP/1.1 404 Not Found\r\n\r\n"
        elif req_type == b"POST":
            print("got post req")
            if b"/files/" in req_endpoint:
                filename = req_endpoint.split(b"/")[-1]
                dirname = get_dir()
                filepath = os.path.join(dirname, filename.decode())
                if not os.path.exists(filepath):
                    f = open(filepath, "wb")
                    f.write(body)
                    f.close()
                response = b"HTTP/1.1 201 Created\r\n\r\n"
        client_socket.sendall(response)
            


def main():
    server_socket = socket.create_server(("localhost", 4221), reuse_port=True)

    while True:
        client_socket, _ = server_socket.accept()
        threading.Thread(target=handle_client, args=(client_socket, )).start()

if __name__ == "__main__":
    main()
