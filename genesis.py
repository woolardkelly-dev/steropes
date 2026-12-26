#!/usr/bin/env python3
"""Mine a genesis block the same way Bitcoin Cash Node's CreateGenesisBlock builds it.
Usage: genesis.py "<headline>" <unix_time> <reward_coins>
Prints time, nonce, nBits, genesis hash and merkle root.
Needs the nonce finder (nonce.c) built next to this file."""
import hashlib, struct, sys

def dsha(b): return hashlib.sha256(hashlib.sha256(b).digest()).digest()
def push(b): return bytes([len(b)]) + b if len(b) < 0x4c else b'\x4c' + bytes([len(b)]) + b

phrase = sys.argv[1].encode()
ntime = int(sys.argv[2])
reward = int(sys.argv[3]) * 100_000_000
NBITS = 0x1d00ffff  # difficulty 1, the same as Bitcoin's genesis (powLimit 00000000ffff...)
pubkey = bytes.fromhex("04678afdb0fe5548271967f1a67130b7105cd6a828e03909a67962e0ea1f61deb649f6bc3f4cef38c4f35504e51ec112de5c384df7ba0b8d578a4c702b6bf11d5f")
script_sig = bytes.fromhex("04ffff001d") + bytes.fromhex("0104") + push(phrase)
spk = push(pubkey) + b'\xac'
tx = (struct.pack('<i', 1) + b'\x01' + b'\x00'*32 + b'\xff\xff\xff\xff'
      + bytes([len(script_sig)]) + script_sig + b'\xff\xff\xff\xff'
      + b'\x01' + struct.pack('<q', reward) + bytes([len(spk)]) + spk + b'\x00\x00\x00\x00')
assert len(script_sig) < 0xfd
merkle = dsha(tx)
exp, mant = NBITS >> 24, NBITS & 0xffffff
target = mant << (8 * (exp - 3))
import os, subprocess
finder = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nonce')
while True:
    prefix = struct.pack('<i', 1) + b'\x00'*32 + merkle + struct.pack('<II', ntime, NBITS)
    out = subprocess.run([finder, prefix.hex(), f'{target:064x}'], capture_output=True, text=True, check=True).stdout.strip()
    if out != 'none':
        nonce = int(out)
        break
    ntime += 1  # no nonce worked at this second; try the next one
h = dsha(prefix + struct.pack('<I', nonce))
assert int.from_bytes(h, 'little') <= target
print(f"time={ntime} nonce={nonce} nbits=0x{NBITS:08x}")
print(f"genesis_hash={h[::-1].hex()}")
print(f"merkle_root={merkle[::-1].hex()}")
