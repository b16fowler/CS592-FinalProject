#####################################################
## Brett Fowler                                    ##
## Final Project- CS 592                           ##
## Shamir's Secret Sharing Generator               ##
#####################################################

import read_file
import gui as gui
from encrypt import encryption
from encrypt import decryption


def main():
    # Read in file data on program startup from specified path
    data = read_file.read_in_file("files\\file.txt")

    """
    decrypted_blocks = []
    for block in encrypted_blocks:
        decrypted_blocks.append(decryption.decrypt_block(block, key))
    """
        
    # Start GUI
    gui.gui(data)


main()