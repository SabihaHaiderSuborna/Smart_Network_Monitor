"""TCP and UDP server/client helpers for the Smart Network Monitor."""
import socket
import threading
import time

class NetworkServer:
    def __init__(self, host="127.0.0.1", tcp_port=50501, udp_port=50502):
        self.host = host
        self.tcp_port = tcp_port
        self.udp_port = udp_port
        self._stop = threading.Event()
        self._threads = []
        self._sockets = []

    def start(self):
        self._stop.clear()
        tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        tcp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        tcp.bind((self.host, self.tcp_port))
        udp.bind((self.host, self.udp_port))
        tcp.listen(5)
        tcp.settimeout(0.5)
        udp.settimeout(0.5)
        self._sockets = [tcp, udp]
        t1 = threading.Thread(target=self._tcp_loop, args=(tcp,), daemon=True)
        t2 = threading.Thread(target=self._udp_loop, args=(udp,), daemon=True)
        self._threads = [t1, t2]
        for thread in self._threads:
            thread.start()

    def _tcp_loop(self, server_socket):
        while not self._stop.is_set():
            try:
                conn, address = server_socket.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            with conn:
                try:
                    data = conn.recv(4096)
                    if data:
                        conn.sendall(data)  # TCP echo: reliable byte-stream response
                except OSError:
                    pass

    def _udp_loop(self, server_socket):
        while not self._stop.is_set():
            try:
                data, address = server_socket.recvfrom(4096)
            except socket.timeout:
                continue
            except OSError:
                break
            try:
                server_socket.sendto(data, address)  # UDP echo: independent datagram response
            except OSError:
                pass

    def stop(self):
        self._stop.set()
        for sock in self._sockets:
            try:
                sock.close()
            except OSError:
                pass
        self._sockets = []

def tcp_test(host, port, payload=b"TCP network monitor test"):
    """Connect, send bytes, receive the echoed bytes, and measure round-trip time."""
    start = time.perf_counter()
    with socket.create_connection((host, port), timeout=3) as client:
        client.settimeout(3)
        client.sendall(payload)
        received = client.recv(4096)
    elapsed = (time.perf_counter() - start) * 1000
    if received != payload:
        raise RuntimeError("TCP response did not match the sent data")
    return {
        "ok": True,
        "rtt_ms": elapsed,
        "bytes_sent": len(payload),
        "bytes_received": len(received),
    }

def udp_test(host, port, count=10, timeout=1.0):
    """Send numbered UDP datagrams and calculate loss and average round-trip time."""
    rtts = []
    received = 0
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(timeout)
        for sequence in range(count):
            payload = f"UDP-PING-{sequence}".encode("utf-8")
            start = time.perf_counter()
            client.sendto(payload, (host, port))
            try:
                data, _ = client.recvfrom(4096)
                if data == payload:
                    received += 1
                    rtts.append((time.perf_counter() - start) * 1000)
            except socket.timeout:
                continue
    loss = ((count - received) / count * 100) if count else 0
    average = (sum(rtts) / len(rtts)) if rtts else 0.0
    return {
        "ok": received > 0,
        "sent": count,
        "received": received,
        "packet_loss_percent": loss,
        "average_rtt_ms": average,
    }
