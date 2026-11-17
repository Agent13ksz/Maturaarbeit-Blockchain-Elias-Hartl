import hashlib
from block import Block


class Chain:
    def __init__(self, difficulty):
        self.difficulty = difficulty
        self.blocks = []
        self.pool = []
        self.create_origin_block()

    def _valid_block(self, block, expected_previous_hash):
        """Prüft Header-Hash, Merkle Root, Proof of Work und Vorgänger-Verknüpfung."""
        digest = block.hash.hexdigest()
        difficulty = block.header.difficulty

        if not 0 <= difficulty <= 255:
            return False
        if block.body.merkle_root != block.header.merkle_root:
            return False
        # Erkennt nachträgliche Änderungen am Header seit dem Mining.
        if block._mined_hash != digest:
            return False
        if int(digest, 16) >= 2 ** (256 - difficulty):
            return False
        if block.previous_hash != expected_previous_hash:
            return False
        return True

    def proof_of_work(self, block):
        if not self.blocks:
            return False
        return self._valid_block(block, self.blocks[-1].hash.hexdigest())

    def validate_chain(self):
        """Prüft die gesamte Blockchain von Genesis-Block bis zum letzten Block."""
        if not self.blocks:
            return False

        # Der Genesis-Block verwendet wie bisher den Hash eines leeren Strings als Vorgänger.
        expected_previous_hash = hashlib.sha256(b"").hexdigest()
        for index, block in enumerate(self.blocks):
            if not self._valid_block(block, expected_previous_hash):
                return False
            expected_previous_hash = block.hash.hexdigest()
        return True

    def add_to_chain(self, block):
        if self.proof_of_work(block):
            self.blocks.append(block)
            return True
        return False

    def add_to_pool(self, block):
        self.pool.append(block)

    def create_origin_block(self):
        h = hashlib.sha256(b"")
        origin = Block("Origin", h)
        origin.mine(self.difficulty)
        self.blocks.append(origin)

    def mine(self):
        if len(self.pool) > 0:
            data = self.pool.pop()
            block = Block(data, self.blocks[-1].hash)
            block.mine(self.difficulty)
            self.add_to_chain(block)
