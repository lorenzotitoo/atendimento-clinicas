import FreeSimpleGUI as sg
from View.LimiteJanela import (LimiteJanela, exigir_campos, ler_data, linha_campo,
                               botoes_formulario, botao_opcao, tabela)


class LimitePaciente:
    PAINEL = "paciente"
    FORM = "paciente_form"
    TABELA = "paciente.tabela"
    CAMPOS = {"nome": "Nome",
              "celular": "Celular",
              "cpf": "CPF",
              "data_nasc": "Data de nascimento (DD/MM/AAAA)"}

    def __init__(self):
        self.__janela = LimiteJanela.instancia()
        P = self.PAINEL
        self.__janela.registrar_painel(P, [
            [botao_opcao(P, 1, "Incluir"), botao_opcao(P, 2, "Listar"),
             botao_opcao(P, 3, "Alterar"), botao_opcao(P, 4, "Excluir"),
             sg.Button("Voltar", key=f"{P}.voltar", size=(14, 1))],
            [sg.HorizontalSeparator()],
            [tabela(self.TABELA, ["Nome", "Celular", "CPF", "Nascimento", "Idade"],
                    [26, 14, 14, 12, 6])]])
        self.__janela.registrar_painel(self.FORM, [
            *[linha_campo(self.FORM, chave, rotulo) for chave, rotulo in self.CAMPOS.items()],
            botoes_formulario(self.FORM)])

    def limite_opcoes(self) -> int:
        opcao = self.__janela.ler_opcao(self.PAINEL, "Pacientes")
        if opcao != 0:
            self.__janela.atualizar(self.TABELA, values=[])
        return opcao

    def __converter(self, v: dict) -> dict:
        exigir_campos(v, self.CAMPOS)
        return {"nome": v["nome"],
                "celular": v["celular"],
                "cpf": v["cpf"],
                "data_nasc": ler_data(v["data_nasc"], "Data de nascimento")}

    def coletar_dados_paciente(self) -> dict:
        return self.__janela.formulario(self.FORM, "Dados do paciente", self.CAMPOS, self.__converter)

    def escolher_paciente(self) -> str:
        return self.__janela.perguntar("CPF do paciente:") or ""

    def exibir_pacientes(self, pacientes):
        linhas = [[p.nome, p.celular, p.cpf, p.data_nasc.strftime("%d/%m/%Y"), p.idade]
                  for p in pacientes]
        self.__janela.atualizar(self.TABELA, values=linhas)
        if not linhas:
            self.__janela.mensagem("Nenhum paciente cadastrado.")

    def limite_mensagem(self, mensagem: str):
        self.__janela.mensagem(mensagem)