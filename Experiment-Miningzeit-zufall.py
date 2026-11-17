
import time
import csv
import hashlib
from block import Block
import random

difficulties = [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20]
repetitions = 1000

previous_hash = hashlib.sha256(b"")

with open("results.csv", "w", newline="") as file:

    writer = csv.writer(file)

    writer.writerow([
        "difficulty",
        "repetition",
        "time_seconds",
        "nonce"
    ])
    wholestart = time.perf_counter()
    for difficulty in difficulties:

        print(f"\nTeste Difficulty {difficulty}")

        for i in range(repetitions):

            block = Block(f"Experiment_{i}", previous_hash)

            start = time.perf_counter()

            attempts = 0
            block.header.difficulty = difficulty
            target = 2 ** (256 - difficulty)
            while True:
                block.header.nonce = random.getrandbits(64)
                digest = block.hash.hexdigest()
                attempts += 1
                if int(digest, 16) < target:
                    block._mined_hash = digest
                    break

            end = time.perf_counter()

            mining_time = end - start
            nonce = block.nonce

            previous_hash = block.hash.copy()

            writer.writerow([
                difficulty,
                i + 1,
                mining_time,
                nonce,
                attempts
            ])

            print(
                f"Versuch {i + 1} "
                f"Zeit: {mining_time:.6f} "
                f"Nonce: {nonce}"
            )
wholeend = time.perf_counter()
wholeminig_time = wholeend - wholestart
print(wholeminig_time)
print("\nExperiment abgeschlossen!")
print("Ergebnisse wurden in results.csv gespeichert.")
