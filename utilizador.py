"""Classe Utilizador: uma conta registada e a respetiva coleção de notas."""

from nota import Nota, criarNotaDeDict


class Utilizador:

    def __init__(self, username, hashPassword, salt):
        # Usa os setters para que os valores iniciais também sejam validados
        self.set_username(username)
        self.set_hashPassword(hashPassword)
        self.set_salt(salt)
        self._notas = []  # lista de objetos do tipo Nota

    # ---------- Getters e setters ----------

    def get_username(self):
        return self._username

    def set_username(self, novo_username):
        if not isinstance(novo_username, str) or novo_username == "":
            raise ValueError("O username tem de ser um texto não vazio.")
        self._username = novo_username

    def get_hashPassword(self):
        return self._hashPassword

    def set_hashPassword(self, nova_hash):
        if not isinstance(nova_hash, str) or nova_hash == "":
            raise ValueError("A hash da password tem de ser um texto não vazio.")
        self._hashPassword = nova_hash

    def get_salt(self):
        return self._salt

    def set_salt(self, novo_salt):
        if not isinstance(novo_salt, str) or novo_salt == "":
            raise ValueError("O salt tem de ser um texto não vazio.")
        self._salt = novo_salt

    def get_notas(self):
        # Devolve uma cópia da lista: só adicionarNota() pode alterar a coleção
        return self._notas.copy()

    # ---------- Operações ----------

    def adicionarNota(self, nota):
        if not isinstance(nota, Nota):
            raise TypeError("Só podem ser adicionados objetos do tipo Nota.")
        self._notas.append(nota)

    # ---------- Representação e conversão ----------

    def __str__(self):
        return f"Utilizador: {self._username} | Notas guardadas: {len(self._notas)}"

    def to_dict(self):
        """Converte o utilizador no dicionário que é gravado no cofre.json.

        O username não é incluído porque já é a chave do registo no dicionário principal.
        """
        notas = []
        for nota in self._notas:
            notas.append(nota.to_dict())

        return {
            "hash_password": self._hashPassword,
            "salt": self._salt,
            "notas": notas
        }


def criarUtilizadorDeDict(username, registo):
    """Faz o inverso de to_dict(): cria um objeto Utilizador a partir do registo lido do JSON."""
    utilizador = Utilizador(username, registo["hash_password"], registo["salt"])
    for registo_nota in registo["notas"]:
        utilizador.adicionarNota(criarNotaDeDict(registo_nota))
    return utilizador
