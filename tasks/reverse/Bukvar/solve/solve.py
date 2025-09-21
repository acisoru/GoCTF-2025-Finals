alf = 'abcdefghijklmnopqrstuvwxyz'
enc_flag = 'GOCTF{z7pvf7in35_7a3_j35x}'
shifts = [0, 0, 0, 0, 0, 0, 7, 0, 24, 1, 3, 0, 14, 22, 0, 0, 0, 0, 19, 0, 0, 8, 0, 0, 4, 0]
for i in range(len(enc_flag)):
	if enc_flag[i] in alf:
		print(alf[alf.index(enc_flag[i]) - shifts[i]], end ='')
	else:
		print(enc_flag[i], end='')