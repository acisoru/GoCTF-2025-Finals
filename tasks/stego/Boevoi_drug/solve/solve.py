from PIL import Image
from random import randint
pixels = [(856, 599), (600, 431), (1162, 214), (217, 294), (744, 89), (164, 227), (191, 481), (592, 398), (286, 226), (152, 87), (603, 373), (337, 687), (637, 351), (963, 424), (567, 165), (563, 82), (613, 803), (485, 591), (1078, 373), (1032, 731), (213, 444), (344, 9), (557, 814), (990, 371), (1020, 469), (37, 376), (312, 309)]
pixels = [tuple([i[0] - 1, i[1] - 1]) for i in pixels]
image = Image.open("Боевой_друг.png")
x, y = image.size
for i in pixels:
    temp = image.getpixel(i)
    print(chr(int('0' * (2 - len(hex(temp[0])[2:])) + hex(temp[0])[2:] + '0' * (2 - len(hex(temp[1])[2:])) + hex(temp[1])[2:] + '0' * (2 - len(hex(temp[2])[2:])) + hex(temp[2])[2:])), end='')
    
