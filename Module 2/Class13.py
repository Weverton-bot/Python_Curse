#Exercicio calculo do IMC
nome = 'Weverton Silva'
altura = 1.8
peso = 95
'f-strings'
imc = peso / (altura**2)
linha_1 = f'{nome} tem {altura:.2} de altura'
linha_2 = f'pesa {peso}Kg e seu imc é:'
linha_3= f'{imc:.2}'
print(linha_1, linha_2, linha_3)