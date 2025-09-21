#!/usr/bin/env python3
from scapy.all import *
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import hashlib, os, random, time

# --- Конфиг ---
OUT_PCAP = "dump.pcapng"
MASTER_IP, OUTSTA_IP = "10.0.0.1", "10.0.0.2"
MASTER_PORT, DNP3_PORT = 55000, 20000   # мастер -> 20000, аутстейшн -> мастер:55000
N_NOISE = 150          # «шума» (произвольных small-запросов/ответов)
MSG_FOR_HASH = b"GOCTF-DNP3-SuPeR-SeCreT"   # это хэшнём и спрячем как ASCII-hex
PLAINTEXT_FLAG = b"GOCTF{Wh47_3l53_c0UlD_1_4U70m473}" 

# ----- DNP3 минимал -----
def dnp3_transport_hdr(seq=0, fir=1, fin=1):
    seq &= 0x3F
    return bytes([(fin<<7) | (fir<<6) | seq])

def dnp3_appctrl(seq=0, fir=1, fin=1, con=0, uns=0):
    seq &= 0x0F
    return bytes([(fir<<7) | (fin<<6) | (con<<5) | (uns<<4) | seq])

FC_READ = 0x01
FC_RESP = 0x81

def dnp3_null_response(bit, app_seq, tr_seq):
    transport = dnp3_transport_hdr(tr_seq, 1, 1)
    appctl   = dnp3_appctrl(app_seq, 1, 1, 0, 0)
    fc       = bytes([FC_RESP])
    iin1     = 0x00
    iin2     = 0x40 if bit else 0x00  # IIN2.6
    return transport + appctl + fc + bytes([iin1, iin2])

def dnp3_read_request(app_seq, tr_seq):
    transport = dnp3_transport_hdr(tr_seq, 1, 1)
    appctl   = dnp3_appctrl(app_seq, 1, 1, 0, 0)
    fc       = bytes([FC_READ])
    return transport + appctl + fc

# ----- Ключ/IV/шифртекст -----
hash_hex = hashlib.sha256(MSG_FOR_HASH).hexdigest().encode("ascii")  # 64 ascii-hex
key = bytes.fromhex(hash_hex.decode()[:32])  # AES-128
iv  = os.urandom(16)
cipher = AES.new(key, AES.MODE_CBC, iv=iv)
ciphertext = cipher.encrypt(pad(PLAINTEXT_FLAG, 16))

# Битовый поток = биты ASCII-hex (MSB-first)
bitstream = []
for b in hash_hex:
    for i in range(8):
        bitstream.append((b >> (7 - i)) & 1)
M = len(bitstream)  # 64*8 = 512

wr = PcapWriter(OUT_PCAP, linktype=DLT_EN10MB)

def L2L3L4(src, sport, dst, dport, payload):
    return Ether(src="02:00:00:00:00:01", dst="02:00:00:00:00:02")/\
           IP(src=src, dst=dst)/UDP(sport=sport, dport=dport)/Raw(load=payload)

base_sec = int(time.time())

# Пакет №0: кладем IV сразу после IIN (его и должны вытащить решающие)
pkt0_payload = dnp3_null_response(0, app_seq=0, tr_seq=0) + iv
pkt0 = L2L3L4(OUTSTA_IP, DNP3_PORT, MASTER_IP, MASTER_PORT, pkt0_payload)
pkt0.time = base_sec + 0.000
wr.write(pkt0)

# Немного «шума»
for i in range(N_NOISE):
    req = L2L3L4(MASTER_IP, MASTER_PORT, OUTSTA_IP, DNP3_PORT,
                 dnp3_read_request(app_seq=(i%16), tr_seq=(i%64)))
    req.time = base_sec + 0.100 + i*0.001
    wr.write(req)
    rsp = L2L3L4(OUTSTA_IP, DNP3_PORT, MASTER_IP, MASTER_PORT,
                 dnp3_null_response(0, app_seq=(i%16), tr_seq=(i%64)))
    rsp.time = base_sec + 0.100 + i*0.001 + 0.0002
    wr.write(rsp)

# Битовая серия: ОДНА секунда, строго убывающие microseconds
sec_slot = base_sec + 1
for idx, bit in enumerate(bitstream):
    usec = 999000 - idx               # 999000, 998999, ... (без shuffle!)
    rsp = L2L3L4(OUTSTA_IP, DNP3_PORT, MASTER_IP, MASTER_PORT,
                 dnp3_null_response(bit, app_seq=(idx%16), tr_seq=(idx%64)))
    rsp.time = sec_slot + (usec / 1_000_000.0)
    wr.write(rsp)

# Пакет с шифртекстом: кладем IV + ciphertext (чтобы решающий легко выделил)
cipher_payload = dnp3_null_response(0, app_seq=0, tr_seq=0) + iv + ciphertext
pktC = L2L3L4(OUTSTA_IP, DNP3_PORT, MASTER_IP, MASTER_PORT, cipher_payload)
pktC.time = base_sec + 2.0
wr.write(pktC)

wr.close()
print(f"[+] Written: {OUT_PCAP}")
print(f"[i] hash_hex (ASCII) = {hash_hex.decode()}")
print(f"[i] AES-128 key (hex first 32 of hash) = {hash_hex.decode()[:32]}")