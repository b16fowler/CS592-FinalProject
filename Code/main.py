#####################################################
## Brett Fowler                                    ##
## Final Project- CS 592                           ##
## Shamir's Secret Sharing Generator               ##
#####################################################

import encryption
import decryption
import read_file
import gui as gui

def main():
    """
    # TESTING
    key = b"0123456789ABCDEF"

    encrypted_blocks = []
    for block in data_blocks:
        encrypted_blocks.append(encryption.encrypt_block(block, key))
    print(encrypted_blocks)

    decrypted_blocks = []
    for block in encrypted_blocks:
        decrypted_blocks.append(decryption.decrypt_block(block, key))

    print("Original block:   ", block)
    print("Encrypted block:  ", encrypted_block.hex())
    print("Decrypted block:  ", decrypted_block)
    print("Match:            ", block == decrypted_block)
    """

    # Read in file on program startup from specified path
    data = read_file.read_in_file("Files/file.txt")

    # Start GUI
    gui.gui()

main()