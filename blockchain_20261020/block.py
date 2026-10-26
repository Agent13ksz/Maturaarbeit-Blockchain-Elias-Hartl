import hashlib
import json
from time import time


def _serialize(value):
    """Erzeugt eine reproduzierbare Darstellung für Hash-Berechnungen."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)


def _sha256(value):
    return hashlib.sha256(value).hexdigest()


class BlockBody:
    def __init__(self, data):
        # Eine bisherige einzelne Eingabe bleibt kompatibel; Listen sind mehrere Transaktionen.
        self.transactions = list(data) if isinstance(data, (list, tuple)) else [data]

    @property
    def merkle_root(self):
        """Berechnet die Merkle Root aus den Transaktionen im Body."""
        if not self.transactions:
            return _sha256(b"")

        level = [_sha256(_serialize(tx).encode("utf-8")) for tx in self.transactions]
        while len(level) > 1:
            if len(level) % 2 == 1:
                level.append(level[-1])
            level = [
                _sha256((level[i] + level[i + 1]).encode("utf-8"))
                for i in range(0, len(level), 2)
            ]
        return level[0]


class BlockHeader:
    def __init__(self, previous_hash, merkle_root, timestamp=None, nonce=0, 
                 difficulty=0, version=1):
        # Unterstützt sowohl Hash-Objekte als auch bereits berechnete Hash-Strings.
        if hasattr(previous_hash, "hexdigest"):
            previous_hash = previous_hash.hexdigest()

        self.previous_hash = str(previous_hash)
        self.timestamp = time() if timestamp is None else timestamp
        self.nonce = nonce
        self.difficulty = difficulty
        self.merkle_root = merkle_root
        self.version = version

    def serialize(self):
        """Nur Header-Felder werden serialisiert und damit gehasht."""
        header = {
            "previous_hash": self.previous_hash,
            "timestamp": self.timestamp,
            "nonce": self.nonce,
            "difficulty": self.difficulty,
            "merkle_root": self.merkle_root,
            "version": self.version,
        }
        return _serialize(header).encode("utf-8")


class Block:
    def __init__(self, data, previous_hash):
        self.body = BlockBody(data)
        self.header = BlockHeader(previous_hash, self.body.merkle_root)
        self._mined_hash = None

    @property
    def hash(self):
        # Der Block-Hash ist ausschließlich der Hash des Headers, nicht des gesamten Blocks.
        return hashlib.sha256(self.header.serialize())

    @property
    def previous_hash(self):
        return self.header.previous_hash

    @property
    def nonce(self):
        return self.header.nonce

    @property
    def timestamp(self):
        return self.header.timestamp

    @property
    def data(self):
        # Kompatibilität mit dem bisherigen Code: einzelne Daten bleiben einzelne Werte.
        if len(self.body.transactions) == 1:
            return self.body.transactions[0]
        return self.body.transactions

    @data.setter
    def data(self, value):
        self.body = BlockBody(value)
        self.header.merkle_root = self.body.merkle_root

    def mine(self, difficulty):
        if not 0 <= difficulty <= 255:
            raise ValueError("difficulty muss zwischen 0 und 255 liegen")

        self.header.difficulty = difficulty
        self.header.nonce = 0
        self._mined_hash = None
        target = 2 ** (256 - difficulty)

        while True:
            digest = self.hash.hexdigest()
            if int(digest, 16) < target:
                self._mined_hash = digest
                return
            self.header.nonce += 1

    def __str__(self):
        return (
            f"BlockHeader(previous_hash={self.header.previous_hash}), \n"
            f"timestamp={self.header.timestamp}, \nnonce={self.header.nonce}, \n"
            f"difficulty={self.header.difficulty},\n merkle_root={self.header.merkle_root}, \n"
            f"hash={self.hash.hexdigest()}) \n"
            f"BlockBody(transactions={self.body.transactions})"
        )
