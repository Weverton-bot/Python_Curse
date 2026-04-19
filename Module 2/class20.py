primeiro_valor = input('Digite um valor: ')
segundo_valor = input('Digite o segundo valor valor: ')

if primeiro_valor > segundo_valor:
    print(f'Primeiro valor {primeiro_valor} é maior que o segundo valor {segundo_valor}')
elif primeiro_valor < segundo_valor:
    print(f'Segundo valor {segundo_valor} é maior que o primeiro valor {primeiro_valor}')
elif primeiro_valor == segundo_valor:
    print(f'Os valores {primeiro_valor}, são iguais.')
else:
    print('Erro') 