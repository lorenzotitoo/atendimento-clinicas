import FreeSimpleGUI as sg
from View.LimiteJanela import LimiteJanela


class LimiteSistema:
    PAINEL = "sistema"

    def __init__(self):
        self.__janela = LimiteJanela.instancia()
        self.__janela.registrar_painel(self.PAINEL, [
            [sg.Text("Bem-vindo ao Sistema da Clínica.", font=("Helvetica", 13))],
            [sg.Text("Escolha uma opção no menu à esquerda.")]])

    def limite_opcoes(self) -> int:
        pendente = self.__janela.consumir_pendente()
        if pendente is not None:
            return pendente
        if self.__janela.fechada:
            return 0
        self.__janela.mostrar_painel(self.PAINEL, "Início", base=True)
        while True:
            self.__janela.ler_evento()
            pendente = self.__janela.consumir_pendente()
            if pendente is not None:
                return pendente
            if self.__janela.fechada:
                return 0

    def limite_mensagem(self, mensagem: str):
        self.__janela.mensagem(mensagem)