# ==================================================================
#  CAIXA ELETRONICO - Simulador ATM com Log de Transacoes
#  Banco Delta-9 - Terminal de Auto-Atendimento
# ==================================================================

import os
import sqlite3
from datetime import datetime


# ---------- Cores ANSI --------------------------------------------
RESET = "\033[0m"
NEG = "\033[1m"
VRD = "\033[92m"
AMR = "\033[93m"
VML = "\033[91m"
CIA = "\033[96m"
MAG = "\033[95m"
CIN = "\033[90m"


BANCO = "caixa.db"
LIMITE_TENTATIVAS = 3
CEDULAS = [100, 50, 20, 10, 5, 2, 1]


# ---------- Terminal ----------------------------------------------
def preparar_terminal():
    os.system("")
    os.system("cls")


def limpar_tela():
    os.system("cls")


def banner():
    print(CIA + "   ____    _    ___ __  __    _      ____    ___  " + RESET)
    print(CIA + "  / ___|  / \\  |_ _|  \\/  |  / \\    |  _ \\  / _ \\ " + RESET)
    print(CIA + " | |     / _ \\  | || |\\/| | / _ \\   | | | || | | |" + RESET)
    print(CIA + " | |___ / ___ \\ | || |  | |/ ___ \\  | |_| || |_| |" + RESET)
    print(CIA + "  \\____/_/   \\_\\___|_|  |_/_/   \\_\\ |____/  \\___/ " + RESET)
    print(MAG + "  Caixa Eletronico Delta-9  -  Terminal v1.0" + RESET)
    print(CIN + "  ----------------------------------------------------" + RESET)


# ---------- Banco de Dados ----------------------------------------
def conectar():
    return sqlite3.connect(BANCO)


def inicializar_banco():
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS contas ("
        " numero INTEGER PRIMARY KEY,"
        " titular TEXT NOT NULL,"
        " senha TEXT NOT NULL,"
        " saldo REAL NOT NULL DEFAULT 0,"
        " tentativas INTEGER NOT NULL DEFAULT 0,"
        " bloqueada INTEGER NOT NULL DEFAULT 0)"
    )
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS transacoes ("
        " id INTEGER PRIMARY KEY AUTOINCREMENT,"
        " conta INTEGER NOT NULL,"
        " tipo TEXT NOT NULL,"
        " valor REAL NOT NULL,"
        " conta_destino INTEGER,"
        " data_hora TEXT NOT NULL,"
        " FOREIGN KEY (conta) REFERENCES contas(numero))"
    )
    cursor.execute("SELECT COUNT(*) FROM contas")
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO contas (numero, titular, senha, saldo)"
            " VALUES (?, ?, ?, ?)",
            (1001, "Lucia Pereira", "1234", 500.00)
        )
        cursor.execute(
            "INSERT INTO contas (numero, titular, senha, saldo)"
            " VALUES (?, ?, ?, ?)",
            (1002, "Carlos Silva", "4321", 1500.00)
        )
    conexao.commit()
    conexao.close()


def buscar_conta(numero):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute(
        "SELECT numero, titular, senha, saldo, tentativas, bloqueada"
        " FROM contas WHERE numero = ?", (numero,)
    )
    linha = cursor.fetchone()
    conexao.close()
    return linha


def atualizar_saldo(numero, novo_saldo):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute(
        "UPDATE contas SET saldo = ? WHERE numero = ?",
        (novo_saldo, numero)
    )
    conexao.commit()
    conexao.close()


def incrementar_tentativas(numero):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute(
        "UPDATE contas SET tentativas = tentativas + 1 WHERE numero = ?",
        (numero,)
    )
    cursor.execute(
        "SELECT tentativas FROM contas WHERE numero = ?", (numero,)
    )
    tentativas = cursor.fetchone()[0]
    if tentativas >= LIMITE_TENTATIVAS:
        cursor.execute(
            "UPDATE contas SET bloqueada = 1 WHERE numero = ?", (numero,)
        )
    conexao.commit()
    conexao.close()
    return tentativas


