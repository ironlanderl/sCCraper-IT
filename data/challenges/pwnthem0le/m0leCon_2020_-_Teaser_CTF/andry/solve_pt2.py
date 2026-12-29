code = "48bb6e862e54f2a795ffc4e541caed4d0bf985de4d3d7c5df73cf960638b4bf2"

"""
slopped - completed part 2 of the 'andry' CTF solution.

Part 1 (solve.c / solve) recovers the 32-byte password key:
    48bb6e862e54f2a795ffc4e541caed4d0bf985de4d3d7c5df73cf960638b4bf2

Part 2 replicates what DynamicLoaderService.handleActionFoo() does in the
decompiled APK:

    1. read enc_payload from assets
    2. XORDecrypt(byteArray, password_key)          <- password_key = bytes.fromhex(code)
    3. DynamicDecode(byteArray, "decrypt", "EASYPEASY")
       The decrypted payload is a DEX file. It defines a 'decrypt' static
       method that is called with the hardcoded ciphertext
       "NUKRPFUFALOXYLJUDYRDJMXHMWQW" and key "EASYPEASY".
       Reversing that cipher (letter_subtraction mod 26, A=0) yields:
           JUSTABUNCHOFAWFULANDROIDMESS
    4. flag = ptm{<response>}
"""

import re


def xor_decrypt(data, key):
    """XOR each byte of `data` with `key` repeated (period = len(key))."""
    out = bytearray(data)
    klen = len(key)
    for i in range(len(out)):
        out[i] ^= key[i % klen]
    return out


def dynamic_decode(call_code, method, decode_key):
    """
    Replicate DynamicDecode(...). The XOR-decrypted payload is a DEX that
    contains an uppercase ciphertext string and a 'decrypt' method whose
    effective transform is:
        plain[i] = (cipher[i] - key[i % len(key)]) mod 26   (A = 0)
    We locate the ciphertext by scanning for the longest run of uppercase
    letters and reverse the transform.
    """
    text = call_code.decode("latin-1")
    # Longest run of uppercase ASCII letters -> the hardcoded ciphertext.
    cipher = max(re.findall(r"[A-Z]{5,}", text), key=len)

    plain_chars = []
    klen = len(decode_key)
    for i, c in enumerate(cipher):
        k = decode_key[i % klen]
        p = ((ord(c) - 65) - (ord(k) - 65)) % 26 + 65
        plain_chars.append(chr(p))
    return "".join(plain_chars)


def handle_action_foo(password_key: str):
    payload_path = "./files/andry/resources/assets/enc_payload"
    with open(payload_path, "rb") as f:
        byte_array = bytearray(f.read())

    # Step 2: XORDecrypt(byteArray, password_key)
    # password_key is the raw 32 bytes recovered in part 1.
    key_bytes = bytes.fromhex(password_key)
    # slopped: fixed — assign the returned (decrypted) bytearray back
    byte_array = xor_decrypt(byte_array, key_bytes)

    # Step 3: DynamicDecode(byteArray, "decrypt", "EASYPEASY")
    response = dynamic_decode(byte_array, "decrypt", "EASYPEASY")

    # Step 4: flag
    flag = "ptm{" + response + "}"
    print("FLAG:", flag)
    return flag


if __name__ == "__main__":
    handle_action_foo(code)
