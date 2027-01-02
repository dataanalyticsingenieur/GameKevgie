"""Einfaches Netzwerk für das Mehrspieler-Spiel (nur für das eigene WLAN)."""
import json
import queue
import socket
import threading

PORT = 5555


def my_ip():
    """Die IP-Adresse dieses Computers im WLAN."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))   # es wird nichts gesendet
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


class Net:
    def __init__(self, address=""):
        self.is_host = not address
        self.inbox = queue.Queue()
        self.peers = {}                    # Verbindung -> Spielernummer
        self.next_id = 1
        if self.is_host:
            server = socket.socket()
            server.bind(("", PORT))
            server.listen()
            threading.Thread(target=self._accept, args=(server,), daemon=True).start()
        else:
            conn = socket.create_connection((address, PORT), timeout=10)
            conn.settimeout(None)
            self._add(conn, 0)

    def _accept(self, server):
        while True:
            conn, _ = server.accept()
            player = self.next_id
            self.next_id += 1
            self._add(conn, player)
            self.inbox.put((conn, {"t": "join"}))

    def _add(self, conn, player):
        self.peers[conn] = player
        threading.Thread(target=self._read, args=(conn, player), daemon=True).start()

    def _read(self, conn, player):
        try:
            with conn.makefile("r", encoding="utf-8") as lines:
                for line in lines:
                    self.inbox.put((conn, json.loads(line)))
        except (OSError, ValueError):
            pass
        self.peers.pop(conn, None)
        self.inbox.put((conn, {"t": "bye", "id": player}))

    def send(self, msg, only=None, skip=None):
        if self.is_host and msg["t"] == "move" and "id" not in msg:
            msg = {**msg, "id": 0}
        data = (json.dumps(msg) + "\n").encode("utf-8")
        for conn in [only] if only else list(self.peers):
            if conn is skip:
                continue
            try:
                conn.sendall(data)
            except OSError:
                self.peers.pop(conn, None)

    def receive(self):
        """Alle neuen Nachrichten als Liste von (Verbindung, Nachricht)."""
        messages = []
        while not self.inbox.empty():
            conn, msg = self.inbox.get()
            if self.is_host and msg["t"] != "join":   # an die anderen weiterleiten
                if msg["t"] == "move":
                    msg["id"] = self.peers.get(conn, msg.get("id"))
                self.send(msg, skip=conn)
            messages.append((conn, msg))
        return messages