def zerar_tentativas(numero):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute(
        "UPDATE contas SET tentativas = 0 WHERE numero = ?", (numero,)
    )
    conexao.commit()
    conexao.close()


def registrar_transacao(conta, tipo, valor, conta_destino=None):
    conexao = conectar()
    cursor = conexao.cursor()
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO transacoes (conta, tipo, valor, conta_destino, data_hora)"
        " VALUES (?, ?, ?, ?, ?)",
        (conta, tipo, valor, conta_destino, agora)
    )
    conexao.commit()
    conexao.close()


def listar_transacoes(numero):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute(
        "SELECT tipo, valor, conta_destino, data_hora FROM transacoes"
        " WHERE conta = ? ORDER BY id DESC LIMIT 20", (numero,)
    )
    linhas = cursor.fetchall()
    conexao.close()
    return linhas


# ---------- Entradas ----------------------------------------------
def ler_inteiro_positivo(mensagem):
    valor = int(input(mensagem))
    while valor <= 0:
        print(VML + "  [ERRO] Valor invalido. Digite um inteiro maior que zero." + RESET)
        valor = int(input(mensagem))
    return valor


def ler_valor_monetario(mensagem):
    valor = float(input(mensagem))
    while valor <= 0:
        print(VML + "  [ERRO] Valor deve ser maior que zero." + RESET)
        valor = float(input(mensagem))
    return valor


# ---------- Autenticacao ------------------------------------------
def autenticar():
    print()
    numero = ler_inteiro_positivo("  Informe o numero da conta: ")
    conta = buscar_conta(numero)
    if conta is None:
        print(VML + "  [ERRO] Conta nao encontrada." + RESET)
        return None
    if conta[5] == 1:
        print(VML + NEG + "  [BLOQUEADA] Conta bloqueada por excesso de tentativas." + RESET)
        print(CIN + "  Procure a agencia para desbloqueio." + RESET)
        return None

    tentativas_restantes = LIMITE_TENTATIVAS - conta[4]
    while tentativas_restantes > 0:
        senha = input("  Senha: ")
        if senha == conta[2]:
            zerar_tentativas(numero)
            print(VRD + NEG + "  Acesso autorizado. Bem-vindo(a), "
                  + conta[1] + "!" + RESET)
            return conta[0]
        usadas = incrementar_tentativas(numero)
        tentativas_restantes = LIMITE_TENTATIVAS - usadas
        if tentativas_restantes > 0:
            print(AMR + "  [ERRO] Senha incorreta. Tentativas restantes: "
                  + str(tentativas_restantes) + RESET)
        else:
            print(VML + NEG + "  [BLOQUEADA] Conta bloqueada por seguranca." + RESET)
    return None


# ---------- Operacoes ---------------------------------------------
def consultar_saldo(numero):
    conta = buscar_conta(numero)
    print()
    print(CIA + NEG + "  Saldo atual: R$ " + format(conta[3], ".2f") + RESET)


def depositar(numero):
    print()
    valor = ler_valor_monetario("  Valor do deposito (R$): ")
    conta = buscar_conta(numero)
    novo = conta[3] + valor
    atualizar_saldo(numero, novo)
    registrar_transacao(numero, "DEPOSITO", valor)
    print(VRD + "  Deposito de R$ " + format(valor, ".2f")
          + " realizado." + RESET)
    print(CIN + "  Novo saldo: R$ " + format(novo, ".2f") + RESET)


def calcular_cedulas(valor):
    restante = int(valor)
    distribuicao = []
    for nota in CEDULAS:
        qtd = restante // nota
        if qtd > 0:
            distribuicao.append((nota, qtd))
            restante = restante - (qtd * nota)
    return distribuicao, restante


