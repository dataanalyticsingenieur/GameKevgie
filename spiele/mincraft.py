"""Verbindung zwischen den Spielern (nur Python-Standardbibliothek)."""
import json
import queue
import socket
import threading

PORT = 5555
FRAGE = b"wer ist Gastgeber?"
ANTWORT = b"ich bin Gastgeber"


def find_host(port):
    """Ruft ins WLAN: Gibt es schon einen Gastgeber?"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    s.settimeout(1)
    # auch an die Broadcast-Adresse des eigenen Netzes (wichtig für Windows)
    targets = ["255.255.255.255", my_ip().rsplit(".", 1)[0] + ".255"]
    try:
        for _ in range(3):
            for target in targets:
                try:
                    s.sendto(FRAGE, (target, port))
                except OSError:
                    pass
            try:
                data, sender = s.recvfrom(100)
                if data == ANTWORT:
                    return sender[0]
            except OSError:
                pass
    finally:
        s.close()
    return ""


def my_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


class Net:
    def __init__(self, address="", port=PORT):
        """Leere Adresse = Gastgeber suchen, sonst selbst Gastgeber werden."""
        if not address:
            print("Suche einen Mitspieler ...")
            address = find_host(port)
            print("Gefunden!" if address else "Keiner da, du bist der Gastgeber.")
        self.is_host = not address
        self.inbox = queue.Queue()      # (Verbindung, Nachricht)
        self.peers = {}                 # Verbindung -> Spielernummer
        self.next_id = 1
        if self.is_host:
            self.server = socket.create_server(("0.0.0.0", port))
            threading.Thread(target=self._accept, daemon=True).start()
            threading.Thread(target=self._answer, args=(port,), daemon=True).start()
        else:
            conn = socket.create_connection((address, port), timeout=5)
            conn.settimeout(None)
            self.peers[conn] = 0
            threading.Thread(target=self._read, args=(conn,), daemon=True).start()

    def _answer(self, port):
        """Der Gastgeber meldet sich, wenn jemand sucht."""
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.bind(("0.0.0.0", port))
        while True:
            try:
                data, sender = s.recvfrom(100)
                if data == FRAGE:
                    s.sendto(ANTWORT, sender)
            except OSError:
                pass

    def _accept(self):
        while True:
            conn, _ = self.server.accept()
            self.inbox.put((conn, {"t": "join"}))
            threading.Thread(target=self._read, args=(conn,), daemon=True).start()

    def _read(self, conn):
        try:
            for line in conn.makefile("r", encoding="utf-8"):
                self.inbox.put((conn, json.loads(line)))
        except (OSError, ValueError):
            pass
        self.inbox.put((conn, {"t": "bye"}))

    def send(self, msg, only=None, skip=None):
        data = (json.dumps(msg) + "\n").encode()
        for conn in ([only] if only else list(self.peers)):
            if conn is not skip:
                try:
                    conn.sendall(data)
                except OSError:
                    pass    # der Lese-Thread meldet das Ende

    def receive(self):
        """Alle neuen Nachrichten. Der Gastgeber leitet sie an die anderen weiter."""
        while not self.inbox.empty():
            conn, msg = self.inbox.get()
            if self.is_host:
                if msg["t"] == "join":
                    self.peers[conn] = self.next_id
                    self.next_id += 1
                elif conn in self.peers:
                    msg["id"] = self.peers[conn]
                    self.send(msg, skip=conn)
                    if msg["t"] == "bye":
                        del self.peers[conn]
            else:
                msg.setdefault("id", 0)
            yield conn, msg