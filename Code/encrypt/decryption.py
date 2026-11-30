# Decryption logic

import struct

# Constants
DELTA = 0x9E3779B9
MASK = 0xFFFFFFFF # & MASK discards overflow bits

def decrypt_round(L, R, k0, k1, k2, k3, sum):
    # Bitwise logic for one round of TEA decryption
    R = (R - (((L << 4) + k2) ^ (L + sum) ^ ((L >> 5) + k3))) & MASK
    L = (L - (((R << 4) + k0) ^ (R + sum) ^ ((R >> 5) + k1))) & MASK

    # Update sum and drop any overflow bits
    sum = (sum - DELTA) & MASK

    return L, R, sum

def decrypt_block(block, key):
    L, R = struct.unpack(">2I", block)
    k0, k1, k2, k3 = struct.unpack(">4I", key)

    sum = (DELTA * 32) & MASK
    for _ in range(32):
        L, R, sum = decrypt_round(L, R, k0, k1, k2, k3, sum)
    return struct.pack(">2I", L, R)