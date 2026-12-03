import FreeSimpleGUI as sg
from Model.clinica import Clinica
from Model.atendimento import Atendimento
from Model.procedimento import Procedimento
from View.LimiteJanela import LimiteJanela, botao_opcao, tabela


class LimiteRelatorio:
    PAINEL = "relatorio"
    SUBTITULO = "relatorio.subtitulo"

    def __init__(self):
        self.__janela = LimiteJanela.instancia()
        P = self.PAINEL
        self.__janela.registrar_painel(P, [
            [botao_opcao(P, 1, "Clínicas"), botao_opcao(P, 2, "Atendimentos"),
             botao_opcao(P, 3, "Proc. realizados"), botao_opcao(P, 4, "Proc. por valor"),
             sg.Button("Voltar", key=f"{P}.voltar", size=(14, 1))],
            [sg.HorizontalSeparator()],
            [sg.Text("", key=self.SUBTITULO, font=("Helvetica", 12, "bold"), size=(70, 1))],
            [sg.pin(tabela(f"{P}.tab1", ["Pos.", "Clínica", "Atendimentos"],
                           [6, 40, 14], visivel=False))],
            [sg.pin(tabela(f"{P}.tab2", ["Pos.", "ID", "Paciente", "Clínica", "Data", "Valor"],
                           [6, 6, 26, 26, 12, 14], visivel=False))],
            [sg.pin(tabela(f"{P}.tab3", ["Pos.", "Procedimento", "Vezes"],
                           [6, 50, 10], visivel=False))],
            [sg.pin(tabela(f"{P}.tab4", ["Pos.", "Procedimento", "Custo", "Profissional"],
                           [6, 36, 14, 28], visivel=False))]])

    def limite_opcoes(self) -> int:
        opcao = self.__janela.ler_opcao(self.PAINEL, "Relatórios")
        if opcao != 0:
            for n in range(1, 5):
                self.__janela.atualizar(f"{self.PAINEL}.tab{n}", values=[], visible=False)
            self.__janela.atualizar(self.SUBTITULO, value="")
        return opcao

    def __exibir(self, numero: int, subtitulo: str, linhas: list, vazio: str):
        for n in range(1, 5):
            self.__janela.atualizar(f"{self.PAINEL}.tab{n}", visible=(n == numero))
        self.__janela.atualizar(f"{self.PAINEL}.tab{numero}", values=linhas)
        self.__janela.atualizar(self.SUBTITULO, value=subtitulo)
        if not linhas:
            self.__janela.mensagem(vazio)

    def exibir_clinicas_atendimentos(self, clinicas_atendimentos: list[tuple[Clinica, int]]):
        linhas = [[i, clinica.nome, quantidade]
                  for i, (clinica, quantidade) in enumerate(clinicas_atendimentos, start=1)]
        self.__exibir(1, "Clínicas com mais atendimentos", linhas, "Nenhuma clínica cadastrada.")

    def exibir_atendimentos_valores(self, atendimentos: list[Atendimento]):
        linhas = [[i, a.id_atendimento, a.paciente.nome, a.clinica.nome,
                   a.data.strftime("%d/%m/%Y"), f"R$ {a.valor_total:.2f}"]
                  for i, a in enumerate(atendimentos, start=1)]
        self.__exibir(2, "Atendimentos do mais caro ao mais barato", linhas,
                      "Nenhum atendimento cadastrado.")

    def exibir_procedimentos_realizados(self, procedimentos_realizados: list[tuple[str, int]]):
        linhas = [[i, descricao, quantidade]
                  for i, (descricao, quantidade) in enumerate(procedimentos_realizados, start=1)]
        self.__exibir(3, "Procedimentos mais realizados", linhas, "Nenhum procedimento cadastrado.")

    def exibir_procedimentos_valores(self, procedimentos: list[Procedimento]):
        linhas = [[i, p.descricao, f"R$ {p.custo:.2f}", p.profissional.nome]
                  for i, p in enumerate(procedimentos, start=1)]
        self.__exibir(4, "Procedimentos do mais caro ao mais barato", linhas,
                      "Nenhum procedimento cadastrado.")

    def limite_mensagem(self, mensagem: str):
        self.__janela.mensagem(mensagem)