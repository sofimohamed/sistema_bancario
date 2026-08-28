"""
database.py
Resposável por conectar ao banco de dados SQLite e criar as tabelas do sistema.
"""
import sqlite3


NOME_BANCO = "banco.db"

def conectar():
    """Abre e retorna uma conexão com o banco de dados SQLite."""
    conexao = sqlite3.connect(NOME_BANCO)
    return conexao

def criar_tabelas():
    """Cria as tabelas do sistema (usuarios e transacoes), caso ainda não existam"""
    conexao = conectar()
    cursor = conexao.cursor()
    # Tabela de usuários - cpf é UNIQUE porque cada CPF só pode ter um cadastro
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            cpf TEXT NOT NULL UNIQUE,
            senha TEXT NOT NULL,
            saldo REAL NOT NULL DEFAULT 0
        )
    """)       

    # Tabela de transações - histórico de depósitos, saques e transferências
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER NOT NULL,
            tipo TEXT NOT NULL,
            valor REAL NOT NULL,
            data TEXT NOT NULL,
            FOREIGN KEY (usuario_id) REFERENCES usuarios (id) -- garante que toda transação pertence a um usuário existente
        )

    """)

    conexao.commit()
    conexao.close()

# Este bloco só roda se você executar "python database.py" diretamente
# (não roda quando este arquivo for importado por outro, como main.py)
if __name__=="__main__":
    criar_tabelas()
    print("Banco de dados e tabelas criados com sucesso!")