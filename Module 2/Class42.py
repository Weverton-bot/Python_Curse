frase = 'O Python é uma linguagem de programação ' \
    'multiparadigma' \
    'Pyton foi criado po Guido Rossum'

i = 0

while i < len(frase):
    letra_atual = frase[i]
    quantas_vezes_letra_apareceu = frase.count(letra_atual)
    print(quantas_vezes_letra_apareceu)

    i += 1