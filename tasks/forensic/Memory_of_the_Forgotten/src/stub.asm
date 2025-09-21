BITS 16
ORG 0x100

%define SEG_IMG     0x4000       ; куда льем DISK.IMG
%define SEG_STATE   0x6000       ; где EMU_STATE
%define CHUNK       16384
%define XOR_KEY     0x5A         ; твой XOR
%define N_FILES     9            ; из билдера диска
%define AX_SAVED    0xA0DE       ; под target_index=8

; смещения EMU_STATE (внутри SEG_STATE)
%define state_sig       0x0000
%define ax_saved        0x0004
%define n_files         0x0006
%define img_seg         0x0008
%define img_size_para   0x000A
%define code_off        0x000C
%define code_seg        0x000E
%define xor_key         0x0010   ; 1 байт

start:
    ; открыть C:\DISK.IMG (R/O)
    mov dx, img_path
    mov ax, 0x3D00            ; int21h Open
    int 0x21
    jc  halt
    mov bx, ax                ; BX = handle

    ; ES:DI — буфер под образ (0x4000:0000)
    mov ax, SEG_IMG
    mov es, ax
    xor di, di

read_loop:
    ; читаем кусок CHUNK в локальный буфер
    mov dx, buf
    mov cx, CHUNK
    mov ah, 0x3F              ; int21h Read
    int 0x21
    jc  close_halt
    or ax, ax
    jz  done_read

    ; копируем AX байт из DS:buf в ES:DI
    mov si, buf
    mov cx, ax
    cld
    rep movsb

    ; нормализуем ES:DI (перенос параграфов)
    mov bx, di
    shr bx, 4
    mov ax, es
    add ax, bx
    mov es, ax
    and di, 0x000F
    jmp read_loop

done_read:
    ; EMU_STATE @ SEG_STATE:0000
    mov ax, SEG_STATE
    mov ds, ax

    mov ax, 0x454D                 ; 'M''E'
    mov [state_sig], ax
    mov ax, 0x2155                 ; '!''U'
    mov [state_sig+2], ax

    mov ax, AX_SAVED
    mov [ax_saved], ax             ; сохраненный AX
    mov ax, N_FILES
    mov [n_files], ax
    mov ax, SEG_IMG
    mov [img_seg], ax
    mov ax, (360*1024)/16
    mov [img_size_para], ax
    xor ax, ax
    mov [code_off], ax
    mov [code_seg], ax
    mov byte [xor_key], XOR_KEY    ; ключ XOR

halt:
    jmp $

close_halt:
    mov ah, 0x3E                   ; Close
    int 0x21
    jmp halt

; ---- данные ----
img_path db 'C:\DISK.IMG',0
buf:     times CHUNK db 0          ; локальный буфер 16К
