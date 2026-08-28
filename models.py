import hashlib
from datetime import datetime
from database import conectar

def hash_senha(senha):
    return hashlib.sha256(senha.encode()).hexdigest()

def validar_cpf(cpf):
    cpf_limpo = cpf.replace(".", "").replace("-", "")
    if len(cpf_limpo) == 11 and cpf_limpo.isdigit():
        return True
    else:
        return False

class Usuario:
    def __init__(self, id, nome, cpf, saldo):
        self.id = id
        self.nome = nome
        self.cpf = cpf
        self.saldo = saldo
    def __str__(self):
        return f"Conta {self.id} | {self.nome} | CPF: {self.cpf} | Saldo: R$ {self.saldo:.2f}"
    
class Banco:
    def cadastrar_usuario(self, nome, cpf, senha):
        if not validar_cpf(cpf):
            print("CPF inválido. Use 11 dígitos numéricos.")
            return False
        conexao = conectar()
        cursor = conexao.cursor()
        try:
            senha_hash = hash_senha(senha)
            cursor.execute(
                "INSERT INTO usuarios (nome, cpf, senha, saldo) VALUES (?,?,?,0)",
                (nome, cpf, senha_hash)
            )
            conexao.commit()
            return True
        except Exception as erro:
            print(f"Erro ao cadastrar: {erro}")
            return False
        finally:
            conexao.close()
    def login (self, cpf, senha):
        conexao = conectar ()
        cursor = conexao.cursor() 
        senha_hash = hash_senha(senha)
        cursor.execute(
            "SELECT id, nome, cpf, saldo FROM usuarios WHERE cpf = ? AND senha = ?" , 
            (cpf, senha_hash)
        )
        linha = cursor.fetchone()
        conexao.close()
        if linha:
            return Usuario (id=linha[0], nome=linha[1], cpf=linha[2], saldo=linha[3])
        return None

    def depositar(self, usuario_id, valor):
        if valor <= 0:
            print("O valor do depósito deve ser maior de zero.")
            return False
        conexao = conectar()
        cursor = conexao.cursor()
        cursor.execute(
            "UPDATE usuarios SET saldo = saldo + ? WHERE id = ?" ,
            (valor, usuario_id)
        )
        self._registrar_transacao(cursor, usuario_id, "deposito", valor)
        conexao.commit()
        conexao.close()
        return True

    def sacar (self, usuario_id, valor):
        if valor <= 0:
           print("O valor do saque deve ser maior que zero.")
           return False
        conexao = conectar()
        cursor = conexao.cursor()
        cursor.execute("SELECT saldo FROM usuarios WHERE id = ?", (usuario_id,))
        saldo_atual = cursor.fetchone()[0]
        if saldo_atual >= valor:
            cursor.execute(
                "UPDATE usuarios SET saldo = saldo - ? WHERE id = ?",
                (valor, usuario_id)
            )
            self._registrar_transacao(cursor, usuario_id, "saque", valor)
            conexao.commit()
            conexao.close()
            return True
        else:
            print("Saldo insuficiente para realizar o saque.")
            conexao.close()
            return False

    def consultar_saldo (self, usuario_id):
        conexao = conectar()
        cursor = conexao.cursor()
        cursor.execute("SELECT saldo FROM usuarios WHERE id = ?",(usuario_id,))
        linha = cursor.fetchone()
        conexao.close()
        return linha[0] if linha else None

    def ver_dados(self, usuario_id):
         conexao = conectar()
         cursor = conexao.cursor()
         cursor.execute("SELECT id, nome, cpf, saldo FROM usuarios WHERE id = ?",(usuario_id,))
         linha = cursor.fetchone()
         conexao.close()
         return Usuario(id=linha[0], nome=linha[1], cpf=linha[2], saldo=linha[3])

    def transferir(self, usuario_id_origem, cpf_destino, valor):
        if valor <= 0:
            print("O valor da transferência deve ser maior que zero.")
            return False
        conexao = conectar()
        cursor = conexao.cursor()

        cursor.execute("SELECT id FROM usuarios WHERE cpf = ?", (cpf_destino,))
        destino = cursor.fetchone()
        if not destino:
            print("Usuário de destino não encontrado.")
            conexao.close()
            return False

        usuario_id_destino = destino[0]
        cursor.execute("SELECT saldo FROM usuarios WHERE id = ?", (usuario_id_origem,))
        saldo_origem = cursor.fetchone()[0]

        if saldo_origem < valor:
            print("Saldo insuficiente para realizar a transferência.")
            conexao.close()
            return False
        cursor.execute("UPDATE usuarios SET saldo = saldo - ? WHERE id = ?", (valor, usuario_id_origem))
        cursor.execute("UPDATE usuarios SET saldo = saldo + ? WHERE id = ?", (valor, usuario_id_destino))
        self._registrar_transacao(cursor, usuario_id_origem, "transferencia_enviada", valor)
        self._registrar_transacao(cursor, usuario_id_destino, "transferencia_recebida", valor)
        conexao.commit()
        conexao.close()
        return True
    
    def ver_historico(self, usuario_id):
        conexao = conectar()
        cursor = conexao.cursor()
        cursor.execute(
            "SELECT tipo, valor, data FROM transacoes WHERE usuario_id = ? ORDER BY data DESC",
            (usuario_id,)
        )
        transacoes = cursor.fetchall()
        conexao.close()
        return transacoes
    
    def _registrar_transacao(self, cursor, usuario_id, tipo, valor):
        data_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(
            "INSERT INTO transacoes (usuario_id, tipo, valor, data) VALUES (?, ?, ?, ?)",
            (usuario_id, tipo, valor, data_hora)
        )