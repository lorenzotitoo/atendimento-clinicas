import FreeSimpleGUI as sg
from View.LimiteJanela import (LimiteJanela, exigir_campos, linha_campo,
                               botoes_formulario, botao_opcao, tabela)


class LimiteProfissional:
    PAINEL = "profissional"
    FORM = "profissional_form"
    TABELA = "profissional.tabela"
    CAMPOS = {"nome": "Nome",
              "celular": "Celular",
              "cpf": "CPF",
              "especialidade": "Especialidade",
              "registro_profissional": "Registro profissional"}

    def __init__(self):
        self.__janela = LimiteJanela.instancia()
        P = self.PAINEL
        self.__janela.registrar_painel(P, [
            [botao_opcao(P, 1, "Incluir"), botao_opcao(P, 2, "Listar"),
             botao_opcao(P, 3, "Alterar"), botao_opcao(P, 4, "Excluir"),
             sg.Button("Voltar", key=f"{P}.voltar", size=(14, 1))],
            [sg.HorizontalSeparator()],
            [tabela(self.TABELA, ["Nome", "Celular", "CPF", "Especialidade", "Registro profissional"],
                    [24, 14, 14, 20, 20])]])
        self.__janela.registrar_painel(self.FORM, [
            *[linha_campo(self.FORM, chave, rotulo) for chave, rotulo in self.CAMPOS.items()],
            botoes_formulario(self.FORM)])

    def limite_opcoes(self) -> int:
        opcao = self.__janela.ler_opcao(self.PAINEL, "Profissionais")
        if opcao != 0:
            self.__janela.atualizar(self.TABELA, values=[])
        return opcao

    def __converter(self, v: dict) -> dict:
        exigir_campos(v, self.CAMPOS)
        return dict(v)

    def coletar_dados_profissional(self) -> dict:
        return self.__janela.formulario(self.FORM, "Dados do profissional", self.CAMPOS, self.__converter)

    def escolher_profissional(self) -> str:
        return self.__janela.perguntar("CPF do profissional:") or ""

    def exibir_profissionais(self, profissionais):
        linhas = [[p.nome, p.celular, p.cpf, p.especialidade, p.registro_profissional]
                  for p in profissionais]
        self.__janela.atualizar(self.TABELA, values=linhas)
        if not linhas:
            self.__janela.mensagem("Nenhum profissional cadastrado.")

    def limite_mensagem(self, mensagem: str):
        self.__janela.mensagem(mensagem)