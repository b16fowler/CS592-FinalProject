# Encryption logic

import struct

# Constants
DELTA = 0x9E3779B9 # TEA delta constant for TEA rounds
MASK = 0xFFFFFFFF # & MASK discards overflow bits

def encrypt_round(L, R, k0, k1, k2, k3, sum):
    # Bitwise logic for one round of TEA encryption
    # Update sum and drop any overflow bits
    sum = (sum + DELTA) & MASK

    L = (L + (((R << 4) + k0) ^ (R + sum) ^ ((R >> 5) + k1))) & MASK
    R = (R + (((L << 4) + k2) ^ (L + sum) ^ ((L >> 5) + k3))) & MASK

    return L, R, sum

def encrypt_block(block, key):
    L, R = struct.unpack(">2I", block)
    k0, k1, k2, k3 = struct.unpack(">4I", key)
    sum = 0

    # 32 TEA rounds
    for _ in range(32):        
        L, R, sum = encrypt_round(L, R, k0, k1, k2, k3, sum)

    return struct.pack(">2I", L, R)