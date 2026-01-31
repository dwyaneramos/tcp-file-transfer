from sys import argv, exit
from socket import socket, AF_INET, SOCK_STREAM

def get_port():
    """sdfds"""
    try:
        port = int(argv[1])
    except ValueError:
        print(f"ERROR: The value '{argv[1]}' is not an integer")
        exit()
    
    if port < 1024 or port > 32767:
        print(f"ERROR: The value '{argv[1]}' is not an integer between 1024 and 32767")
        exit()
    
    return port


def create_socket():
    """dsfds"""
    print("Server creating socket")
    try:
        s = socket(family=AF_INET, type=SOCK_STREAM)
        return s
    except OSError:
        print("ERROR: Failed to create socket")
        exit()

def bind_socket(port, s):
    """sdfdsf"""
    print(f"Server binding to port {port}")
    try:
        s.bind(("0.0.0.0", port))
    except OSError:
        print("ERROR: Failed to bind socket")
        s.close()
        exit()

def socket_listen(s):
    """sfds"""
    print("Server listening")
    try:
        s.listen()
    except OSError:
        print("ERROR: Failed to listen for connections")
        s.close()
        exit()


def get_header(conn):
    """sdfsd"""
    header = bytearray(0)
    while len(header) != 4:
        try:
            header += conn.recv(4)
        except TimeoutError:
            print("ERROR: Receiving timed out, dropping request")
            return False
        except OSError:
            print("ERROR: Failed to receive data, dropping request")
            return False
        except:
            print("ERROR: Failed to receive data, dropping request")
            return False

    return header

def validate_packet(header, conn):
    """sfdsf"""
    magic_no = (header[0] << 8) | header[1]
    if magic_no != 0xFB23:
        print("ERROR: Received packet magic number is invalid, dropping request")
        return False
    
    type_field = header[2]
    if type_field != 0x01:
        print("ERROR: Received packet is not a file request, dropping request")
        return False
    
    filename_len = header[3]
    if filename_len == 0:
        print("ERROR: Received packet has an empty filename, dropping request")
        return False
    
    
    return True


def get_filename(conn, header):
    """sdfds"""
    try:
        filename_len = header[3]    
        req_filename = bytearray(0)
        while len(req_filename) != filename_len:
            try:
                req_filename += conn.recv(filename_len)

            except TimeoutError:
                print("ERROR: Receiving timed out, dropping request")
                return False
            
            except OSError:
                print("ERROR: Failed to receive data, dropping request")
                return False

            except:
                print("ERROR: Failed to receive data, dropping request")
                return False
        ######################
        try:
            req_filename = req_filename.decode('utf-8')
            # ## FORCE DECODE ERROR
            # a = b'\x80'
            # a.decode('utf8')
            # ## FORCE DECODE ERROR
        except UnicodeDecodeError:
            print("ERROR: Received filename cannot be decoded, dropping request")
            return False

        print(f"Received file request for '{req_filename}'")
        return req_filename

    except:
        print("ERROR: Failed to receive data, dropping request")
        return False

def open_file(req_filename, file_res_packet, conn):
    """dsfds"""
    try:
        with open(req_filename, 'rb') as f:
            content = f.read()
        
        print("File successfully read")

        file_len = len(content)
        file_res_packet[3] = 0x01
        file_res_packet[4] =  file_len >> 24
        file_res_packet[5] = (file_len >> 16) & 0x00FF
        file_res_packet[6] = (file_len >> 8) & 0x0000FF
        file_res_packet[7] = file_len & 0x000000FF

        # Send packet
        try:
            num_bytes_sent = 0
            while num_bytes_sent < 8:
                num_bytes_sent += conn.send(file_res_packet)
            return f, content
        except TimeoutError:
            print("Receiving timed out, dropping request")
            return False, False

        except:
            print("ERROR: Failed to send data, dropping request")
            return False, False

    except:
        print("File not available")
        # SEND RESPONSE PACKET
        file_res_packet[3] = 0x00
        file_res_packet[4] = 0x00
        file_res_packet[5] = 0x00
        file_res_packet[6] = 0x00
        file_res_packet[7] = 0x00

        # Send packet
        try:
            
            num_bytes_sent = 0
            while num_bytes_sent < 8:
                num_bytes_sent += conn.send(file_res_packet)
            return "send", bytearray(0)
        except TimeoutError:
            print("Receiving timed out, dropping request")
            return False, False
        except:
            print("ERROR: Failed to send data, dropping request")
            return False, False



def send_packet(f, content, conn):
    """dsfsf"""
    #Combine header with content
    file_len = len(content)

    # Send packet
    try:
        num_bytes_sent = 0
        while num_bytes_sent < file_len:
            num_bytes_sent += conn.send(content)
        print(f"Response sent ({num_bytes_sent} bytes)")
        return True
    except TimeoutError:
        print("Receiving timed out, dropping request")
        return False
    except:
        print("ERROR: Failed to send data, dropping request") 
        return False
    
def check_argv_valid():
    """dsfdsfs"""
    if len(argv) != 2:
        print("ERROR: One command line argument required: port")
        exit()
    
    
def create_file_res_packet():
    """dsfds"""
    file_res_packet = bytearray(8)
    file_res_packet[0] = 0xFB23 >> 8
    file_res_packet[1] = 0xFB23 & 0x00FF
    file_res_packet[2] = 0x02
    return file_res_packet

def main():
    """sdfds"""
    # check if one argument
    check_argv_valid()
    port = get_port()
    s = create_socket()
    conn = None
    bind_socket(port, s)
    socket_listen(s)

    try:
        while True:
            print("Waiting for connections...")
            try:
                conn, address = s.accept()
                conn.settimeout(1)
            except OSError:
                print("ERROR: Failed to accept connection, dropping request")
                continue

            print(f"Accepted connection from {address[0]}")

            try:
                ### GET HEADER ###
                header = get_header(conn)
                if not header:
                    continue
                
                ### VALIDATE PACKET ###
                if not validate_packet(header, conn):
                    continue
                req_filename = get_filename(conn, header)


                ### OPEN FILE IF GETTING FILENAME WAS SUCCESSFULL ###    
                
                if not req_filename:
                    continue
                file_res_packet = create_file_res_packet()
                f, content = open_file(req_filename, file_res_packet, conn)

                ### SEND PACKET IF WRITE FILE WAS SUCCESSFUL ###
                if not f:
                    continue
                send_packet(f, content, conn)
            finally:
                if conn:
                    conn.close()
                
    except:
        s.close()

main()
