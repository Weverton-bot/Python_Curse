"""
Exercicio 
Peça ao usuario para degitar o seu nome
Peça ao usuario para digitar a sua idade
se o nome e a idade forem digitados:
    Exiba:
    Seu nome é {nome}
    Seu nome invertido é {nome_invertido}
    Seu nome contem ou não espaços 
    Seu nome tem {n} letras
    A primeira letra do seu nome é {primeira letra do nome}
    A ultima letra do seu nome é {nome[xx]}
Se nada for digitado em nome ou idade:
    Exiba:
    "Desculpa, você deixou campos vazios"
"""
nome = input("Digite o seu nome ")
idade = input("Digite a sua idade ")
name_lengh = len(nome)
name_space = nome.count("") == 0 



if nome != "" and idade != "":
    print(f'Seu nome é: {nome}')
    print(f'Seu nome invertido é {nome[::-1]}')

    if name_space:
        print("Seu nome não contem espaços.") 
    else:
        print("Seu nome contem espaços.") 
    print(f"Seu nome contem {name_lengh - name_space} letras")
    print (f"A primeira letra do seu nome é {nome[0]}")
    print(f"A ultima letra do seu nome é {nome[name_lengh-1]}")

else:
   print('Desculpa, você deixou campos vazios') 