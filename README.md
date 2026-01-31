# TCP File-Transfer Programs | UC COSC264 Project

## How to use it

### Running the server

In one computer, run `python3 server.py <port number>` where `<port number>` must be an integer between 1024 and 32767

### Running the client

Run `python3 <host's ip address> <port> <desired filename> <output filename destination>`. If you wish to run both the client and server on the same computer, use `localhost` as your host's ip address

### Example Usage
>
> **_NOTE:_**  All these files are run in the same computer and cat.jpg is in the same directory as server.py

`> python3 server.py 3000`

`> python3 client.py localhost 3000 cat.jpg newCat.jpg`

As a result, a copy of cat.jpg will be saved as newCat.jpg in the same directory as client.py
