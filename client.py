from sys import exit, argv
from socket import AF_INET, SOCK_STREAM, getaddrinfo, socket
from os import remove, path


def get_port():
    """sdfds"""
    # Check if port is an integer
    try:
        PORT = int(argv[2])
    except ValueError:
        print(f"ERROR: The value '{argv[2]}' is not an integer")
        exit()
    except OSError:
        print(f"ERROR: The value '{argv[2]}' is not an integer")
        exit()

    # Check if port is in range

    if PORT < 1024 or PORT > 32767:
        print(f"ERROR: The value '{PORT}' is not an integer between 1024 and 32767")
        exit()
    
    return PORT


def get_services(IP, PORT):
    """SDfds"""
    try:
        services = getaddrinfo(IP, PORT, AF_INET, SOCK_STREAM)
    except OSError:
        print("ERROR: Hostname cannot be resolved")
        exit()
    
    return services

def get_req_file():
    try:
        REQ_FILE = argv[3]
        REQ_FILE_ENCODED = REQ_FILE.encode('utf-8')
        len_req = len(REQ_FILE_ENCODED)
        if len_req < 1:
            print("ERROR: The requested filename is too short")
            exit()
        elif len_req > 255:
            print(f"ERROR: The requested filename is too long ({len_req} bytes)")
            exit()
               
    except OSError:
        exit()
    
    return REQ_FILE

 	


def get_dest_file():
    """SFDSF"""
    # Validate destination filename

    try:
        DEST_FILE = argv[4]
        len_dest_bytes = len(DEST_FILE.encode('utf-8'))
        if len_dest_bytes < 1:
            print("ERROR: The destination filename is too short")
            exit()
        if len_dest_bytes > 255:
            print(f"ERROR: The destination filename is too long ({len_dest_bytes} bytes)")
            exit()
        if path.exists(DEST_FILE):
            print(f"ERROR: The destination file '{DEST_FILE}' already exists")
            exit()
    except OSError:
        exit()
    
    return DEST_FILE

def create_socket():
    """sdfdsfs"""
    print("Creating socket")

    try:
        s = socket(AF_INET, SOCK_STREAM)
    except OSError:
        print("ERROR: Failed to create socket")
        exit()
    return s

def connect_socket(IP, PORT, address, REQ_FILE, s):
    """sdsfsd"""
    # address in form of (IP, PORT)
    print(f"Connecting to {IP}:{PORT}")
    
    try:
        s.connect(address)
        print(f"Connected, requesting file '{REQ_FILE}'")
    except OSError:
        print("ERROR: Failed to connect to server")
        s.close()
        exit()

def create_file_req_packet(REQ_FILE):
    REQ_FILE_ENCODED = REQ_FILE.encode('utf-8')
    len_req = len(REQ_FILE_ENCODED)
    magic_num = 0xFB23
    type = 0x01
    
    # By default, this packet will have 4 bytes
    file_req_packet = bytearray(4)
    file_req_packet[0] = magic_num >> 8
    file_req_packet[1] = magic_num & 0x00FF
    file_req_packet[2] = type
    file_req_packet[3] = len_req
    # Adding the filename
    file_req_packet += bytearray(REQ_FILE, 'utf-8')

    return file_req_packet

def send_request(s, file_req_packet):
    # Sending the request
    try:
        amount = s.send(file_req_packet)
    except OSError:
        print("ERROR: Failed to send data")
        s.close()
        exit()
    
def get_header(s):
    """dsfds"""
    # Receiving header (8 bytes)
    try:
        header = bytearray(0)
        while len(header) != 8:
            try:
                header += s.recv(8)
            except TimeoutError:
                print("ERROR: Receiving timed out")
                s.close()
                exit()
            except OSError:
                print("ERROR: Failed to receive data")
                s.close()
                exit()
    except TimeoutError:
            print("ERROR: Receiving timed out")
            s.close()
            exit()
    except OSError:
                print("ERROR: Failed to receive data")
                s.close()
                exit()
    return header

def validate_header(header, REQ_FILE, s):
    """sdfds"""
    # Validate packet header

    magic_no = (header[0] << 8) | header[1]
    if magic_no != 0xFB23:
        print("ERROR: Received packet magic number is invalid")
        s.close()
        exit()
    
    type_field = header[2]
    if type_field != 0x02:
        print("ERROR: Received packet is not a file response")
        s.close()
        exit()
    
    status_code = header[3]

    if status_code != 0 and status_code != 1:
        print("ERROR: Received packet has an invalid status code")
        s.close()
        exit()
    
    if status_code == 0:
        print("ERROR: The server was unable to locate requested file")
        s.close()
        exit()
    else:
        # Status code is 1 i.e., there is data
        print(f"Saving received file as '{REQ_FILE}'")

def open_file(DEST_FILE, s):
    try:
        f = open(DEST_FILE, 'wb')
    except:
        print("ERROR: Failed to write file")
        s.close()
        #f.close()
        exit()
    return f

def receive_data(DEST_FILE, header, s,f):
    """SDFDS"""
    req_file_len = header[4] << 24 | ((header[5] << 16)) | header[6] << 8 | header[7]
    received_data = bytearray(0)
    # Receiving the meat
    try:
        while len(received_data) < req_file_len:
            received_data += s.recv(4096)
            print(f"Received {len(received_data)}/{req_file_len} bytes...")
        try:
            f.write(received_data)
        except:
            print("ERROR: Failed to write file")
            remove(DEST_FILE)
            s.close()
            f.close()
            exit()
    except TimeoutError:
        print("ERROR: Receiving timed out")
        remove(DEST_FILE)
        s.close()
        f.close()
        exit()
    except OSError:
        print("ERROR: Failed to receive data")
        remove(DEST_FILE)
        s.close()
        f.close()
        exit()
    
    return received_data, req_file_len

def main():
    """sdfd"""
    # Check for 4 command line arguments
    if len(argv) != 5:
        print("ERROR: Four command line arguments required: host, port, req-file, and dest-file")
        exit()

    IP = argv[1]
    PORT = get_port()
    services = get_services(IP, PORT)
    
    # Validate request filename
    REQ_FILE = get_req_file()
    
    DEST_FILE = get_dest_file()

    # Initialisation Done
    # Requesting and writing the file

    # Create a TCP Socket
    s = create_socket()
    s.settimeout(1)

    # Connect to server, suing the result from the earlier call  
    family, type, proto, canonname, address = services[0]  
    IP, PORT = address
    connect_socket(IP, PORT, address, REQ_FILE, s)

    file_req_packet = create_file_req_packet(REQ_FILE)

    send_request(s, file_req_packet)

    
    # Receiving a file response packet

    header = get_header(s)

    
    validate_header(header, DEST_FILE, s)

    f = open_file(DEST_FILE, s)

    received_data, req_file_len = receive_data(DEST_FILE, header, s, f)
    
    if len(received_data) != req_file_len:
        print("ERROR: Received an unexpected number of bytes")
        remove(DEST_FILE)
        s.close()
        f.close()
        exit()

    print("File received successfully")
    # Step 8, close everything and exit
    s.close()
    f.close()
    exit()

main()
