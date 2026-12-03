import FreeSimpleGUI as sg
from View.LimiteJanela import (LimiteJanela, exigir_campos, ler_hora, linha_campo,
                               botoes_formulario, botao_opcao, tabela)


class LimiteClinica:
    PAINEL = "clinica"
    FORM = "clinica_form"
    TABELA = "clinica.tabela"
    CAMPOS = {"nome": "Nome",
              "cidade": "Cidade",
              "descricao": "Descrição",
              "horario_fun_inicio": "Horário de abertura (HH:MM)",
              "horario_fun_fim": "Horário de fechamento (HH:MM)"}

    def __init__(self):
        self.__janela = LimiteJanela.instancia()
        P = self.PAINEL
        self.__janela.registrar_painel(P, [
            [botao_opcao(P, 1, "Incluir"), botao_opcao(P, 2, "Listar"),
             botao_opcao(P, 3, "Alterar"), botao_opcao(P, 4, "Excluir")],
            [botao_opcao(P, 5, "Vincular prof."), botao_opcao(P, 6, "Remover prof."),
             sg.Button("Voltar", key=f"{P}.voltar", size=(16, 1))],
            [sg.HorizontalSeparator()],
            [tabela(self.TABELA, ["Nome", "Cidade", "Descrição", "Funcionamento", "Profissionais"],
                    [18, 14, 24, 14, 44])]])
        self.__janela.registrar_painel(self.FORM, [
            *[linha_campo(self.FORM, chave, rotulo) for chave, rotulo in self.CAMPOS.items()],
            botoes_formulario(self.FORM)])

    def limite_opcoes(self) -> int:
        opcao = self.__janela.ler_opcao(self.PAINEL, "Clínicas")
        if opcao != 0:
            self.__janela.atualizar(self.TABELA, values=[])
        return opcao

    def __converter(self, v: dict) -> dict:
        exigir_campos(v, self.CAMPOS)
        return {"nome": v["nome"],
                "cidade": v["cidade"],
                "descricao": v["descricao"],
                "horario_fun_inicio": ler_hora(v["horario_fun_inicio"], "Horário de abertura"),
                "horario_fun_fim": ler_hora(v["horario_fun_fim"], "Horário de fechamento")}

    def coletar_dados_clinica(self) -> dict:
        return self.__janela.formulario(self.FORM, "Dados da clínica", self.CAMPOS, self.__converter)

    def escolher_clinica(self) -> str:
        return self.__janela.perguntar("Nome da clínica:") or ""

    def exibir_clinicas(self, clinicas):
        linhas = []
        for clinica in clinicas:
            profissionais = "; ".join(
                f"{p.nome} - {p.especialidade} ({p.registro_profissional})"
                for p in clinica.profissionais) or "Nenhum"
            funcionamento = (f"{clinica.horario_fun_inicio.strftime('%H:%M')} às "
                             f"{clinica.horario_fun_fim.strftime('%H:%M')}")
            linhas.append([clinica.nome, clinica.cidade, clinica.descricao, funcionamento, profissionais])
        self.__janela.atualizar(self.TABELA, values=linhas)
        if not linhas:
            self.__janela.mensagem("Nenhuma clínica cadastrada.")

    def limite_mensagem(self, mensagem: str):
        self.__janela.mensagem(mensagem)