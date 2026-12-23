"""Classe Nota: uma nota secreta do cofre, com o título e o conteúdo já cifrados."""


class Nota:

    def __init__(self, titulo_cifrado, conteudo_cifrado):
        # Usa os setters para que os valores iniciais também sejam validados
        self.set_titulo_cifrado(titulo_cifrado)
        self.set_conteudo_cifrado(conteudo_cifrado)

    # ---------- Getters e setters ----------

    def get_titulo_cifrado(self):
        return self._titulo_cifrado

    def set_titulo_cifrado(self, novo_titulo):
        if not isinstance(novo_titulo, str) or novo_titulo == "":
            raise ValueError("O título cifrado tem de ser um texto não vazio.")
        self._titulo_cifrado = novo_titulo

    def get_conteudo_cifrado(self):
        return self._conteudo_cifrado

    def set_conteudo_cifrado(self, novo_conteudo):
        if not isinstance(novo_conteudo, str) or novo_conteudo == "":
            raise ValueError("O conteúdo cifrado tem de ser um texto não vazio.")
        self._conteudo_cifrado = novo_conteudo

    # ---------- Representação e conversão ----------

    def __str__(self):
        # Mostra só o início dos textos cifrados: nunca revela o segredo
        return (f"Nota cifrada (título: {self._titulo_cifrado[:20]}..., "
                f"conteúdo: {self._conteudo_cifrado[:20]}...)")

    def to_dict(self):
        """Converte a nota no dicionário que é gravado no cofre.json."""
        return {
            "titulo_cifrado": self._titulo_cifrado,
            "conteudo_cifrado": self._conteudo_cifrado
        }


def criarNotaDeDict(registo):
    """Faz o inverso de to_dict(): cria um objeto Nota a partir do dicionário lido do JSON."""
    return Nota(registo["titulo_cifrado"], registo["conteudo_cifrado"])
