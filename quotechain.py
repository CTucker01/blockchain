#ctucke24
#
#This project takes a quote encased in ~, a difficulty parameter, and previous 32 byte hex hash, and creates a new quotechain block
import hashlib
import time


def int_to_big_endian(n: int) -> bytes:
    if n == 0:
        return b"\x00"
    length = (n.bit_length() + 7) // 8
    return n.to_bytes(length, "big")


def has_leading_zero_bits(hash_bytes: bytes, difficulty_bits: int) -> bool:
    full_zero_bytes, remaining_bits = divmod(difficulty_bits, 8)

    if hash_bytes[:full_zero_bytes] != b"\x00" * full_zero_bytes:
        return False

    if remaining_bits == 0:
        return True

    next_byte = hash_bytes[full_zero_bytes]
    mask = 0xFF & (0xFF << (8 - remaining_bits))

    return (next_byte & mask) == 0


#mines a single block when provided quote, difficulty, and previous hash
def mine_block(prev_hash_hex: str, difficulty_bits: int, quote: str) -> None:
    prev_block_hash_bytes = bytes.fromhex(prev_hash_hex)
    quote_bytes = quote.encode("ascii")
   
    nonce = 0
    start_time = time.time()

    print("Mining... :)")

    while True:
        nonce_bytes = int_to_big_endian(nonce)

        #H(block) = SHA-256(H(previous_block) || nonce || quote )
        data = prev_block_hash_bytes + nonce_bytes + quote_bytes
        block_hash_bytes = hashlib.sha256(data).digest()

        if has_leading_zero_bits(block_hash_bytes, difficulty_bits):
            elapsed = time.time() - start_time
            print("Block Found!")
            print(f"Nonce (decimal): {nonce}")
            print(f"Nonce (hex):     {nonce_bytes.hex()}")
            print(f"Block hash:      {block_hash_bytes.hex()}")
            print(f"Time taken:      {elapsed:.3f} seconds")
            print()
            break

        nonce += 1


#Main that allows for reading from standard input via a loop so you can do as many blocks as you want 
def main():
    print("Format: ~quote goes here~ difficulty_parameter genesis_block_hash")
    print("Example: ~Some quote here~ 24 4aaf8cf4212b93ee26369b551fa09fca0b230e40dc86704c3c8c0f21eadb815f")
    print("Type 'quit' to exit.\n")

    while True:
        try:
            line = input("> ").strip()
        except EOFError:
            print("\nEOF received, exiting.")
            break

        if line.lower() == "quit":
            print("Exiting.")
            break

        if not line:
            continue  

        #find quote between ~ ... ~
        first_tilde = line.find("~")
        if first_tilde == -1:
            print("Error: could not find opening '~' for quote.")
            continue

        second_tilde = line.find("~", first_tilde + 1)
        if second_tilde == -1:
            print("Error: could not find closing '~' for quote.")
            continue

        quote = line[first_tilde + 1: second_tilde]
        rest = line[second_tilde + 1:].strip()

        #error checking
        if not rest:
            print("Error: after the quote, expected 'difficulty_parameter genesis_block_hash'.")
            continue

        parts = rest.split()
        if len(parts) != 2:
            print("Error: expected exactly two values after the quote: 'difficulty_parameter genesis_block_hash'.")
            continue

        diff_str, prev_hash_hex = parts
        difficulty = int(diff_str)

        mine_block(prev_hash_hex, difficulty, quote)

main()