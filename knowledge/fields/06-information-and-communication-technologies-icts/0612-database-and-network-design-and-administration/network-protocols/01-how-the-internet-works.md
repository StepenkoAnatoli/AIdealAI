---
title: How the internet works
subject: 0612/network-protocols
order: 1
levels: [3, 6]
sources: [mdn, wikibooks, python-docs, wikipedia-en]
further_reading: [mit-ocw]
---
# How the internet works

When you open a web page, your device finds a computer that may be on another continent, agrees how to talk to it, and receives many small pieces of data over different paths, usually in under a second. This lesson explains how: the layered design of networks, IP addresses and routing, the transport protocols TCP and UDP, the Domain Name System (DNS), HTTP and its encryption layer TLS, and the Wi-Fi and mobile links that connect you. The Python examples were run on one computer using only the standard library.

## Layers: dividing up the problem

Networking is split into **layers**. Each layer solves one problem and relies on the layer below it, without needing to know how that layer works inside. The model the internet actually uses is the **TCP/IP model**, usually described with four layers:

| Layer | Job | Examples |
|---|---|---|
| Application | what the programs say to each other | HTTP, DNS, SMTP (email), SSH |
| Transport | conversations between programs; reliability | TCP, UDP |
| Internet | addressing and routing packets across networks | IP (IPv4, IPv6) |
| Link | moving bits across one physical link | Ethernet, Wi-Fi |

You will also meet the seven-layer **OSI model** (physical, data link, network, transport, session, presentation, application), mainly as vocabulary: a router is "a layer 3 device" because routing is OSI layer 3.

Layers work by **encapsulation**. A browser's request is wrapped in a TCP segment (whose header lists port numbers), which is wrapped in an IP packet (whose header holds source and destination addresses), which is wrapped in an Ethernet or Wi-Fi frame for the first link. Each device reads only the header it needs: a router looks at the IP header and does not care whether the contents are a web page or a video call. That is why new applications can be invented without changing the network.

Data travels in **packets** of limited size (on ordinary Ethernet, about 1,500 bytes of payload per frame). A large file is cut into many packets that each find their own way and are reassembled at the other end. This **packet switching** lets millions of conversations share the same cables.

## IP addresses

An **IPv4** address is 32 bits, usually written as four numbers from 0 to 255 separated by dots, such as `192.168.1.77`. Thirty-two bits allow 2³² = 4,294,967,296 addresses, about 4.3 billion, which is fewer than the number of devices in use today. Two responses to the shortage are:

- **IPv6**, with 128-bit addresses written in hexadecimal groups, such as `2001:db8::1` (the `::` stands for a run of zero groups). 2¹²⁸ is about 3.4 × 10³⁸ addresses, enough for every device for the foreseeable future. IPv6 has been rolling out for many years and runs alongside IPv4.
- **NAT (network address translation)**. Homes and offices use **private** address ranges (`10.0.0.0/8`, `172.16.0.0/12` and `192.168.0.0/16`) that are not routed on the public internet. The home router has one public address and rewrites outgoing packets so that all devices share it, keeping a table so replies go back to the right device.

An address has two parts: a **network** part and a **host** part. The split is written in **CIDR notation**: `192.168.1.0/24` means the first 24 bits name the network, leaving 8 bits (256 addresses) for hosts. The same split can be written as a **subnet mask**, 255.255.255.0. Two addresses in each block are reserved: the first names the network itself and the last is the **broadcast** address, so a /24 has 254 usable host addresses. Devices on the same subnet can talk directly; anything else is sent to the **default gateway**, the router.

Devices usually get their address, gateway and DNS server automatically from a **DHCP** server, often built into the home router.

## Routing: finding the way

A **router** connects networks and forwards packets between them. Each router keeps a **routing table** that says, for each range of destination addresses, which neighbour to pass the packet to next. The router does not know the full path; it only makes the next decision, a **hop**. When several entries match, it uses the most specific one (the longest prefix). Every IP packet carries a **time to live (TTL)** counter, reduced by one at each hop; if it reaches zero the packet is dropped, so packets caught in a loop do not circulate forever.

