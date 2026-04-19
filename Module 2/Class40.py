"""Calculadora com while"""
while True:

    numero_1 = input('Digite um número: ')
    numero_2 = input('Digite um número: ')
    operador = input('Digite o operador (+-/*): ')                                                                  
    numeros_validos = None

    try:
        num_1_float =  float (numero_1)
        num_2_float =  float (numero_2)
        numeros_validos = True

    except:
        numeros_validos =  None

    if numeros_validos is None:
        print('Um dos números digitados é invalido')
        continue

    operadores_permitidos = '+-/*'

    if operador not in operadores_permitidos:
        print('Operador invalido')
        continue
    if len(operador)>1:
        print('Digite somente um operador')
        continue

    if operador == '+':
        print(f'{num_1_float} + {num_2_float} = {num_1_float + num_2_float}')

    elif operador == '-':
        print(f'{num_1_float} - {num_2_float} = {num_1_float - num_2_float}')

    elif operador == '*':
        print(f'{num_1_float} * {num_2_float} = {num_1_float * num_2_float}')

    elif operador == '/':
        print(f'{num_1_float} / {num_2_float} = {num_1_float / num_2_float}')

    sair = input('Quer sair? [s]sim: ').lower().startswith('s')
    # sair = sair.lower()
    # sair = sair.startswith('s')

    if sair is True:
        break
    print(sair)