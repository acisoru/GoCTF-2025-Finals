def encode(s):
	alf = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789{}_'
	roll_1_i = randint(1, 65)
	roll_2_i = randint(1, 65)
	roll_3_i = randint(1, 65)
	roll_4_i = randint(1, 65)
	roll_5_i = randint(1, 65)
	enc_text = []
	for i in s:
		n = alf.index(i)
		n = n * roll_1_i * roll_2_i * roll_3_i * roll_4_i * roll_5_i
		enc_text.append(n)
		roll_1_i = (roll_1_i + 1) % 66 + 1
		roll_2_i = (roll_2_i + 2) % 66 + 1
		roll_3_i = (roll_3_i + 3) % 66 + 1
		roll_4_i = (roll_4_i + 4) % 66 + 1
		roll_5_i = (roll_5_i + 5) % 66 + 1
	return enc_text