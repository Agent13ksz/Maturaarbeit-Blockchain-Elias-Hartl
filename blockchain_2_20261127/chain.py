import hashlib
from block import Block, BlockBody


class Chain:
    def __init__(self, difficulty, initial_balances=None):
        self.difficulty = difficulty
        self.blocks = []
        self.pool = []
        self.create_origin_block(initial_balances) 
        
    def create_origin_block(self, initial_balances=None):
        h = hashlib.sha256(b"")
        data = "Origin"

        if initial_balances is not None:
            if not isinstance(initial_balances, dict):
                raise ValueError("Ungültige Anfangsguthaben.")
            for account, balance in initial_balances.items():
                if not isinstance(account, str) or not account.strip():
                    raise ValueError("Ungültiger Kontoname.")
                if type(balance) is not int or balance < 0:
                    raise ValueError("Ungültiges Anfangsguthaben.")

        if initial_balances:
            data = {"accounts": dict(initial_balances)}

        origin = Block(data, h)
        origin.mine(self.difficulty)
        self.blocks.append(origin)

    def get_balances(self):
        balances = self._starting_balances()

        for block in self.blocks[1:]:
            self._apply_transactions(balances, block.body.transactions)

        return balances

    def transfer(self, sender, recipient, amount):
        self.add_to_pool({
            "type": "transfer",
            "sender": sender,
            "recipient": recipient,
            "amount": amount
        })

    @staticmethod
    def _apply_transactions(balances, transactions):
        for tx in transactions:
            if not isinstance(tx, dict) or tx.get("type") != "transfer":
                continue

            sender = tx.get("sender")
            recipient = tx.get("recipient")
            amount = tx.get("amount")


            if type(amount) is not int or amount <= 0:
                raise ValueError("Ungültiger Transaktionsbetrag.")

            if not isinstance(sender, str) or not sender.strip():
                raise ValueError("Ungültiger Sender.")

            if sender not in balances:
                raise ValueError("Senderkonto existiert nicht.")

            if not isinstance(recipient, str) or not recipient.strip():
                raise ValueError("Ungültiger Empfänger.")

            if balances.get(sender, 0) < amount:
                raise ValueError(f"Zu wenig Guthaben auf dem Konto von {sender}.")

            balances[sender] -= amount
            balances[recipient] = balances.get(recipient, 0) + amount

    def add_to_pool(self, block):
    
        balances = self.get_balances()
        for pending in self.pool:
            self._apply_transactions(balances, BlockBody(pending).transactions)

        self._apply_transactions(balances, BlockBody(block).transactions)
        self.pool.extend(BlockBody(block).transactions)


    def add_to_chain(self, block):
        if block.previous_hash != self.blocks[-1].hash.hexdigest():
            print("Block abgelehnt: Ungültiger Previous Hash.")
            return False

        if not self.proof_of_work(block):
            print("Block abgelehnt: Ungültiger Proof of Work, Schwierigkeitsgrad oder Merkle Root.")
            return False

        try:
            self._apply_transactions(self.get_balances(), block.body.transactions)
        except ValueError as error:
            print(f"Block abgelehnt: {error}")
            return False

        self.blocks.append(block)
        return True

    def _starting_balances(self):
        genesis = self.blocks[0]
        data = genesis.body.transactions[0]

        if isinstance(data, dict):
            return dict(data.get("accounts", {}))

        return {}

    def mine(self):
        if not self.pool:
            return False

        block = Block(list(self.pool), self.blocks[-1].hash)
        block.mine(self.difficulty)

        if self.add_to_chain(block):
            self.pool.clear()
            return True

        return False

    def proof_of_work(self, block):
        if block.header.merkle_root != block.body.merkle_root:
            return False

        if block.header.difficulty != self.difficulty:
            return False

        difficulty = block.header.difficulty
        target = 2 ** (256 - difficulty)
        return int(block.hash.hexdigest(), 16) < target

    def validate_chain(self):
        if not self.blocks:
            return False

        genesis = self.blocks[0]
        if genesis.previous_hash != hashlib.sha256(b"").hexdigest():
            return False

        if len(genesis.body.transactions) != 1:
            return False

        data = genesis.body.transactions[0]
        if isinstance(data, dict):
            accounts = data.get("accounts")
            if not isinstance(accounts, dict):
                return False
            for account, balance in accounts.items():
                if not isinstance(account, str) or not account.strip():
                    return False
                if type(balance) is not int or balance < 0:
                    return False
        elif data != "Origin":
            return False

        balances = self._starting_balances()

        for i, block in enumerate(self.blocks):
            if not self.proof_of_work(block):
                return False

            if i == 0:
                continue

            if block.previous_hash != self.blocks[i - 1].hash.hexdigest():
                return False

            try:
                self._apply_transactions(balances, block.body.transactions)
            except ValueError:
                return False

        return True
