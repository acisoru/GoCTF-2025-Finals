import os, struct, random, sys
FLAG = b"GOCTF{Y0r_4r3_4n_4n1qU3_L0v3r}"
XOR  = 0x5A                  # ключ XOR (пойдет и как поле в EMU_STATE)
N    = 9                     # число файлов в корне
TARGET_INDEX = 8             # куда положим флаг (синхронизируй с формулой)

IMG = "DISK.IMG"
SIZE = 360*1024              # 360K

# 1) создать чистый FAT12 образ (без внешних тулов)
# минимальный бут-сектор + BPB для FAT12 (512b/sect, 1 sect/clus, 1 reserved, 2 FAT, root entries=224, sec/fat=3)
b = bytearray(SIZE)
def putw(off, v): b[off:off+2]=struct.pack('<H',v)
def putdw(off,v): b[off:off+4]=struct.pack('<I',v)
b[0:3]=b'\xEB\x3C\x90'                 # jmp
b[3:11]=b'mkfs.fat'                    # OEM
putw(11,512); b[13]=1                  # BPS, SPC
putw(14,1); b[16]=2                    # RES, FATS
putw(17,224)                           # ROOT entries
putw(19, SIZE//512)                    # total sectors (fits in 16-bit)
b[21]=0xF8                             # media
putw(22,3)                             # sectors per FAT (минимально для 360К: 3 сект/ФАТ)
putw(24,9); putw(26,2)                 # spt, heads (фиктивно)
putdw(28,0)                            # hidden
b[36:44]=b'FAT12   '                   # fs type
b[510]=0x55; b[511]=0xAA               # signature

BPS=512; SPC=1; RES=1; FATS=2; ROOTENT=224; SECPF=3
root_secs=((ROOTENT*32)+(BPS-1))//BPS  # 14 сек
first_data=RES+FATS*SECPF+root_secs    # 1 + 2*3 + 14 = 21

# init FATs
fat0 = RES*BPS
b[fat0+0:fat0+3]=b'\xF8\xFF\xFF'       # media + EOC
# скопировать во 2-ю FAT позже

# 2) создать N файлов в корне, со случайным размером (не кратным 512!)
import string
def name(i): return (f"FILE0{i}  TXT").encode('ascii')  # 8.3 uppercase
root_off=(RES+FATS*SECPF)*BPS
next_free_cluster=2
dir_i=0
files=[]
for i in range(N):
    size = random.randint(50,300)
    # делаем размер != 512*k
    if size%512==0: size+=1
    start = next_free_cluster
    # разместим в один кластер (360К хватит)
    next_free_cluster += 1
    # FAT: поставить EOC
    def set_fat12(c,val):
        off = fat0 + (c*3)//2
        u = b[off] | (b[off+1]<<8)
        if c&1:
            u = (u & 0x000F) | ((val&0x0FFF)<<4)
        else:
            u = (u & 0xF000) | (val&0x0FFF)
        b[off]=u & 0xFF; b[off+1]=(u>>8)&0xFF
    set_fat12(start,0xFFF)
    # записать директорию
    ent=bytearray(32)
    ent[0:11]=name(i)
    ent[11]=0x20                 # ATTR archive
    putw(26,start); putdw(28,size)
    b[root_off+dir_i*32:root_off+(dir_i+1)*32]=ent
    dir_i+=1
    # заполнить данные файла мусором
    lba = first_data + (start-2)*SPC
    off = lba*BPS
    b[off:off+size]=os.urandom(size)
    files.append((start,size,off))

# продублировать FAT0 -> FAT1
b[ (RES+SECPF)*BPS : (RES+SECPF)*BPS + SECPF*BPS ] = b[fat0:fat0+SECPF*BPS]

# 3) записать XOR-шифрованный флаг в slack целевого файла
start,size,off = files[TARGET_INDEX]
lba = first_data + (start-2)
slack_off = lba*BPS + (size % BPS)
ct = bytes([c ^ XOR for c in FLAG])
b[slack_off:slack_off+len(ct)] = ct

open(IMG,'wb').write(b)
print(f"[OK] DISK.IMG готов. target_index={TARGET_INDEX}, slack_off=0x{slack_off:X}, XOR=0x{XOR:02X}")
