#!/usr/bin/env python3
"""
Intersil Sampler simulator (IM6100 single-chip PDP-8 CPU).

Memory map (4096 x 12-bit words, single field):
    0000-5777  RAM  (3072 words, cleared to zero at start-up)
    6000-7777  ROM  (1024 words, loaded from rim_2_octal.txt, write protected)

ROM file format: one word per line, "AAAA:DDDD" (both octal).

Terminal IOTs (IM6402 UART on the Sampler):
    6340  RUART   read received character into AC bits 4-11
    6341  WUART   transmit AC bits 4-11 (AC is not cleared)
    6342  SKPDR   skip next instruction if a character has been received
    6343  SKPTBR  skip next instruction if the transmitter is ready
    6345  WCRA    write control register A   (ignored)
    6355  WCRB    write control register B   (ignored)

The IM6100 starts executing at 7777 after reset; the ROM there holds
JMP I 7776 -> 6000 (ODT-F).

Press Ctrl-E to leave the simulator.
"""

import argparse
import os
import sys
import time
from collections import deque

MASK12 = 0o7777
RAM_SIZE = 0o6000          # 3072 words
MEM_SIZE = 0o10000         # 4096 words
ROM_START = RAM_SIZE
EXIT_CHAR = '\x05'         # Ctrl-E


# --------------------------------------------------------------------------
# Console: non-blocking single-character keyboard input, cross platform
# --------------------------------------------------------------------------
class Console:
    def __init__(self):
        self.queue = deque()
        self.quit_requested = False
        if os.name == 'nt':
            import msvcrt
            self._msvcrt = msvcrt
            self._poll = self._poll_windows
        else:
            import termios
            import tty
            import select
            self._select = select
            self._termios = termios
            self._fd = sys.stdin.fileno()
            self._saved = termios.tcgetattr(self._fd)
            tty.setraw(self._fd)
            self._poll = self._poll_posix

    def close(self):
        if os.name != 'nt':
            self._termios.tcsetattr(self._fd, self._termios.TCSADRAIN, self._saved)

    def _poll_windows(self):
        m = self._msvcrt
        while m.kbhit():
            ch = m.getwch()
            if ch in ('\x00', '\xe0'):      # function / arrow key prefix
                m.getwch()
                continue
            self._accept(ch)

    def _poll_posix(self):
        while self._select.select([self._fd], [], [], 0)[0]:
            data = os.read(self._fd, 1)
            if not data:
                break
            self._accept(data.decode('latin-1'))

    def _accept(self, ch):
        if ch == EXIT_CHAR:
            self.quit_requested = True
            return
<<<<<<< HEAD
        # Enter already arrives as '\r'; Ctrl-J arrives as '\n' (LF), which
        # ODT-F needs for its "open next location" command, so pass it through.
=======
        if ch == '\n':                    # Enter -> carriage return
            ch = '\r'
>>>>>>> 439d3f4f93d93196fed56186b227f8a1f6b72e0a
        self.queue.append(ord(ch) & 0x7F)

    def char_ready(self):
        if not self.queue:
            self._poll()
        return bool(self.queue)

    def read_char(self):
        if not self.queue:
            self._poll()
        return self.queue.popleft() if self.queue else 0

    @staticmethod
    def write_char(code):
        c = code & 0x7F                    # strip parity / mark bit
        if c == 0:                         # NUL is used as padding
            return
        sys.stdout.write(chr(c))
        sys.stdout.flush()


