#include <stdio.h>
#include <string.h>
#include <stdio.h>

char key_correct[] = "ЭЧПОЧМАК_ВЕЛИКИЙ";

int main() {
    setvbuf(stdout, NULL, _IONBF, 0);
	setvbuf(stdin, NULL, _IONBF, 0);

    printf("Куда направимся?:\n1) Дюпать_нефть\n2) Прокатиться_на_бибике\n3) Погулять\n4) Посмотреть_на_животных\n");

    char check[] = "САМСА_ОТ_НЕДРУГА";
    char command[10];
    
    while(1) {
        printf(">> ");
        gets(command);

        if(!strcmp(command, "Дюпать_нефть")) 
            printf("Ого, да вы настоящий TatarOIL!\n");
        else if(!strcmp(command, "Прокатиться_на_бибике"))
            printf("БИ-БИП! Посторонитесь, водители, КАМАЗ вас не увидит 0).\n");
        else if(!strcmp(command, "Погулять"))
            printf("Казанский Кремль очень красив!\n");
        else if(!strcmp(command, "Посмотреть_на_животных"))
            printf("Розовый фламииинго, дитя закааата...\n");
        else if (strcmp(check, key_correct) == 0) {
            FILE* file = fopen("flag", "r");
            char flag[29];
            fgets(flag, 29, file);
            printf("%s\n", flag);
        }
    }


    return 0;
}
