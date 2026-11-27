from chain import Chain

chain = Chain(20, {"Alice": 100, "Bob": 0})

print("Befehle: senden, saldo, ende. Anderer Text wird in einem Block gespeichert.")
while True:
    data = input("Eingabe: ")
    command = data.strip().lower()
    if command == "ende":
        break
    if command == "saldo":
        for name, balance in chain.get_balances().items():
            print(f"{name}: {balance} Coins")
        continue

    if command == "senden":
        sender = input("Von: ").strip()
        recipient = input("An: ").strip()
        try:
            amount = int(input("Betrag in ganzen Coins: "))
        except ValueError:
            print("Bitte eine ganze Zahl eingeben.")
            continue
        try:
            chain.transfer(sender, recipient, amount)
        except ValueError as error:
            print(error)
            continue
    else:
        chain.add_to_pool(data)

    if chain.mine():
        print(chain.blocks[-1])
