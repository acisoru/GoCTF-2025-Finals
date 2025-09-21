#!/usr/bin/env python3
import argparse, time, sys, hashlib
import numpy as np
import cv2
from multiprocessing import Pool, cpu_count


def load_image_blocks_coeff(path, chips_per_bit):
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise ValueError(f"Failed to read image: {path}")
    h, w = img.shape
    H, W = (h // 8) * 8, (w // 8) * 8
    if (H, W) != (h, w):
        img = img[:H, :W]

    coeffs = []
    for i in range(0, H, 8):
        for j in range(0, W, 8):
            block = img[i:i+8, j:j+8].astype(np.float32)
            dct = cv2.dct(block)
            coeffs.append(dct[4, 3])

    coeffs = np.asarray(coeffs, dtype=np.float32)
    n_bits = coeffs.size // chips_per_bit
    chips = coeffs[: n_bits * chips_per_bit].reshape(n_bits, chips_per_bit)
    return chips


def bits_to_bytes(bits):
    bits = np.asarray(bits, dtype=np.uint8)
    n = len(bits) // 8
    if n == 0:
        return b""
    bits = bits[:n*8].reshape(n, 8)
    out = np.packbits(bits, axis=1, bitorder="big")
    return out.flatten().tobytes()


# --- PN generation (must match encoder) ---
def make_pn_matrix(seed: str, n_bits: int, chips_per_bit: int):
    h = int.from_bytes(hashlib.sha1(seed.encode()).digest()[:8], "big")
    rng = np.random.default_rng(h)
    return rng.choice([-1, 1], size=(n_bits, chips_per_bit), replace=True).astype(np.int8)


def decode_one(args):
    seed, chips, chips_per_bit, needle = args
    n_bits = chips.shape[0]
    pn = make_pn_matrix(seed, n_bits, chips_per_bit)

    scores = (chips * pn).sum(axis=1)
    bits = (scores >= 0).astype(np.uint8)
    data = bits_to_bytes(bits)
    if needle.encode() in data:
        try:
            txt = data.decode("utf-8", errors="ignore")
            if needle in txt:
                idx = txt.find(needle)
                snippet = txt[max(0, idx-64): idx+64].replace("\n", "\\n")
                return seed, snippet
        except UnicodeDecodeError:
            return None
    return None


def seeds_from_file(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            s = line.strip()
            if s:
                yield s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("wordlist")
    ap.add_argument("--chips-per-bit", type=int, default=32)
    ap.add_argument("--needle", default="GOCTF")
    ap.add_argument("--progress", type=int, default=10000)
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--batch", type=int, default=1000, help="Seeds per batch")
    args = ap.parse_args()

    print("[*] Loading image and extracting DCT(4,3) chips...")
    chips = load_image_blocks_coeff(args.image, args.chips_per_bit)
    print(f"[*] extracted chips matrix: {chips.shape[0]} bits × {chips.shape[1]} chips/bit")

    if args.workers is None:
        args.workers = min(cpu_count(), 8)

    start = time.time()
    tested = 0

    pool = Pool(args.workers)
    seed_iter = seeds_from_file(args.wordlist)

    while True:
        batch = []
        try:
            for _ in range(args.batch):
                batch.append(next(seed_iter))
        except StopIteration:
            pass

        if not batch:
            break

        jobs = [(s, chips, args.chips_per_bit, args.needle) for s in batch]
        results = pool.map(decode_one, jobs, chunksize=4)

        for r in results:
            if r is not None:
                seed, snippet = r
                print(f"[+] Found seed: {seed}")
                print(f"[+] Snippet: …{snippet}…")
                return 0

        tested += len(batch)
        if args.progress and tested % args.progress == 0:
            elapsed = time.time() - start
            rate = tested / max(elapsed, 1e-9)
            print(f"[.] Tested {tested:,} seeds in {elapsed:.1f}s ({rate:,.0f} seeds/s)", file=sys.stderr)

    print("[-] Not found in provided wordlist.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
