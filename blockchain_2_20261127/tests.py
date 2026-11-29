from chain import Chain

chain = Chain(8)
for i in range(1, 51):
    chain.add_to_pool(f"Block {i}")
    if not chain.mine():
        print(f"Mining failed: block {i}")
        break

print("Original chain:", chain.validate_chain())

# Test 3(nachträglich veränderter Block wird erkannt)
chain.blocks[1].header.timestamp += 1
print("After change:", chain.validate_chain())

# Test 4(veränderter Block und alle folgenden Blöcke neu gemint: Die Kette gilt wieder als gültig)
for i in range(1, len(chain.blocks)):
    block = chain.blocks[i]
    block.header.previous_hash = chain.blocks[i - 1].hash.hexdigest()
    block.mine(chain.difficulty)

print("After mining again:", chain.validate_chain())