The internet is a network of networks, made of tens of thousands of **autonomous systems** run by internet providers, universities, cloud companies and large firms. Inside one, routers share routes with protocols such as OSPF. Between them, the **Border Gateway Protocol (BGP)** lets each network announce which address ranges it can reach, and each chooses routes by its own policies. Because routes are learned from neighbours, a mistaken announcement can send traffic the wrong way, which has caused real outages.

IP is **best effort**: it does its best to deliver each packet but promises nothing. Packets can be lost when a link is busy, arrive out of order because they took different paths, or (rarely) be duplicated. Dealing with that is the job of the layer above.

## TCP and UDP

The transport layer connects programs, not just computers. It uses **port numbers** to tell programs apart: a web server usually listens on port 443 (HTTPS) or 80 (plain HTTP), and DNS uses port 53. A connection is identified by the source address and port plus the destination address and port.

**TCP (Transmission Control Protocol)** gives programs a reliable, ordered stream of bytes on top of unreliable IP:

- A connection starts with a **three-way handshake**: the client sends SYN, the server answers SYN-ACK, the client replies ACK. Both sides now agree on starting sequence numbers.
- Every byte has a **sequence number**. The receiver sends **acknowledgements**; data that is not acknowledged in time is sent again. Out-of-order pieces are put back in order.
- **Flow control** stops a fast sender from overwhelming a slow receiver, and **congestion control** makes senders slow down when the network seems overloaded, which keeps the internet as a whole from collapsing.

**UDP (User Datagram Protocol)** is much simpler: each message (a **datagram**) is sent on its own, with no handshake, no acknowledgements and no ordering. It is a thin layer over IP that adds port numbers and a checksum.

| | TCP | UDP |
|---|---|---|
| Connection set-up | yes, handshake | none |
| Delivery | reliable, ordered | best effort, may lose or reorder |
| Overhead and delay | higher | lower |
| Typical uses | web pages, email, file transfer, SSH | DNS queries, live voice and video, online games |

Why choose to lose data? In a live call, a packet that arrives half a second late is useless, so retransmitting it only adds delay. A DNS question fits in one datagram, so a handshake would double the time taken. Some protocols build their own reliability on UDP: **QUIC**, used by HTTP/3, does so to set up connections faster.

## DNS: names to addresses

People remember names like `example.org`; packets need IP addresses. The **Domain Name System (DNS)** is the internet's distributed directory that translates between them.

Names form a hierarchy read right to left: the **root**, a **top-level domain** such as `.org`, the domain `example.org`, then perhaps a host `www.example.org`. No single computer holds every name; each level knows who is responsible for the level below. A lookup works like this:

1. Your device asks its configured **resolver** (often run by your internet provider, or a public resolver).
2. If the resolver has a recent answer in its **cache**, it replies at once.
3. Otherwise it asks a **root server**, which replies: "I don't know `example.org`, but here are the servers for `.org`."
4. It asks a `.org` server, which refers it to the **authoritative** servers for `example.org`.
5. The authoritative server returns the answer, for instance an **A record** (an IPv4 address) or an **AAAA record** (an IPv6 address).
6. The resolver returns the answer to your device and caches it for the time the record allows (its **TTL**, often minutes to hours).