# --------------------------------------------------------------------------
# IM6100 CPU
# --------------------------------------------------------------------------
class IM6100:
    def __init__(self, console, trace=False):
        self.mem = [0] * MEM_SIZE
        self.console = console
        self.trace = trace
        self.reset()

    def reset(self):
        self.ac = 0
        self.link = 0
        self.mq = 0
        self.pc = 0o7777                   # IM6100 reset vector
        self.ien = False
        self.halted = False
        self.cycles = 0

    # ---- memory ---------------------------------------------------------
    def load_rom(self, path):
        count = 0
        with open(path, 'r') as f:
            for lineno, line in enumerate(f, 1):
                line = line.strip()
                if not line or line.startswith('/') or line.startswith('#'):
                    continue
                try:
                    a, d = line.split(':')
                    addr, data = int(a, 8), int(d, 8)
                except ValueError:
                    raise ValueError(f"{path}:{lineno}: bad line '{line}'")
                if not ROM_START <= addr < MEM_SIZE:
                    raise ValueError(f"{path}:{lineno}: address {addr:04o} outside ROM")
                self.mem[addr] = data & MASK12
                count += 1
        return count

    def read(self, addr):
        return self.mem[addr & MASK12]

    def write(self, addr, value):
        addr &= MASK12
        if addr < ROM_START:               # ROM is write protected
            self.mem[addr] = value & MASK12

    def effective_address(self, ir, pc_of_instr):
        offset = ir & 0o177
        addr = (pc_of_instr & 0o7600) | offset if ir & 0o200 else offset
        if ir & 0o400:                     # indirect
            if 0o10 <= addr <= 0o17:       # auto-index registers
                self.write(addr, self.read(addr) + 1)
            addr = self.read(addr)
        return addr

    # ---- execution ------------------------------------------------------
    def step(self):
        pc = self.pc
        ir = self.read(pc)
        self.pc = (pc + 1) & MASK12
        op = ir >> 9
        self.cycles += 1

        if self.trace:
            sys.stderr.write(f"PC={pc:04o} IR={ir:04o} AC={self.ac:04o} "
                             f"L={self.link} MQ={self.mq:04o}\r\n")

        if op <= 5:
            ea = self.effective_address(ir, pc)
            if op == 0:                    # AND
                self.ac &= self.read(ea)
            elif op == 1:                  # TAD
                s = self.ac + self.read(ea)
                if s > MASK12:
                    self.link ^= 1
                self.ac = s & MASK12
            elif op == 2:                  # ISZ
                v = (self.read(ea) + 1) & MASK12
                self.write(ea, v)
                if v == 0:
                    self.pc = (self.pc + 1) & MASK12
            elif op == 3:                  # DCA
                self.write(ea, self.ac)
                self.ac = 0
            elif op == 4:                  # JMS
                self.write(ea, self.pc)
                self.pc = (ea + 1) & MASK12
            else:                          # JMP
                self.pc = ea
        elif op == 6:
            self.iot(ir)
        else:
            self.operate(ir)

    def operate(self, ir):
        if not ir & 0o400:                 # ---- group 1
            if ir & 0o200: self.ac = 0                       # CLA
            if ir & 0o100: self.link = 0                     # CLL
            if ir & 0o040: self.ac ^= MASK12                 # CMA
            if ir & 0o020: self.link ^= 1                    # CML
            if ir & 0o001:                                   # IAC
                self.ac += 1
                if self.ac > MASK12:
                    self.ac = 0
                    self.link ^= 1
            rot = ir & 0o016
            if rot:
                twice = 2 if ir & 0o002 else 1
                if ir & 0o010:                               # RAR / RTR
                    for _ in range(twice):
                        v = (self.link << 12) | self.ac
                        self.link, self.ac = v & 1, v >> 1
                elif ir & 0o004:                             # RAL / RTL
                    for _ in range(twice):
                        v = (self.ac << 1) | self.link
                        self.link, self.ac = (v >> 12) & 1, v & MASK12
                else:                                        # BSW
                    self.ac = ((self.ac & 0o77) << 6) | (self.ac >> 6)
        elif not ir & 0o001:               # ---- group 2
            skip = False
            if ir & 0o100 and self.ac & 0o4000: skip = True  # SMA / SPA
            if ir & 0o040 and self.ac == 0:     skip = True  # SZA / SNA
            if ir & 0o020 and self.link:        skip = True  # SNL / SZL
            if ir & 0o010:                                   # reverse sense
                skip = not skip
            if skip:
                self.pc = (self.pc + 1) & MASK12
            if ir & 0o200: self.ac = 0                       # CLA
            if ir & 0o004: self.ac |= 0                      # OSR (no switches)
            if ir & 0o002:                                   # HLT
                self.halted = True
        else:                              # ---- group 3 (MQ)
            if ir & 0o200: self.ac = 0                       # CLA
            mqa, mql = ir & 0o100, ir & 0o020
            if mqa and mql:                                  # SWP
                self.ac, self.mq = self.mq, self.ac
            elif mqa:                                        # MQA
                self.ac |= self.mq
            elif mql:                                        # MQL
                self.mq, self.ac = self.ac, 0

    def iot(self, ir):
        skip = lambda: setattr(self, 'pc', (self.pc + 1) & MASK12)
        dev = (ir >> 3) & 0o77

        # ---- Sampler UART ----
        if ir == 0o6340:                   # RUART
            self.ac |= self.console.read_char() | 0o200   # mark parity bit
        elif ir == 0o6341:                 # WUART
            self.console.write_char(self.ac & 0o377)
        elif ir == 0o6342:                 # SKPDR
            if self.console.char_ready():
                skip()
            else:
                time.sleep(0.0005)         # don't spin the host CPU at 100%
        elif ir == 0o6343:                 # SKPTBR - transmitter always ready
            skip()
        elif ir in (0o6345, 0o6355):       # WCRA / WCRB - ignored
            pass

        # ---- CPU internal IOTs (device 00) ----
        elif dev == 0:
            f = ir & 7
            if f == 0:                     # SKON
                if self.ien: skip()
                self.ien = False
            elif f == 1: self.ien = True   # ION
            elif f == 2: self.ien = False  # IOF
            elif f == 4:                   # GTF
                self.ac = (self.link << 11) | (0o200 if self.ien else 0)
            elif f == 5:                   # RTF
                self.link = (self.ac >> 11) & 1
                self.ien = True
            elif f == 6:                   # SGT (no GT flag)
                pass
            elif f == 7:                   # CAF
                self.ac = 0
                self.link = 0
                self.ien = False

        # ---- memory extension (62xx): single field machine ----
        elif 0o20 <= dev <= 0o27:
            # CDF/CIF to field 0 are no-ops; RDF/RIF/RIB/RMF return field 0
            pass

        # other IOTs: no device present, treated as NOP
        elif self.trace:
            sys.stderr.write(f"unimplemented IOT {ir:04o} at {self.pc - 1:04o}\r\n")

    def run(self):
        con = self.console
        while not self.halted and not con.quit_requested:
            # poll the keyboard occasionally even if the program isn't
            # polling, so that Ctrl-E always works
            for _ in range(5000):
                self.step()
                if self.halted:
                    break
            con._poll()


