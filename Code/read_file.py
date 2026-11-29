# Read in file and prepare for TEA encryption

# Pads bytes so all are 8 bits
def pad(data, block_size = 8):
    # Number of padding bytes needed
    padding_length = block_size - (len(data) % block_size)
    # Constructs actual padding bytes
    padding = bytes([padding_length] * padding_length)

    return data + padding

def unpad(data, block_size=8):
    padding_length = data[-1]

    if padding_length < 1 or padding_length > block_size:
        raise ValueError("Invalid padding found")

    if data[-padding_length:] != bytes([padding_length]) * padding_length:
        raise ValueError("Invalid padding found")

    return data[:-padding_length]

# Splits file into blocks for TEA encryption
def prepare_file(data, block_size = 8):
    # Pad file data
    data = pad(data, block_size)

    # Split data from file into list of blocks
    blocks = []
    for i in range(0, len(data), block_size):
        blocks.append(data[i:i + block_size])

    return blocks

def read_in_file(path):
    # Read in file
    with open(path, "rb") as file:
        data = file.read()

    # Split data from file into blocks
    data_blocks = prepare_file(data)

    return data_blocks