<<<<<<< HEAD
#!/usr/bin/env python3

"""
Read a PDP-8 RIM loader file and output loaded memory words as:

    AAAA:WWWW,AAAA:WWWW,...

where:
    AAAA = memory address in octal
    WWWW = PDP-8 word in octal
"""

import sys

MEM_SIZE = 4096


def load_rim(filename):

    memory = {}

    with open(filename, "rb") as f:
        raw = f.read()

    current_addr = None
    i = 0

    while i < len(raw):

        #
        # Skip leader/trailer bytes (high bit set)
        #
        while i < len(raw) and (raw[i] & 0x80):
            i += 1

        if i + 1 >= len(raw):
            break

        #
        # Assemble PDP-8 12-bit word from two 6-bit bytes
        #
        address_bit = (raw[i] & 0b01000000) 
        high_6bit = raw[i] & 0b00111111 
        low_6bit = raw[i + 1] & 0b00111111
        word = ((address_bit | high_6bit) << 6) | low_6bit
#        print(f"raw[{i}] = {raw[i]:08b}",f"raw[{i+1}] = {raw[i+1]:08b}",f"word = {word:012b}")
#        print(f"raw[{i}] = {raw[i]:04o}",f"raw[{i+1}] = {raw[i+1]:04o}",f"word = {word:06o}")
                
        i += 2

        #
        # Address records have bit 12 set (010000 octal)
        #
        if word & 0o10000:
            current_addr = word & 0o7777
            continue

        #
        # Data word
        #
        if current_addr is not None:
            memory[current_addr] = word & 0o7777
            current_addr = (current_addr + 1) & 0o7777

    return memory


def main():

    if len(sys.argv) > 1:
        filename = sys.argv[1]
    else:
        filename = (
            r"D:\data\pdp-8\InterceptJr_Sampler\macro8x\ODT-F_VERSION_3_ROM.rim"
        )

    memory = load_rim(filename)

    output = []

    for addr in sorted(memory.keys()):
        print(f"{addr:04o}:{memory[addr]:04o}")
#        output.append(f"{addr:04o}:{memory[addr]:04o}")

#    print(",".join(output))


if __name__ == "__main__":
=======
#!/usr/bin/env python3

"""
Read a PDP-8 RIM loader file and output loaded memory words as:

    AAAA:WWWW,AAAA:WWWW,...

where:
    AAAA = memory address in octal
    WWWW = PDP-8 word in octal
"""

import sys

MEM_SIZE = 4096


def load_rim(filename):

    memory = {}

    with open(filename, "rb") as f:
        raw = f.read()

    current_addr = None
    i = 0

    while i < len(raw):

        #
        # Skip leader/trailer bytes (high bit set)
        #
        while i < len(raw) and (raw[i] & 0x80):
            i += 1

        if i + 1 >= len(raw):
            break

        #
        # Assemble PDP-8 12-bit word from two 6-bit bytes
        #
        address_bit = (raw[i] & 0b01000000) 
        high_6bit = raw[i] & 0b00111111 
        low_6bit = raw[i + 1] & 0b00111111
        word = ((address_bit | high_6bit) << 6) | low_6bit
#        print(f"raw[{i}] = {raw[i]:08b}",f"raw[{i+1}] = {raw[i+1]:08b}",f"word = {word:012b}")
#        print(f"raw[{i}] = {raw[i]:04o}",f"raw[{i+1}] = {raw[i+1]:04o}",f"word = {word:06o}")
                
        i += 2

        #
        # Address records have bit 12 set (010000 octal)
        #
        if word & 0o10000:
            current_addr = word & 0o7777
            continue

        #
        # Data word
        #
        if current_addr is not None:
            memory[current_addr] = word & 0o7777
            current_addr = (current_addr + 1) & 0o7777

    return memory


def main():

    if len(sys.argv) > 1:
        filename = sys.argv[1]
    else:
        filename = (
            r"D:\data\pdp-8\InterceptJr_Sampler\macro8x\ODT-F_VERSION_3_ROM.rim"
        )

    memory = load_rim(filename)

    output = []

    for addr in sorted(memory.keys()):
        print(f"{addr:04o}:{memory[addr]:04o}")
#        output.append(f"{addr:04o}:{memory[addr]:04o}")

#    print(",".join(output))


if __name__ == "__main__":
>>>>>>> 439d3f4f93d93196fed56186b227f8a1f6b72e0a
    main()