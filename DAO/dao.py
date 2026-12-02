import os
import pickle
from abc import ABC, abstractmethod
from pathlib import Path

# Os arquivos de dados ficam em <raiz do projeto>/dados, independente de onde o programa for executado.
PASTA_DADOS = Path(__file__).resolve().parent.parent / "dados"


class PersistenciaError(Exception):
    """Falha ao ler ou gravar um arquivo de dados."""
    pass


class _Pickler(pickle.Pickler):
    """Ao gravar, troca cada objeto de OUTRA entidade (ex.: o Paciente dentro de um Atendimento)
    por uma referência (nome da classe, uid), em vez de gravar uma cópia dele."""

    def __init__(self, arquivo, referencias: dict):
        super().__init__(arquivo)
        self.__referencias = referencias

    def persistent_id(self, obj):
        for classe, dao in self.__referencias.items():
            if isinstance(obj, classe):
                return (classe.__name__, dao.uid_de(obj))
        return None


class _Unpickler(pickle.Unpickler):
    """Ao ler, transforma a referência (nome da classe, uid) de volta no objeto original,
    buscando-o no DAO dono daquela entidade. Assim todos apontam para a MESMA instância."""

    def __init__(self, arquivo, referencias: dict):
        super().__init__(arquivo)
        self.__daos = {classe.__name__: dao for classe, dao in referencias.items()}

    def persistent_load(self, pid):
        nome_classe, uid = pid
        objeto = self.__daos[nome_classe].get(uid)
        if objeto is None:
            raise pickle.UnpicklingError(f"Referência inválida: {nome_classe} #{uid} não existe mais.")
        return objeto


class DAO(ABC):
    """DAO genérico: guarda os objetos de UMA entidade em UM arquivo.

    Cada objeto recebe um uid (inteiro) que nunca muda, mesmo que o CPF ou o nome sejam alterados.
    `referencias` diz quais outras entidades aparecem dentro dos objetos deste DAO,
    no formato {Classe: dao_da_classe}. Os DAOs referenciados precisam ser criados ANTES.
    """

    @abstractmethod
    def __init__(self, nome_arquivo: str, referencias: dict = None):
        self.__arquivo = PASTA_DADOS / nome_arquivo
        self.__referencias = referencias or {}
        self.__objetos = {}
        self.__proximo_uid = 1
        self.__carregar()

    def add(self, objeto) -> int:
        uid = self.__proximo_uid
        self.__proximo_uid += 1
        self.__objetos[uid] = objeto
        self.__salvar()
        return uid

    def update(self, objeto):
        """Regrava o arquivo. Chamar depois de modificar o objeto (ele já é alterado em memória)."""
        self.uid_de(objeto)  # garante que o objeto é deste DAO
        self.__salvar()

    def remove(self, objeto):
        del self.__objetos[self.uid_de(objeto)]
        self.__salvar()

    def get(self, uid: int):
        return self.__objetos.get(uid)

    def get_all(self) -> list:
        return list(self.__objetos.values())

    def uid_de(self, objeto) -> int:
        for uid, existente in self.__objetos.items():
            if existente is objeto:
                return uid
        raise ValueError(f"{type(objeto).__name__} não está registrado em {self.__arquivo.name}.")

    def __salvar(self):
        temporario = self.__arquivo.with_suffix(".tmp")
        try:
            self.__arquivo.parent.mkdir(parents=True, exist_ok=True)
            with open(temporario, "wb") as f:
                _Pickler(f, self.__referencias).dump(
                    {"proximo_uid": self.__proximo_uid, "objetos": self.__objetos})
            # troca atômica: nunca deixa o arquivo real pela metade
            os.replace(temporario, self.__arquivo)
        except (OSError, pickle.PicklingError) as erro:
            raise PersistenciaError(f"Não foi possível gravar {self.__arquivo.name}: {erro}") from erro

    def __carregar(self):
        if not self.__arquivo.exists() or self.__arquivo.stat().st_size == 0:
            return
        try:
            with open(self.__arquivo, "rb") as f:
                dados = _Unpickler(f, self.__referencias).load()
        except (OSError, pickle.UnpicklingError, EOFError, AttributeError, KeyError) as erro:
            raise PersistenciaError(f"Não foi possível ler {self.__arquivo.name}: {erro}") from erro
        self.__proximo_uid = dados["proximo_uid"]
        self.__objetos = dados["objetos"]
