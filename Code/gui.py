# GUI logic

from nicegui import ui
import sympy as sp
from sympy import *
import random as rng
from encrypt import encryption
from encrypt import decryption
import read_file

# Establish 'x' as variable for sympy
x = symbols("x")

# gui function takes data input from .txt file
def gui(data):
    # called when generate button is clicked
    def handle_generate():
        # Check that threshold is not more than keys being generated
        if int(k_input.value) > int(n_input.value):
            with ui.dialog() as dialog, ui.card(align_items='center'):
                ui.label("Threshold must be less than or equal to number of keys")
                ui.button("Okay", on_click=dialog.close)
            dialog.open()
        else:
            # Display generated shares and true_secret in markdown
            encrypted_blocks, shares, true_secret = display_shares()

            # Number input boxes to enter share info to reconstruct secret
            share_inputs(encrypted_blocks, shares, true_secret)

    # display_shares takes input n and k from user to then generate secret and shares then displays them in gui
    def display_shares():
        polynomial, shares = generate_polynomial(int(n_input.value), int(k_input.value))
        
        # Show secret in markdown
        true_secret = polynomial.coeff(x, 0)
        secret_bytes = int(polynomial.coeff(x, 0)).to_bytes(16, byteorder="big")

        ui.markdown(content=f"**Secret**\n\n{true_secret}")

        # Show shares in markdown
        for i in range(len(shares)):
            share = f"**Share #{i + 1}**\n\n({shares[i][0]}, {shares[i][1]})"
            ui.markdown(content=share)

        # Encrypt all blocks from file
        encrypted_blocks = []
        for block in data:
            encrypted_blocks.append(encryption.encrypt_block(block, secret_bytes))

        # Construct encrypted_blocks as text for ui display
        encryption_md_temp = ["##### Hexidecimal of each encrypted block of file:\n"]
        for block in encrypted_blocks:
            encryption_md_temp.append(block.hex())
        # Set encryption markdown card content, then display
        encryption_md.set_content("\n\n".join(encryption_md_temp))
        encryption_card.set_visibility(True)

        return encrypted_blocks, shares, true_secret

    # n is number of shares being generated, k is key threshold
    def generate_polynomial(n, k):

        # Generate 128 bit random secret
        s_binary = f"{rng.getrandbits(128):0{128}b}"
        s = int(s_binary, 2)

        # Generate random secret and k - 1 integers to create polynomial
        polynomial = simplify(s)
        # Starting at 1 because it makes exponents easier
        for i in range(1, k):
            # TODO: Change coefficient rng range ?
            # Generate random number r as coefficient
            r = rng.randint(85, 200)
            # Append to polynomial
            polynomial += simplify(r * x**(i))

        # Calculate n shares
        shares = []
        # Starting at 1 again because it makes exponents easier
        for i in range(1, n + 1):
            # Substitute 'x' variable for 'i' value
            y = polynomial.subs(x, i)
            # Append to shares list
            shares.append((i, y))

        return polynomial, shares


    # Called when 'Submit' button is clicked after user has entered information of k-shares
    def handle_reconstruct(encrypted_blocks, true_secret):
        # Keep all inputs in list of tuples
        inputs = []
        for i in range(len(x_inputs)):
            inputs.append((x_inputs[i].value, y_inputs[i].value))

        # Reconstruct Lagrange polynomials
        """This nested for loop logic was borrowed from ai"""
        secret = 0
        for i, (xi, yi) in enumerate(inputs):
            numerator = sp.Rational(1)
            denominator = sp.Rational(1)
            for j, (xj, yj) in enumerate(inputs):
                if i != j:
                    numerator *= -xj
                    denominator *= (xi - xj)
            lagrange = numerator / denominator
            secret += yi * lagrange
        
        found_secret = sp.simplify(secret)

        # Check that found_secret is correct
        if found_secret == true_secret:
            ui.markdown(content="###Secret successfully reconstructed")
            ui.markdown(content=str(found_secret))

            ui.button(text="Decrypt with secret", on_click=lambda: handle_decrypt(encrypted_blocks, found_secret))
        # Incorrect share(s)
        else:
            with ui.dialog() as dialog, ui.card(align_items='center'):
                ui.label("One or more shares are not correct. Secret not recovered")
                ui.button("Try again", on_click=dialog.close)
            dialog.open()

    # Use reconstructed secret to decrypt and display file data
    def handle_decrypt(encrypted_blocks, found_secret):
        # Convert int found_secret to bytes
        found_secret = int(found_secret).to_bytes(16, byteorder="big")

        # Decrypt each block
        decrypted_blocks = []
        for block in encrypted_blocks:
            decrypted_blocks.append(decryption.decrypt_block(block, found_secret))

        # Join, unpad, decode
        joined_decrypted = b"".join(decrypted_blocks)
        unpad_decrypted = read_file.unpad(joined_decrypted)
        decrypted = unpad_decrypted.decode("utf-8")

        ui.markdown(content=decrypted)

    # ui for entering share info to reconstruct secret
    x_inputs = {}
    y_inputs = {}
    def share_inputs(encrypted_blocks, shares, true_secret):
        with decryption_card:
            # Create entry box for each share, k
            for i in range(int(k_input.value)):
                ui.markdown(f"Share #{i + 1}:")
                with ui.splitter() as splitter:
                    with splitter.before:
                        x_inputs[i] = ui.number(label=f"x value", value=shares[i][0], min=0)
                    with splitter.after:
                        y_inputs[i] = ui.number(label=f"y value", value=shares[i][1], min=0).style("width: 300px")
            ui.button(text="Submit", on_click=lambda: handle_reconstruct(encrypted_blocks, true_secret))
            decryption_card.set_visibility(True)

    # Heading
    ui.label("Shamir Secret Sharing Key Generator")

    """Skeleton gui, three cards to display: Generation, encryption, and decryption"""
    with ui.row().classes("w-full"):
        # Generation card
        with ui.card():
            # Reconstruct data from file for display
            ui.markdown(content="### Polynomial Generation")
            # Join blocks, then unpad
            joined_data = b"".join(data)
            unpad_data = read_file.unpad(joined_data)
            text = unpad_data.decode("utf-8")
            ui.markdown(content=text)
        
            # Input boxes for n and k
            with ui.splitter() as splitter:
                with splitter.before:
                    n_input = ui.number(label="Keys to generate:", value="5", min=1)
                with splitter.after:
                    k_input = ui.number(label="Threshold:", value="3", min=1)
            ui.button(text="Generate", on_click=handle_generate)

        # Encryption card
        with ui.card() as encryption_card:
            ui.markdown(content="### File Encryption")
            encryption_md = ui.markdown(content="")
        encryption_card.set_visibility(False)

        # Decryption card
        with ui.card().style("width: 45%") as decryption_card:
            ui.markdown(content="### File Decryption")
            decryption_md = ui.markdown(content="")
        decryption_card.set_visibility(False)

    # Run
    ui.run(dark=True)