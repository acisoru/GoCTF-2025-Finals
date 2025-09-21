import cv2
import numpy as np
import hashlib
from PIL import Image
from PIL.PngImagePlugin import PngInfo 
import piexif
import random


def gen_pn_matrix(seed: str, n_bits: int, chips_per_bit: int):
    h = int.from_bytes(hashlib.sha1(seed.encode()).digest()[:8], "big")
    rng = np.random.default_rng(h)
    return rng.choice([-1, 1], size=(n_bits, chips_per_bit), replace=True).astype(np.int8)


def embed_spread_spectrum(img, message, seed, chips_per_bit=32, alpha=5):

    h, w = img.shape
    blocks = [img[i:i+8, j:j+8] for i in range(0, h, 8) for j in range(0, w, 8)]

    # Convert message to bit sequence (MSB-first per byte)
    bits = [int(b) for byte in message.encode() for b in f"{byte:08b}"]

    total_chips = len(bits) * chips_per_bit
    if total_chips > len(blocks):
        raise ValueError("Image not large enough for message with given chips_per_bit")

    pn_matrix = gen_pn_matrix(seed, len(bits), chips_per_bit)

    for i, bit in enumerate(bits):
        for j in range(chips_per_bit):
            block_idx = i * chips_per_bit + j
            block = blocks[block_idx]
            dct = cv2.dct(np.float32(block))
            dct[4, 3] += alpha * pn_matrix[i, j] * (1 if bit else -1)
            blocks[block_idx] = cv2.idct(dct)


    # Reconstruct watermarked image
    new_img = np.zeros_like(img, dtype=np.float32)
    idx = 0
    for i in range(0, h, 8):
        for j in range(0, w, 8):
            new_img[i:i+8, j:j+8] = blocks[idx]
            idx += 1

    return np.clip(new_img, 0, 255).astype(np.uint8)

# ==== Usage ====
# 1. Embed flag with DCT
flag = "Dear friend, here is your flag: GOCTF{C0nfu53d_by_5pr34d_5p3ctrum_5t3g0} "*8
secret = "BESTFRIENDS4EVER"
output = "hidden.jpg"
img_gray = cv2.imread("light.jpg", cv2.IMREAD_GRAYSCALE)
dct_img = embed_spread_spectrum(img_gray, flag, secret)

cv2.imwrite(output, dct_img)