Caching makes DNS fast: most lookups end at the resolver. Other record types include **CNAME** (an alias) and **MX** (which servers receive the domain's email). Classic DNS is unencrypted, so others on the path can see which names you look up; **DNSSEC** adds signatures so answers can be checked, and DNS over HTTPS encrypts the queries.

## HTTP and TLS

The web runs on **HTTP (Hypertext Transfer Protocol)**, a request–response protocol. The client sends a **request** made of a method, a path and headers; the server sends a **response** made of a status code, headers and usually a body.

- Common **methods**: GET (fetch a resource), POST (submit data), PUT (replace), DELETE (remove).
- **Status codes** are grouped by their first digit: 2xx success (200 OK), 3xx redirection (301 Moved Permanently), 4xx client errors (404 Not Found, 403 Forbidden), 5xx server errors (500 Internal Server Error).
- **Headers** carry extra information: `Host` (which website, since one server may host many), `Content-Type` (what kind of data the body is), `Cache-Control`, and `Cookie`, which lets a stateless protocol remember a session.

HTTP/1.1 is plain text, as Example 2 shows. HTTP/2 keeps the same meaning but sends binary frames and lets many requests share one connection; HTTP/3 runs over QUIC instead of TCP.

Plain HTTP can be read and changed by anyone on the path, such as a café's Wi-Fi or a compromised router. **TLS (Transport Layer Security)** fixes this, and HTTP over TLS is **HTTPS**. When the connection starts, the TLS **handshake**:

1. agrees on which cryptographic algorithms to use;
2. lets the server prove its identity with a **certificate**, a document binding the domain name to a public key, signed by a **certificate authority** that the browser already trusts;
3. uses public-key cryptography to agree on fresh secret keys, so that everything afterwards is encrypted and protected against tampering.

The padlock in the browser means the connection is encrypted and the server holds a valid certificate *for that name*. It does not mean the site is honest: a fraudulent site can have a perfectly valid certificate for its own look-alike domain. The current version, TLS 1.3, was published in 2018.

## Wi-Fi and mobile networks

All of this needs a first link from your device to the network.

**Wi-Fi** is the IEEE 802.11 family of wireless network standards. A **wireless access point** (often inside the home router) talks to devices by radio, mainly in the 2.4 GHz and 5 GHz bands, with newer versions also using 6 GHz. Lower frequencies reach further and pass through walls better; higher ones carry more data over shorter distances. Since anyone nearby can receive radio, Wi-Fi traffic is encrypted with WPA2 or WPA3, but only over the radio hop; beyond the access point, protection comes from TLS.

**Mobile networks** divide an area into **cells**, each served by a base station. Your phone talks by radio to a nearby one, and as you move the network hands your connection from cell to cell (**handover**). Base stations link to the operator's **core network**, which authenticates your SIM, tracks where to reach you and connects to the internet. Each generation, from 2G (digital voice and text) to 5G, has raised data rates and lowered delay. Whether the first link is Wi-Fi, mobile or fibre, from the IP layer upwards everything works the same way, which is the point of layering.

## Worked examples

**Example 1: working with addresses and subnets.** Python's `ipaddress` module does subnet arithmetic exactly:

```python
import ipaddress

net = ipaddress.ip_network("192.168.1.0/24")
print(net.netmask, net.num_addresses, len(list(net.hosts())))
print(net.network_address, net.broadcast_address)

host = ipaddress.ip_address("192.168.1.77")
print(host in net, host.is_private)
print(ipaddress.ip_address("8.8.8.8").is_private)

for sub in net.subnets(new_prefix=26):
    print(sub, sub.num_addresses - 2, "usable hosts")
```

Output:

```
255.255.255.0 256 254
192.168.1.0 192.168.1.255
True True
False
192.168.1.0/26 62 usable hosts
192.168.1.64/26 62 usable hosts
192.168.1.128/26 62 usable hosts
192.168.1.192/26 62 usable hosts
```

Check by hand. A /24 leaves 32 − 24 = 8 host bits, so 2⁸ = 256 addresses, minus the network and broadcast addresses, gives 254 hosts. Splitting into /26 blocks leaves 6 host bits: 2⁶ = 64 addresses per block, 62 usable, and 256 / 64 = 4 blocks starting at 0, 64, 128 and 192. The address 192.168.1.77 falls inside 192.168.1.0/24 and in the private 192.168.0.0/16 range; 8.8.8.8 is a public address.

**Example 2: speaking HTTP by hand.** This program starts a tiny web server on the same computer (address 127.0.0.1, the **loopback** address, which never leaves the machine), then opens a TCP connection to it and types an HTTP request directly. The folder `site` holds one file, `index.html`, containing `<h1>Hello</h1>` and a newline.

```python
import socket, threading
from http.server import HTTPServer, SimpleHTTPRequestHandler

class Handler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory="site", **kwargs)   # serve the folder "site"
    def log_message(self, *args):
        pass                                                  # keep the output quiet

# A tiny web server on this computer, port 8000
server = HTTPServer(("127.0.0.1", 8000), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()

# A client speaking HTTP/1.1 by hand over a TCP connection
with socket.create_connection(("127.0.0.1", 8000)) as sock:
    sock.sendall(b"GET /index.html HTTP/1.1\r\n"
                 b"Host: 127.0.0.1\r\n"
                 b"Connection: close\r\n\r\n")
    reply = b""
    while chunk := sock.recv(4096):
        reply += chunk

head, body = reply.split(b"\r\n\r\n", 1)
lines = head.decode().split("\r\n")
print(lines[0])                                   # the status line
for line in lines[1:]:
    if line.startswith(("Content-type", "Content-Length")):
        print(line)
print(body.decode().strip())
server.shutdown()
```

Output:

```
HTTP/1.1 200 OK
Content-type: text/html
Content-Length: 15
<h1>Hello</h1>
```

`create_connection` performs the TCP three-way handshake with port 8000. The request is plain text: a request line (method, path, version), a `Host` header, and a blank line (`\r\n\r\n`) marking the end of the headers. The response starts with a status line (200 OK), then headers, a blank line and the body. `Content-Length: 15` counts the 14 characters of `<h1>Hello</h1>` plus the newline. A real browser does the same thing, except that for an `https://` address it first runs a TLS handshake, so everything after that is encrypted.

## Common mistakes

- Thinking the internet and the web are the same thing. The web (HTTP, pages, links) is one application running on the internet; email and video calls are others.
- Assuming TCP is always better because it is "reliable". For live media, late data is worse than lost data.
- Forgetting that every subnet loses two addresses to the network and broadcast addresses.
- Believing the padlock means a site is trustworthy. It means the connection is encrypted to the owner of that name, which may be a look-alike.
- Thinking Wi-Fi encryption protects you all the way to the website; it protects only the radio hop.
- Expecting a DNS change to take effect everywhere at once; cached answers live until their TTL expires.

## Key terms

- **Encapsulation**: wrapping each layer's data inside the header of the layer below.
- **IP address**: a numeric address for a network interface; 32 bits in IPv4, 128 bits in IPv6.
- **CIDR / prefix length**: notation such as /24 giving how many leading bits of an address name the network.
- **NAT**: rewriting addresses so many devices with private addresses share one public address.
- **Router**: a device that forwards packets between networks using a routing table.
- **BGP**: the protocol networks use to tell each other which address ranges they can reach.
- **Port**: a number that identifies a program or service on a host.
- **TCP / UDP**: the reliable, connection-based transport protocol / the simple, connectionless one.
- **DNS resolver**: the server that looks up names on your behalf and caches the answers.
- **TLS certificate**: a signed document binding a domain name to a public key.

## Check yourself

1. Which layer of the TCP/IP model does a router mainly work at, and what part of a packet does it read?
Answer: the internet layer; it reads the destination IP address in the IP header.

2. How many usable host addresses are there in a /28 network?
Answer: 14. There are 32 − 28 = 4 host bits, so 2⁴ = 16 addresses, minus the network and broadcast addresses.

3. Why are addresses like 192.168.0.10 used in millions of homes at once without clashing?
Answer: they are private addresses, not routed on the public internet; each home router uses NAT to share one public address.

4. Give one reason a video call might use UDP rather than TCP.
Answer: retransmitting lost packets would arrive too late to be useful and would add delay; it is better to skip lost data and keep going.

5. In a DNS lookup, what does a root server answer when asked about `example.org`?
Answer: it does not give the address; it refers the resolver to the servers responsible for the `.org` top-level domain.

6. What do the status codes 404 and 500 tell you, and whose fault is each, broadly?
Answer: 404 Not Found is a client error (the requested resource does not exist); 500 Internal Server Error means something went wrong on the server.

7. What two things does the TLS handshake achieve before any web page is sent?
Answer: it authenticates the server with a certificate for the domain name, and it sets up shared secret keys so the rest of the connection is encrypted and protected from tampering.

## Sources and further reading
- [MDN Web Docs](https://developer.mozilla.org): the guides "How does the Internet work?", "What is a domain name?" and the HTTP overview, including status codes and headers.
- [Wikibooks](https://en.wikibooks.org): the book "Communication Networks" for layers, routing and protocols in more depth.
- [Python documentation](https://docs.python.org/3/): the `ipaddress`, `socket` and `http.server` module pages used in the examples.
- [MIT OpenCourseWare](https://ocw.mit.edu): computer networks course materials on routing and TCP.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Internet protocol suite", "Transmission Control Protocol", "Domain Name System", "Border Gateway Protocol" and "Transport Layer Security".
