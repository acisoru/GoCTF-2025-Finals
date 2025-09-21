def decode(r, g, b):
	r = [i == '1' for i in '0' * (8 - len(bin(r)[2:])) + bin(r)[2:]]
	g = [i == '1' for i in '0' * (8 - len(bin(g)[2:])) + bin(g)[2:]]
	b = [i == '1' for i in '0' * (8 - len(bin(b)[2:])) + bin(b)[2:]]
	o = [False for i in range(8)]
	o[0] =  b[0] or  g[3] or   r[2]
	o[1] = (b[1] and g[6]) or  r[4]
	o[2] = (b[3] and g[5]) or  r[0]
	o[3] =  b[6] and g[4] and  r[1]
	o[4] =  b[4] or  g[7] or   r[3]
	o[5] = (b[7] or  g[2]) and r[7]
	o[6] = (b[2] or  r[5]) and g[0]
	o[7] =  b[5] and r[6] and  g[1]
	res = ''.join([str(int(i == 1)) for i in o])
	return chr(int(res, 2))

from PIL import Image
image = Image.open("strange_schema.png")
x, y = image.size
c = 0
for i in range(y):
    for j in range(x):
        r = image.getpixel((j, i))[0]
        g = image.getpixel((j, i))[1]
        b = image.getpixel((j, i))[2]
        if c < 38:
        	print(decode(r, g, b), end='')
        	c += 1
        else:
                break
c = 0
print()
for i in range(y):
    for j in range(x):
        r = image.getpixel((j, i))[0]
        g = image.getpixel((j, i))[1]
        b = image.getpixel((j, i))[2]
        if c < 38:
        	print(decode(r, b, g), end='')
        	c += 1
        else:
                break
c = 0
print()
for i in range(y):
    for j in range(x):
        r = image.getpixel((j, i))[0]
        g = image.getpixel((j, i))[1]
        b = image.getpixel((j, i))[2]
        if c < 38:
        	print(decode(g, r, b), end='')
        	c += 1
        else:
                break
c = 0
print()
for i in range(y):
    for j in range(x):
        r = image.getpixel((j, i))[0]
        g = image.getpixel((j, i))[1]
        b = image.getpixel((j, i))[2]
        if c < 38:
        	print(decode(g, b, r), end='')
        	c += 1
        else:
                break
c = 0
print()
for i in range(y):
    for j in range(x):
        r = image.getpixel((j, i))[0]
        g = image.getpixel((j, i))[1]
        b = image.getpixel((j, i))[2]
        if c < 38:
        	print(decode(b, g, r), end='')
        	c += 1
        else:
                break
c = 0
print()
for i in range(y):
    for j in range(x):
        r = image.getpixel((j, i))[0]
        g = image.getpixel((j, i))[1]
        b = image.getpixel((j, i))[2]
        if c < 38:
        	print(decode(b, r, g), end='')
        	c += 1
        else:
                break
print()
