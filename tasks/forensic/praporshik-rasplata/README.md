# Прапорщик - Расплата | hard | forensic

## Информация
> Вражеские шпионы смогли взломать наш очень важный СОВЕРШЕННО СЕКРЕТНЫЙ сайт, но прапорщик Сергей успел сохранить секретные документы где-то в недрах этого сайта.
> 
> Помогите НКВД узнать секретные данные, которые пытался передать Сергей.
> Для задания используется тот же файл, что и для других Прапорщиков.
>  
> Файл: https://disk.yandex.ru/d/Is6Vp1fJT2eyog
> Пароль от архива: `?U[~?Oiy89\'6/jlm{t'@Fo<y"&!7zcQXWA.K4DVX}#ev}B%vA`

## Выдать участникам
Пароль от архива

## Описание
Открыть уязвимый zip архив с помощью известного файла

## Решение
Смонтируем диск, или используем autopsy и увидим ползователя PraporSergey. Дойдем до логов Chrome:
`С:\Users\PraporSergey\AppData\Local\Google\Chrome\User Data\Default\Login Data`

Оттуда мы узнаем сайты, где Сергей сохранял данные от аккаунтов. 

Сразу в глаза бросается подозрительный сайт `http://hf89712t3ghjadso7i8f1.online`, заходим туда и видим, что именно этот сайт атаковали вражеские шпионы, даже оставили там свою весточку.

Если этот сайт атаковали и поменяли его содержимое, то где-то в интернете могла остаться старая версия этого сайта.

Заходим на `web.archive.org` и находим [снапшот](https://web.archive.org/web/20250908210012/https://hf89712t3ghjadso7i8f1.online/) этого сайта, там в одном из писем говорится про секретный документ и прикладывается ссылка: `https://hf89712t3ghjadso7i8f1.online/download?name=secret_document.zip`.

Пробуем скачать этот архив, в нем лежат 2 файла: `SECRET_FILE.doc` и `SUPER_SECRET_FILE.doc`. Но архив защищен паролем.

Давайте посмотрим на метод шифрования архива:
```
pig@door:~# 7z l -slt secret_document.zip

Scanning the drive for archives:
1 file, 5472 bytes (6 KiB)

Listing archive: secret_document.zip

--
Path = secret_document.zip
Type = zip
Physical Size = 5472

----------
Path = _MConverter.eu_SECRET_FILE.doc
Folder = -
Size = 18432
Packed Size = 3644
Modified = 2025-09-10 00:11:56
Created =
Accessed =
Attributes = A
Encrypted = +
Comment =
CRC = 86BBB6B4
Method = ZipCrypto Deflate
Characteristics = NTFS : Encrypt
Host OS = FAT
Version = 20
Volume Index = 0
Offset = 0

Path = _MConverter.eu_SUPER_SECRET_FILE.doc
Folder = -
Size = 9216
Packed Size = 1450
Modified = 2025-09-10 00:14:39
Created =
Accessed =
Attributes = A
Encrypted = +
Comment =
CRC = C0944E9F
Method = ZipCrypto Deflate
Characteristics = NTFS : Encrypt
Host OS = FAT
Version = 20
Volume Index = 0
Offset = 3704
```

Шифрование ZipCrypto, значит мы можем открыть архив, если будем знать минимум 12 байт открытого текста.
```
pig@door:~# ./bkcrack -L secret_document.zip
bkcrack 1.8.0 - 2025-08-18
Archive: secret_document.zip
Index Encryption Compression CRC32    Uncompressed  Packed size Name
----- ---------- ----------- -------- ------------ ------------ ----------------
    0 ZipCrypto  Deflate     86bbb6b4        18432         3644 _MConverter.eu_SECRET_FILE.doc
    1 ZipCrypto  Deflate     c0944e9f         9216         1450 _MConverter.eu_SUPER_SECRET_FILE.doc
```
Но оба файла сжаты (`Deflate`), это сильно усложняет задачу. Чтобы минимум 12 байт совпало в сжатых данных, нужно найти правильное сжатие, а также чтобы около 1,5 кб файла было известно. Также сами файлы сгенерированы с помощью сайта `MConverter.eu`, это видно по их названию.

Давайте продолжим исследовать диск, чтобы найти какие-то данные. В директории `С:\Users\PraporSergey\AppData\Local\Temp` найдем интересный файл, который называется `SECRET_FILE.txt`. Предположим, что именно этот файл лежит в архиве, но в формате `.doc`. Пробуем переконвертировать с помощью сайта MConverter.eu TXT в doc: https://mconverter.eu/convert/txt/doc/

Получаем файл `_MConverter.eu_SECRET_FILE.doc`, давайте проверим его:
```
pig@door:~# crc32 _MConverter.eu_SECRET_FILE.doc
86bbb6b4
```
CRC32 файлов совпадает, значит мы на верном пути, осталось только правильно сжать этот файл. После небольшого переборая уровня сжатия у нас получается достать ключ:
```
pig@door:~# 7z a -mx=5 plain5.txt _MConverter.eu_SECRET_FILE.doc

pig@door:~# ./bkcrack -C secret_document.zip -c _MConverter.eu_SECRET_FILE.doc -P plain5.zip -p _MConverter.eu_SECRET_FILE.doc

bkcrack 1.8.0 - 2025-08-18
[11:18:53] Z reduction using 3625 bytes of known plaintext
100.0 % (3625 / 3625)
[11:18:54] Attack on 2090 Z values at index 1249
Keys: b05ebd64 4535757a 988e5f6f
18.2 % (380 / 2090)
Found a solution. Stopping.
You may resume the attack with the option: --continue-attack 380
[11:18:55] Keys
b05ebd64 4535757a 988e5f6f
```
Мы нашли ключ, теперь давайте пересоздадим этот архив, но уже без пароля и вытащим файл `_MConverter.eu_SUPER_SECRET_FILE.doc`:
```
pig@door:~# ./bkcrack -C secret_document.zip -k b05ebd64 4535757a 988e5f6f -D secret_document_decrypted.zip                                                                                                     1 ⨯
bkcrack 1.8.0 - 2025-08-18
[11:22:20] Writing decrypted archive secret_document_decrypted.zip
100.0 % (2 / 2)

pig@door:~# 7z e secret_document_decrypted.zip _MConverter.eu_SUPER_SECRET_FILE.doc
```
Открываем файл и получаем флаг.

## Флаг
`GOCTF{u_f0unD_BkR4Ck_Defl@t3_z1p}`