# --------------------------------------------------------------------------
def find_rom(name):
    for d in (os.getcwd(), os.path.dirname(os.path.abspath(__file__))):
        p = os.path.join(d, name)
        if os.path.isfile(p):
            return p
    return name


def main():
    ap = argparse.ArgumentParser(description="Intersil Sampler (IM6100) simulator")
    ap.add_argument('--rom', default='rim_2_octal.txt', help='ROM image file')
    ap.add_argument('--start', type=lambda s: int(s, 8), default=None,
                    help='start address in octal (default: reset vector 7777)')
    ap.add_argument('--trace', action='store_true',
                    help='trace every instruction to stderr')
    args = ap.parse_args()

    rom_path = find_rom(args.rom)
    console = Console()
    cpu = IM6100(console, trace=args.trace)
    try:
        n = cpu.load_rom(rom_path)
    except (OSError, ValueError) as e:
        console.close()
        sys.exit(f"Error loading ROM: {e}")

    if args.start is not None:
        cpu.pc = args.start & MASK12

    sys.stdout.write(f"Intersil Sampler simulator - {n} ROM words loaded from "
                     f"{rom_path}\r\nStarting at {cpu.pc:04o}. Press Ctrl-E to exit.\r\n")
    sys.stdout.flush()
    try:
        cpu.run()
    except KeyboardInterrupt:
        pass
    finally:
        console.close()

    reason = "HLT" if cpu.halted else "user exit"
    print(f"\r\n[{reason}] PC={cpu.pc:04o} AC={cpu.ac:04o} L={cpu.link} "
          f"MQ={cpu.mq:04o}  instructions={cpu.cycles}")


if __name__ == '__main__':
    main()

