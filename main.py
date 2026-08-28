from database import criar_tabelas
from models import Banco

banco = Banco()


def menu_inicial():
    print("\n=== BEM-VINDO AO BANCO ===")
    print("1 - Cadastrar")
    print("2 - Login")
    print("0 - Sair")
    return input("Escolha uma opção: ")

def menu_logado(usuario):
    print(f"\n=== Olá, {usuario.nome} ===")
    print("1 - Depositar")
    print("2 - Sacar")
    print("3 - Consultar saldo")
    print("4 - Ver meus dados")
    print("5 - Transferir")
    print("6 - Ver histórico")
    print("0 - Logout")
    return input("Escolha uma opção: ")

def fluxo_cadastro():
    print("\n--- Cadastro ---")
    nome = input("Nome: ")
    cpf = input("CPF: ")
    senha = input("Senha: ")
    if banco.cadastrar_usuario(nome, cpf, senha):
        print("Cadastro realizado com sucesso! Agora faça login.")
    else:
        print("Não foi possível cadastrar (CPF já existe?).")

def fluxo_login():
    print("\n--- Login ---")
    cpf = input("CPF: ")
    senha = input("Senha: ")
    usuario = banco.login(cpf, senha)
    if usuario:
        print(f"Login bem-sucedido. Bem-vindo(a), {usuario.nome}!")
        sessao_logada(usuario)
    else:
        print("CPF ou senha inválidos.")

def sessao_logada(usuario):
    while True:
        opcao = menu_logado(usuario)

        if opcao == "1":
            valor = float(input("Valor a depositar: R$ ").replace(",", "."))
            banco.depositar(usuario.id, valor)

        elif opcao == "2":
            valor = float(input("Valor a sacar: R$ ").replace(",", "."))
            banco.sacar(usuario.id, valor)

        elif opcao == "3":
            saldo = banco.consultar_saldo(usuario.id)
            print(f"Saldo atual: R$ {saldo:.2f}")

        elif opcao == "4":
            dados = banco.ver_dados(usuario.id)
            print(dados)

        elif opcao == "5":
            cpf_destino = input("CPF do destinatário: ")
            valor = float(input("Valor a transferir: R$ ").replace(",", "."))
            banco.transferir(usuario.id, cpf_destino, valor)

        elif opcao == "6":
            transacoes = banco.ver_historico(usuario.id)
            if transacoes:
                print("\n--- Histórico de transações ---")
                for tipo, valor, data in transacoes:
                    print(f"{data} | {tipo} | R$ {valor:.2f}")
            else:
                print("Nenhuma transação encontrada.")

        elif opcao == "0":
            print("Logout realizado. Até logo!")
            break

        else:
            print("Opção inválida.")

def main():
    criar_tabelas()
    while True:
        opcao = menu_inicial()
        if opcao == "1":
            fluxo_cadastro()
        elif opcao == "2":
            fluxo_login()
        elif opcao == "0":
            print("Encerrando o sistema. Até mais!")
            break
        else:
            print("Opção inválida.")

if __name__ == "__main__":
    main()