def sacar(numero):
    print()
    valor = ler_valor_monetario("  Valor do saque (R$): ")
    if valor != int(valor):
        print(VML + "  [ERRO] Saques apenas em valores inteiros." + RESET)
        return
    conta = buscar_conta(numero)
    if valor > conta[3]:
        print(VML + NEG + "  [ERRO] Saldo insuficiente." + RESET)
        print(CIN + "  Saldo disponivel: R$ "
              + format(conta[3], ".2f") + RESET)
        return
    distribuicao, sobra = calcular_cedulas(valor)
    if sobra > 0:
        print(VML + "  [ERRO] Valor nao pode ser composto pelas cedulas disponiveis." + RESET)
        return
    novo = conta[3] - valor
    atualizar_saldo(numero, novo)
    registrar_transacao(numero, "SAQUE", valor)
    print(VRD + "  Saque de R$ " + format(valor, ".2f")
          + " autorizado." + RESET)
    print(CIN + "  Cedulas dispensadas:" + RESET)
    for nota, qtd in distribuicao:
        print("    " + str(qtd) + " x R$ " + str(nota))
    print(CIN + "  Novo saldo: R$ " + format(novo, ".2f") + RESET)


def transferir(numero):
    print()
    destino = ler_inteiro_positivo("  Numero da conta destino: ")
    if destino == numero:
        print(VML + "  [ERRO] Conta destino deve ser diferente da origem." + RESET)
        return
    conta_destino = buscar_conta(destino)
    if conta_destino is None:
        print(VML + "  [ERRO] Conta destino nao existe." + RESET)
        return
    valor = ler_valor_monetario("  Valor da transferencia (R$): ")
    origem = buscar_conta(numero)
    if valor > origem[3]:
        print(VML + NEG + "  [ERRO] Saldo insuficiente." + RESET)
        return
    atualizar_saldo(numero, origem[3] - valor)
    atualizar_saldo(destino, conta_destino[3] + valor)
    registrar_transacao(numero, "TRANSFERENCIA-ENVIADA", valor, destino)
    registrar_transacao(destino, "TRANSFERENCIA-RECEBIDA", valor, numero)
    print(VRD + "  Transferencia de R$ " + format(valor, ".2f")
          + " enviada para " + conta_destino[1] + "." + RESET)


def historico(numero):
    print()
    print(CIA + NEG + "  HISTORICO DE TRANSACOES (ultimas 20)" + RESET)
    print(CIN + "  ----------------------------------------------------" + RESET)
    linhas = listar_transacoes(numero)
    if len(linhas) == 0:
        print(CIN + "  Nenhuma transacao registrada." + RESET)
        return
    for tipo, valor, destino, data in linhas:
        info = "  " + data + "  |  " + tipo.ljust(24) + "  R$ " + format(valor, ".2f")
        if destino is not None:
            info = info + "  -> " + str(destino)
        if "SAQUE" in tipo or "ENVIADA" in tipo:
            print(VML + info + RESET)
        else:
            print(VRD + info + RESET)


# ---------- Menu --------------------------------------------------
def menu(numero):
    opcao = -1
    while opcao != 0:
        print()
        print(CIA + NEG + "  ============== MENU PRINCIPAL ==============" + RESET)
        print("    1 - Consultar saldo")
        print("    2 - Depositar")
        print("    3 - Sacar")
        print("    4 - Transferir")
        print("    5 - Historico de transacoes")
        print("    0 - Encerrar sessao")
        print(CIA + NEG + "  ============================================" + RESET)
        opcao = int(input("  Opcao: "))
        if opcao == 1:
            consultar_saldo(numero)
        elif opcao == 2:
            depositar(numero)
        elif opcao == 3:
            sacar(numero)
        elif opcao == 4:
            transferir(numero)
        elif opcao == 5:
            historico(numero)
        elif opcao == 0:
            print(MAG + NEG + "  Sessao encerrada. Retire seu cartao." + RESET)
        else:
            print(VML + "  [ERRO] Opcao invalida." + RESET)


def main():
    preparar_terminal()
    banner()
    inicializar_banco()
    numero = autenticar()
    if numero is not None:
        menu(numero)


main()