#!/usr/bin/env python3
import sys, re, mmap

FLAG_PREFIX = b'GOCTF{'
FLAG_RE     = re.compile(rb'GOCTF\{[^}\r\n]{0,240}\}')

# ---------- XOR-префикс: плоский скан по всему файлу ----------
def decode_and_try(buf, pos, key, maxlen=4096):
    end = min(pos + maxlen, len(buf))
    dec = bytes((b ^ key for b in buf[pos:end]))
    m = FLAG_RE.search(dec)
    return m.group(0).decode('ascii', 'ignore') if m else None

def find_by_xor_prefix_flat(mm):
    for key in range(256):
        sig = bytes((b ^ key for b in FLAG_PREFIX))
        pos = 0
        while True:
            pos = mm.find(sig, pos)
            if pos == -1:
                break
            flag = decode_and_try(mm, pos, key)
            if flag:
                return flag
            pos += 1
    return None

# ---------- FAT12 helpers (для slack-пути) ----------
def parse_fat12_params(boot):
    if len(boot) < 64: return None
    BPS  = int.from_bytes(boot[11:13],'little')
    SPC  = boot[13]
    RES  = int.from_bytes(boot[14:16],'little')
    FATS = boot[16]
    ROOT = int.from_bytes(boot[17:19],'little')
    TOT16= int.from_bytes(boot[19:21],'little')
    SECPF= int.from_bytes(boot[22:24],'little')
    if BPS not in (512,1024,2048,4096): return None
    if not (1 <= SPC <= 8): return None
    if RES == 0 or FATS < 1 or ROOT == 0: return None
    if b'FAT12' not in boot[0x36:0x3E]: return None
    total_sectors = TOT16 if TOT16 else int.from_bytes(boot[32:36],'little')
    if total_sectors == 0: return None
    return dict(BPS=BPS, SPC=SPC, RES=RES, FATS=FATS, ROOT=ROOT, SECPF=SECPF, IMG_LEN=total_sectors*BPS)

def extract_flag_from_fat12_image(img):
    BPS  = int.from_bytes(img[11:13],'little'); SPC=img[13]
    RES  = int.from_bytes(img[14:16],'little'); FATS=img[16]
    ROOT = int.from_bytes(img[17:19],'little'); SECPF=int.from_bytes(img[22:24],'little')
    root_secs  = ((ROOT*32)+(BPS-1))//BPS
    first_data = RES + FATS*SECPF + root_secs
    root_off   = (RES + FATS*SECPF)*BPS

    files=[]
    for i in range(ROOT):
        ent=img[root_off+i*32:root_off+(i+1)*32]
        if len(ent) < 32: break
        if ent[0] in (0x00,0xE5) or (ent[11] & 0x08) or ent[0] == 0x2E: continue
        start=int.from_bytes(ent[26:28],'little'); size=int.from_bytes(ent[28:32],'little')
        files.append((start,size))
    if not files: return None

    def fat12_next(c):
        fo = RES*BPS + (c*3)//2
        if fo+1 >= len(img): return 0xFFF
        val = img[fo] | (img[fo+1] << 8)
        return ((val >> 4) & 0x0FFF) if (c & 1) else (val & 0x0FFF)

    # перебор всех файлов > slack > брут XOR-ключа 0..255
    for start,size in files:
        if start < 2: continue
        cl = start
        while True:
            nx = fat12_next(cl)
            if 0xFF8 <= nx <= 0xFFF: break
            cl = nx
        lba = first_data + (cl - 2) * SPC
        slack_off = lba*BPS + (size % BPS)
        if slack_off >= len(img): continue
        end = min((lba + SPC)*BPS, len(img))
        head = img[slack_off:end][:512]
        for key in range(256):
            dec = bytes((b ^ key for b in head))
            m = FLAG_RE.search(dec)
            if m:
                return m.group(0).decode('ascii','ignore')
    return None

def scan_buffer_for_fat12(buf):
    # ищем 'FAT12   ' и пробуем: (а) по длине из BPB, (б) 360К вокруг
    for m in re.finditer(b'FAT12   ', buf):
        boot_off = m.start() - 0x36
        if boot_off < 0 or boot_off + 64 > len(buf): continue
        boot = buf[boot_off:boot_off+512] if boot_off+512 <= len(buf) else buf[boot_off:boot_off+64]
        params = parse_fat12_params(boot)
        if params:
            img_len = params['IMG_LEN']
            if boot_off + img_len <= len(buf):
                img = buf[boot_off:boot_off+img_len]
                flag = extract_flag_from_fat12_image(img)
                if flag: return flag
        # fallback: типовая 360К флоппа
        end = min(boot_off + 360*1024, len(buf))
        if end - boot_off >= 1024:
            img = buf[boot_off:end]
            flag = extract_flag_from_fat12_image(img)
            if flag: return flag
    return None

# ---------- minidump fallback (если установлен пакет 'minidump') ----------
def try_minidump(path):
    try:
        from minidump.minidumpfile import MinidumpFile
    except Exception:
        try:
            from minidump import MinidumpFile
        except Exception:
            return None
    try:
        md = MinidumpFile.parse(path)
    except Exception:
        return None

    # собрать сегменты независимо от версии библиотеки
    segments=[]
    for attr in ('memory_segments','memory_segments_64'):
        obj=getattr(md,attr,None)
        if obj is not None and hasattr(obj,'memory_segments'):
            segments.extend(obj.memory_segments)
    for getter in ('get_memory_list','get_memory64_list'):
        fn=getattr(md,getter,None)
        if callable(fn):
            try:
                lst=fn()
                if lst and hasattr(lst,'memory_segments'):
                    segments.extend(lst.memory_segments)
            except Exception:
                pass
    seen=set(); uniq=[]
    for s in segments:
        key=(getattr(s,'start_virtual_address',None), getattr(s,'size',None))
        if key not in seen:
            seen.add(key); uniq.append(s)

    for seg in uniq:
        try:
            buf = seg.read(md)
        except Exception:
            continue
        # XOR-префикс внутри сегмента
        flag = find_by_xor_prefix_flat(memoryview(buf))
        if flag: return flag
        # FAT12 + slack внутри сегмента
        flag = scan_buffer_for_fat12(buf)
        if flag: return flag
    return None

def main(path):
    # плоский скан
    with open(path, 'rb') as f:
        mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        flag = find_by_xor_prefix_flat(mm)
        if flag:
            print(flag); return
    # если это минидамп с порезанными страницами — fallback по сегментам
    flag = try_minidump(path)
    if flag:
        print(flag)
    else:
        print("GOCTF-флаг не найден (в дампе нет нужных страниц или иная схема скрытия).")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("usage: python3 slack_xor_goctf.py <dump.dmp>"); sys.exit(1)
    main(sys.argv[1])
