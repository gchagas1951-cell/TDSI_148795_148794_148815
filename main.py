"""PyVault - Cofre Digital em CLI

Ficheiro principal: menus, registo, login, notas secretas e gravação no cofre.json.
A cifragem está em segurancaHelper.py e o temporizador de bloqueio em gestorThreads.py.
"""

import json
import os
import time

from cryptography.fernet import InvalidToken

from gestorThreads import TemporizadorBloqueio, limpar_ecra
from nota import Nota
from segurancaHelper import (
    cifrar_para_utilizador,
    criar_hash_password,
    decifrar_para_utilizador,
    pedir_password_com_asteriscos,
    verificar_password,
)
from utilizador import Utilizador, criarUtilizadorDeDict



PASTA_PROJETO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_DADOS = os.path.join(PASTA_PROJETO, "data")
CAMINHO_COFRE = os.path.join(PASTA_DADOS, "cofre.json")

MAX_TENTATIVAS = 3
SEGUNDOS_BLOQUEIO = 30
LARGURA_MENU = 40


MENU_PRINCIPAL = [
    ["1", "Registo de Utilizador"],
    ["2", "Iniciar Sessão (Login)"],
    ["0", "Sair do Programa"],
]
MENU_COFRE = [
    ["1", "Criar Nova Nota Secreta"],
    ["2", "Listar e Decifrar Notas"],
    ["3", "Terminar Sessão (Logout)"],
]




def mostrarMenu(titulo, opcoes):
    """Limpa o ecrã e mostra o cabeçalho e as opções de um menu."""
    limpar_ecra()
    print("=" * LARGURA_MENU)
    print("PYVAULT: COFRE DIGITAL CLI".center(LARGURA_MENU))
    print("=" * LARGURA_MENU)
    print(f"--- {titulo} ---")
    for numero, descricao in opcoes:
        print(f"{numero}. {descricao}")
    print("=" * LARGURA_MENU)


def pausar():
    """Espera pelo Enter, para o utilizador ter tempo de ler as mensagens."""
    input("Pressione Enter para continuar...")




def carregarDados():
    """Lê o cofre.json e devolve o dicionário principal.

    Se o ficheiro não existir, estiver vazio ou corrompido, devolve um cofre vazio.
    Se existir mas não puder ser lido, devolve None (para não gravar por cima dele).
    """
    if not os.path.exists(CAMINHO_COFRE) or os.path.getsize(CAMINHO_COFRE) == 0:
        return {"utilizadores": {}}

    try:
        with open(CAMINHO_COFRE, "r", encoding="utf-8") as ficheiro:
            dados = json.load(ficheiro)

        
        for username, registo in dados["utilizadores"].items():
            criarUtilizadorDeDict(username, registo)
        return dados

    except OSError as erro:
        print(f"[ERRO] Não foi possível ler o cofre: {erro}")
        pausar()
        return None
    except (ValueError, KeyError, TypeError, AttributeError):
        print("[AVISO] O ficheiro cofre.json está corrompido e vai ser substituído por um cofre vazio.")
        pausar()
        return {"utilizadores": {}}


def guardarDados(dados):
    """Grava o dicionário principal no cofre.json. Devolve True se correu bem."""
    try:
        os.makedirs(PASTA_DADOS, exist_ok=True)
        
        texto = json.dumps(dados, indent=4, ensure_ascii=False)
        with open(CAMINHO_COFRE, "w", encoding="utf-8") as ficheiro:
            ficheiro.write(texto)
        return True
    except OSError as erro:
        print(f"[ERRO] Não foi possível guardar o cofre: {erro}")
        return False




def registarUtilizador(dados):
    """Cria uma conta nova, guardando apenas a hash e o salt da password (RF1)."""
    print("\n--- REGISTO DE UTILIZADOR ---")
    username = input("Escolha um username: ").strip()

    if username == "":
        print("[ERRO] O username não pode ficar vazio.")
        return
    if username in dados["utilizadores"]:
        print(f"[ERRO] O username '{username}' já se encontra registado.")
        return

    password = pedir_password_com_asteriscos("Escolha uma password: ")
    if password == "":
        print("[ERRO] A password não pode ficar vazia.")
        return

    hash_password, salt = criar_hash_password(password)
    utilizador = Utilizador(username, hash_password, salt)
    dados["utilizadores"][username] = utilizador.to_dict()

    if guardarDados(dados):
        print(f"\n[SUCESSO] Utilizador '{username}' registado com sucesso!")
    else:
        del dados["utilizadores"][username]


def passwordCorreta(dados, username, password):
    """Compara a password com a hash e o salt guardados no cofre (RF2)."""
    if username not in dados["utilizadores"]:
        return False
    registo = dados["utilizadores"][username]
    return verificar_password(password, registo["hash_password"], registo["salt"])


