# Узкий спектр | Hard | Stego

## Информация

> 	Мы перехватили подозрительную открытку, отправленную на фронт. К ней были приложены семечко, камень, плакат и записка с каким-то кодом. Вам срочно необходимо во всем этом разобраться 
## Выдать участникам
[public/narrow_spectrum.zip](public/narrow_spectrum.zip)
## Описание

Понять что происходит -> проанализировать распределение коэффициентов -> написать декодер
## Решение

Распакуем архив, в нем несколько файлов

 Посмотрим `encoder.py`
```python
def gen_pn_matrix(seed: str, n_bits: int, chips_per_bit: int):
    h = int.from_bytes(hashlib.sha1(seed.encode()).digest()[:8], "big")
    rng = np.random.default_rng(h)
    return rng.choice([-1, 1], size=(n_bits, chips_per_bit), replace=True).astype(np.int8)


def embed_spread_spectrum(img, message, seed, chips_per_bit=32, alpha=5):
    h, w = img.shape
    blocks = [img[i:i+8, j:j+8] for i in range(0, h, 8) for j in range(0, w, 8)]
    
    bits = [int(b) for byte in message.encode() for b in f"{byte:08b}"]
    
    pn_matrix = gen_pn_matrix(seed, len(bits), chips_per_bit)

    for i, bit in enumerate(bits):
        for j in range(chips_per_bit):
            block_idx = i * chips_per_bit + j
            block = blocks[block_idx]
            dct = cv2.dct(np.float32(block))
            dct[REDACTED] += alpha * pn_matrix[i, j] * (1 if bit else -1)
            blocks[block_idx] = cv2.idct(dct)
    ...
    
cv2.imwrite("hidden.jpg", embed_spread_spectrum(img, flag, seed))
```

Этот скрипт реализует упрощенный вариант spread spectrum steganography, с помощью него в какой-то DCT коэффициент `hidden.jpg` был встроен флаг.

Судя по другим картинкам в архиве:
`семячко.png -> seed` + `камень.jpg -> rock` + `плакат.webp с надписью ТЫ -> you` + `надпись на камне 1.000.000`
`seed rockyou 1.000.000`, seed с которым встраивалось изображение находится в первых 1.000.000 записях rockyou

Мы знаем способ шифрования, но не знаем в какой именно коэффициент был встроен флаг, проанализируем распределение DCT коэффициентов в картинке.

Для этого разобьём картинку на блоки по 8x8 пикселей, для каждого блока посчитаем дискретное косинусное преобразование (то самое, которое JPEG использует для сжатия), и выведем все значения коэффициентов в виде графиков.

![](solve/analyzer.py)

Стандартное распределение значений коэффициентов в обычном фото с натуральными шумами должно подчиняться лаплассовскому распределению (двойной экспоненте), но в блоке, в который встроили данные оно будет отличаться.

Взглянем на графики распределения значений коэффициентов:
 
![](solve/all_dct_hists.png)
   
Видите отличающийся? Да, это \[4, 3], у него вместо обычного высокого пика  посередине - еще два выше по бокам, это значения, полученные из-за +-1 из битов флага. Из-за того что флаг встраивается не во всю длину изображения, центральный пик тоже присутствует.

Осталось написать эффективный солвер, который на основе алгоритма встраивания сделает обратные операции на основании seed из rockyou.txt. Я думаю, с этим справится ChatGPT :)

![](solve/decoder.py)

```bash 
python decoder.py hidden.jpg rockyou.txt --chips-per-bit 32
```

```
[.] Tested 543,000 seeds in 503.2s (1,079 seeds/s)
[+] Found seed: BESTFRIENDS4EVER
[+] Snippet: …Dear friend, here is your flag: GOCTF{C0nfu53d_by_5pr34d_5p3ctrum_5t3g0} Dear friend, here is yo…
```
## Флаг

`GOCTF{C0nfu53d_by_5pr34d_5p3ctrum_5t3g0}`

