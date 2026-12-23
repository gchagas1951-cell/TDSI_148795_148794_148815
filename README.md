# PyVault: Cofre Digital em CLI

Cofre digital em linha de comandos, desenvolvido em Python, onde vários utilizadores podem guardar notas privadas cifradas.

Projeto Final de Fundamentos de Programação (2026/2027, 1.º semestre), da licenciatura em Tecnologias Digitais e Segurança de Informação, ISCTE Sintra.

## Funcionalidades

- **Registo:** cria uma conta com username e password, se o username ainda não existir.
- **Login:** dá acesso à área privada. Três tentativas erradas seguidas bloqueiam o login durante 30 segundos.
- **Criar notas:** cada nota tem um título e um conteúdo.
- **Listar notas:** mostra todas as notas de quem iniciou sessão, decifradas no momento.
- **Logout:** volta ao menu principal sem fechar o programa.

As contas e as notas ficam no ficheiro `data/cofre.json`, que é lido quando o programa arranca. Se o ficheiro não existir, é criado no primeiro registo.

## Como executar

1. Instalar a biblioteca `cryptography` (é preciso ter o Python 3 instalado):

   ```
   py -m pip install cryptography
   ```

2. Num terminal, na pasta do projeto (a que contém `src` e `data`), iniciar o programa:

   ```
   py src/main.py
   ```

Se o comando `py` não existir, usar `python` (ou `python3`, em macOS e Linux). O programa foi testado em Windows 11 com Python 3.14.

## Menus

```
========================================
       PYVAULT: COFRE DIGITAL CLI
========================================
--- MENU PRINCIPAL ---
1. Registo de Utilizador
2. Iniciar Sessão (Login)
0. Sair do Programa
========================================
```

Depois do login:

```
========================================
       PYVAULT: COFRE DIGITAL CLI
========================================
--- ÁREA AUTENTICADA (ana) ---
1. Criar Nova Nota Secreta
2. Listar e Decifrar Notas
3. Terminar Sessão (Logout)
========================================
```

A password é pedida outra vez para criar e para listar notas, porque é a partir dela que se calcula a chave de cifragem.

## Segurança

- **Passwords:** nunca são gravadas. No lugar delas ficam a hash SHA-256 e um salt aleatório, diferente para cada utilizador.
- **Notas:** o título e o conteúdo são cifrados com Fernet, com uma chave calculada a partir da password e do salt.
- **Ecrã:** a password não aparece enquanto é escrita, e a mensagem de login falhado não diz se o erro está no username ou na password.

## Estrutura do projeto

```
pyvault-cofre-digital/
├── src/
│   ├── main.py             menus, registo, login, notas e gravação dos dados
│   ├── nota.py             classe Nota
│   ├── utilizador.py       classe Utilizador
│   ├── segurancaHelper.py  hash, cifragem e leitura da password
│   └── gestorThreads.py    temporizador do bloqueio e limpeza do ecrã
└── data/
    └── cofre.json          contas e notas cifradas
```

Os módulos `segurancaHelper.py` e `gestorThreads.py` foram fornecidos com o enunciado.