def autenticarUtilizador(dados, bloqueio):
    """Faz uma tentativa de login. Devolve o username, ou None se falhar.

    À terceira falha consecutiva ativa o bloqueio de 30 segundos (RF3).
    """
    print("\n--- INICIAR SESSÃO ---")

    if bloqueio.esta_bloqueado():
        print("[BLOQUEIO] O sistema está temporariamente bloqueado. Tente mais tarde.")
        return None

    username = input("Username: ").strip()
    password = pedir_password_com_asteriscos("Password: ")

    if passwordCorreta(dados, username, password):
        bloqueio.tentativas_falhadas = 0
        print(f"\n[SUCESSO] Bem-vindo, {username}!")
        return username

    
    print("[ERRO] Utilizador ou password incorretos.")
    bloqueio.tentativas_falhadas += 1

    if bloqueio.tentativas_falhadas >= MAX_TENTATIVAS:
        bloqueio.tentativas_falhadas = 0
        bloqueio.iniciar_bloqueio(SEGUNDOS_BLOQUEIO)
    return None


def confirmarPassword(dados, username, acao):
    """Volta a pedir a password, que é necessária para cifrar e decifrar as notas.

    Devolve-a se estiver correta, ou None se estiver errada: uma nota cifrada com
    a password errada nunca mais podia ser decifrada.
    """
    password = pedir_password_com_asteriscos(f"Confirme a sua password para {acao} a nota: ")

    if passwordCorreta(dados, username, password):
        return password

    print("[ERRO] Password incorreta.")
    return None




def adicionarNota(dados, username, password):
    """Pede o título e o conteúdo, cifra ambos e guarda a nota no cofre (RF4)."""
    print("\n--- CRIAR NOVA NOTA ---")
    titulo = input("Título da nota: ")
    if titulo.strip() == "":
        print("[ERRO] O título não pode ficar vazio.")
        return

    conteudo = input("Conteúdo secreto: ")
    if conteudo.strip() == "":
        print("[ERRO] O conteúdo não pode ficar vazio.")
        return

    registo = dados["utilizadores"][username]
    nota = Nota(
        cifrar_para_utilizador(titulo, password, registo),
        cifrar_para_utilizador(conteudo, password, registo),
    )

    utilizador = criarUtilizadorDeDict(username, registo)
    utilizador.adicionarNota(nota)
    dados["utilizadores"][username] = utilizador.to_dict()

    if guardarDados(dados):
        print("\n[SUCESSO] Nota criada e cifrada com sucesso!")
    else:
        dados["utilizadores"][username] = registo


def listarNotas(dados, username, password):
    """Decifra e mostra todas as notas do utilizador (RF5)."""
    print("\n--- AS MINHAS NOTAS ---")
    registo = dados["utilizadores"][username]
    notas = criarUtilizadorDeDict(username, registo).get_notas()

    if len(notas) == 0:
        print("[INFO] Não tem notas guardadas.\n")
        return

    for numero, nota in enumerate(notas, start=1):
        try:
            titulo = decifrar_para_utilizador(nota.get_titulo_cifrado(), password, registo)
            conteudo = decifrar_para_utilizador(nota.get_conteudo_cifrado(), password, registo)
            print(f"\n{numero}. Título: {titulo}")
            print(f"   Conteúdo: {conteudo}")
        except InvalidToken:
            print(f"\n{numero}. [AVISO] Nota danificada, não pode ser decifrada: {nota}")
        print("-" * 30)
    print()




def menuCofre(dados, username):
    """Ciclo do menu privado. Termina com o logout e volta ao menu principal (RF6)."""
    sessao_ativa = True

    while sessao_ativa:
        mostrarMenu(f"ÁREA AUTENTICADA ({username})", MENU_COFRE)
        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            password = confirmarPassword(dados, username, "cifrar")
            if password is not None:
                adicionarNota(dados, username, password)
        elif opcao == "2":
            password = confirmarPassword(dados, username, "decifrar")
            if password is not None:
                listarNotas(dados, username, password)
        elif opcao == "3":
            print("\nA terminar sessão...")
            time.sleep(0.5)  
            sessao_ativa = False
        else:
            print("[ERRO] Opção inválida. Escolha 1, 2 ou 3.")
        if sessao_ativa:
            pausar()


def main():
    """Ciclo do menu principal. Ao sair, chama sempre parar_forcado() do temporizador (RNF4)."""
    bloqueio = TemporizadorBloqueio()
    bloqueio.tentativas_falhadas = 0  

    try:
        dados = carregarDados()
        programa_ativo = dados is not None

        while programa_ativo:
            mostrarMenu("MENU PRINCIPAL", MENU_PRINCIPAL)
            opcao = input("Escolha uma opção: ").strip()

            if opcao == "1":
                registarUtilizador(dados)
                pausar()
            elif opcao == "2":
                username = autenticarUtilizador(dados, bloqueio)
                pausar()
                if username is not None:
                    menuCofre(dados, username)
            elif opcao == "0":
                print("\nA sair do programa...")
                programa_ativo = False
            else:
                print("[ERRO] Opção inválida. Escolha 1, 2 ou 0.")
                pausar()

    except (KeyboardInterrupt, EOFError):
        print("\n\n[AVISO] Programa interrompido pelo utilizador.")
    finally:
        bloqueio.parar_forcado()


if __name__ == "__main__":
    main()
