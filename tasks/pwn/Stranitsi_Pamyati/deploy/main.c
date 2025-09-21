#include <stdio.h>
#include <unistd.h>
#include <string.h>
#include <stdlib.h>
#include <sys/mman.h>

unsigned char template_code[] = {
    0xB9, 0x00, 0x10, 0x00, 0x00,
    0x90,
    0x90,
    0x90,
    0x90,
    0x83, 0xe9, 0x01,
    0x75, 0xf7,
    0xc3
};

void* alloc_page() {
    return mmap(0, 0x1000, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
}

int make_page_executable(void* ptr) {
    return mprotect(ptr, 0x1000, PROT_READ | PROT_EXEC);
}

int free_page(void* ptr) {
    return munmap(ptr, 0x1000);
}

void do_loop() {
    while(1) {
        void* page = alloc_page();
        if(page == MAP_FAILED) {
            perror("mmap failed");
            exit(1);
        }

        memcpy(page, template_code, sizeof(template_code));

        ssize_t bytes_read = read(STDIN_FILENO, (char*)page + 5, 4);

        if(bytes_read != 4) {
            perror("Failed to read 4 bytes");
            exit(1);
        }

        if(make_page_executable(page) == -1) {
            perror("mpe failed");
        }

        void (*func)() = (void (*)())page;
        func();

        free_page(page);
    }
}

int main() {
    setbuf(stdout, NULL);
    printf("Init...\nWhat is your name?\n");
    char buff[100];
    gets(&buff);
    printf("Hello, ");
    printf(buff);
    sleep(5);
    printf("\nGO GO GO\n");
    do_loop();
    return 0;
}