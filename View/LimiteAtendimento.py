from decimal import Decimal
import FreeSimpleGUI as sg
from Model.atendimento import Atendimento
from Model.procedimento import Procedimento
from Model.abstractPagamento import AbstractPagamento
from Model.tipoAtendimento import TipoAtendimento
from View.LimiteJanela import (LimiteJanela, exigir_campos, ler_data, ler_hora, ler_decimal,
                               linha_campo, linha_combo, botoes_formulario, botao_opcao, tabela)


class LimiteAtendimento:
    PAINEL = "atendimento"
    FORM_ATEND = "atendimento_form"
    FORM_PROC = "procedimento_form"
    FORM_PAG = "pagamento_form"

    TAB_ATEND = "atendimento.tab_atendimentos"
    TAB_PROC = "atendimento.tab_procedimentos"
    TAB_PAG = "atendimento.tab_pagamentos"
    RESTANTE = "atendimento.restante"
    RESTANTE_FORM = "pagamento_form.restante"

    TIPOS = [f"{t.value} - {t.name}" for t in TipoAtendimento]
    MODALIDADES = ["1 - Dinheiro", "2 - Pix", "3 - Cartão de Crédito"]

    CAMPOS_ATEND = {"cpf_paciente": "CPF do paciente",
                    "nome_clinica": "Nome da clínica",
                    "cpf_profissional": "CPF do profissional",
                    "data": "Data (DD/MM/AAAA)",
                    "horario_inicio": "Horário de início (HH:MM)",
                    "horario_fim": "Horário de fim (HH:MM)",
                    "tipo_atendimento": "Tipo de atendimento",
                    "valor_total": "Valor total"}
    CAMPOS_PROC = {"descricao": "Descrição",
                   "custo": "Custo",
                   "cpf_profissional": "CPF do profissional"}
    CAMPOS_PAG = {"modalidade": "Modalidade",
                  "data": "Data do pagamento (DD/MM/AAAA)",
                  "valor_pago": "Valor pago",
                  "cpf_pagador": "CPF do pagador",
                  "num_cartao": "Número do cartão",
                  "bandeira": "Bandeira"}

    def __init__(self):
        self.__janela = LimiteJanela.instancia()
        P = self.PAINEL

        # ----- menu + resultados -----
        self.__janela.registrar_painel(P, [
            [sg.Frame("Atendimentos", [[botao_opcao(P, 1, "Incluir")], [botao_opcao(P, 2, "Listar")],
                                       [botao_opcao(P, 3, "Alterar")], [botao_opcao(P, 4, "Excluir")]]),
             sg.Frame("Procedimentos", [[botao_opcao(P, 5, "Incluir")], [botao_opcao(P, 6, "Listar")],
                                        [botao_opcao(P, 7, "Alterar")], [botao_opcao(P, 8, "Excluir")]]),
             sg.Frame("Pagamentos", [[botao_opcao(P, 9, "Incluir")], [botao_opcao(P, 10, "Listar")],
                                     [botao_opcao(P, 11, "Excluir")]]),
             sg.Button("Voltar", key=f"{P}.voltar", size=(14, 1))],
            [sg.Text("", key=self.RESTANTE, font=("Helvetica", 12, "bold"))],
            [sg.pin(tabela(self.TAB_ATEND,
                           ["ID", "Clínica", "Paciente", "Profissional", "Data", "Horário",
                            "Tipo", "Valor total", "Proc.", "Pag."],
                           [5, 16, 16, 16, 10, 13, 13, 12, 5, 5], linhas=10, visivel=False))],
            [sg.pin(tabela(self.TAB_PROC, ["Nº", "Descrição", "Custo", "Profissional"],
                           [5, 36, 14, 28], linhas=10, visivel=False))],
            [sg.pin(tabela(self.TAB_PAG, ["Nº", "Data", "Modalidade", "Valor pago", "Detalhes"],
                           [5, 12, 18, 14, 40], linhas=10, visivel=False))]])

        # ----- formulário de atendimento -----
        F = self.FORM_ATEND
        linhas = []
        for chave, rotulo in self.CAMPOS_ATEND.items():
            if chave == "tipo_atendimento":
                linhas.append(linha_combo(F, chave, rotulo, self.TIPOS))
            else:
                linhas.append(linha_campo(F, chave, rotulo))
        self.__janela.registrar_painel(F, [*linhas, botoes_formulario(F)])

        # ----- formulário de procedimento -----
        F = self.FORM_PROC
        self.__janela.registrar_painel(F, [
            *[linha_campo(F, chave, rotulo) for chave, rotulo in self.CAMPOS_PROC.items()],
            botoes_formulario(F)])

        # ----- formulário de pagamento (campos extras conforme a modalidade) -----
        F = self.FORM_PAG
        self.__janela.registrar_painel(F, [
            [sg.Text("", key=self.RESTANTE_FORM, font=("Helvetica", 12, "bold"))],
            linha_combo(F, "modalidade", "Modalidade", self.MODALIDADES, enable_events=True),
            linha_campo(F, "data", self.CAMPOS_PAG["data"]),
            linha_campo(F, "valor_pago", self.CAMPOS_PAG["valor_pago"]),
            [sg.pin(sg.Column([linha_campo(F, "cpf_pagador", self.CAMPOS_PAG["cpf_pagador"])],
                              key=f"{F}.linha_pix", visible=False, pad=(0, 0)))],
            [sg.pin(sg.Column([linha_campo(F, "num_cartao", self.CAMPOS_PAG["num_cartao"]),
                               linha_campo(F, "bandeira", self.CAMPOS_PAG["bandeira"])],
                              key=f"{F}.linha_cartao", visible=False, pad=(0, 0)))],
            botoes_formulario(F)])

    # ------------------------------------------------------------------ menu
    def __limpar_resultados(self):
        for tabela_ in (self.TAB_ATEND, self.TAB_PROC, self.TAB_PAG):
            self.__janela.atualizar(tabela_, values=[], visible=False)
        self.__janela.atualizar(self.RESTANTE, value="")
        self.__janela.atualizar(self.RESTANTE_FORM, value="")

    def limite_opcoes(self) -> int:
        opcao = self.__janela.ler_opcao(self.PAINEL, "Atendimentos")
        if opcao != 0:
            self.__limpar_resultados()
        return opcao

    def __mostrar_tabela(self, chave: str, linhas: list):
        for tabela_ in (self.TAB_ATEND, self.TAB_PROC, self.TAB_PAG):
            self.__janela.atualizar(tabela_, visible=(tabela_ == chave))
        self.__janela.atualizar(chave, values=linhas)

    # ------------------------------------------------------------- atendimento
    def __converter_atendimento(self, v: dict) -> dict:
        exigir_campos(v, self.CAMPOS_ATEND)
        return {"cpf_paciente": v["cpf_paciente"],
                "nome_clinica": v["nome_clinica"],
                "cpf_profissional": v["cpf_profissional"],
                "data": ler_data(v["data"], "Data"),
                "horario_inicio": ler_hora(v["horario_inicio"], "Horário de início"),
                "horario_fim": ler_hora(v["horario_fim"], "Horário de fim"),
                "tipo_atendimento": TipoAtendimento(int(v["tipo_atendimento"].split(" - ")[0])),
                "valor_total": ler_decimal(v["valor_total"], "Valor total")}

    def coletar_dados_atendimento(self) -> dict:
        return self.__janela.formulario(self.FORM_ATEND, "Dados do atendimento", self.CAMPOS_ATEND,
                                        self.__converter_atendimento,
                                        iniciais={"tipo_atendimento": self.TIPOS[0]})

    def escolher_atendimento(self) -> int:
        texto = self.__janela.perguntar("ID do atendimento:")
        try:
            return int(texto)
        except (TypeError, ValueError):
            return None

    def exibir_atendimentos(self, atendimentos: list[Atendimento]):
        linhas = [[a.id_atendimento,
                   a.clinica.nome,
                   a.paciente.nome,
                   a.profissional.nome,
                   a.data.strftime("%d/%m/%Y"),
                   f"{a.horario_inicio.strftime('%H:%M')} às {a.horario_fim.strftime('%H:%M')}",
                   a.tipo_atendimento.name,
                   f"R$ {a.valor_total:.2f}",
                   len(a.procedimentos),
                   len(a.pagamentos)] for a in atendimentos]
        self.__mostrar_tabela(self.TAB_ATEND, linhas)
        if not linhas:
            self.__janela.mensagem("Nenhum atendimento cadastrado.")

    # ------------------------------------------------------------ procedimento
    def __converter_procedimento(self, v: dict) -> dict:
        exigir_campos(v, self.CAMPOS_PROC)
        return {"descricao": v["descricao"],
                "custo": ler_decimal(v["custo"], "Custo"),
                "cpf_profissional": v["cpf_profissional"]}

    def coletar_dados_procedimento(self) -> dict:
        return self.__janela.formulario(self.FORM_PROC, "Dados do procedimento", self.CAMPOS_PROC,
                                        self.__converter_procedimento)

    def escolher_procedimento(self) -> int:
        texto = self.__janela.perguntar("Número do procedimento:")
        try:
            return int(texto)
        except (TypeError, ValueError):
            return 0

    def exibir_procedimentos(self, procedimentos: list[Procedimento]):
        linhas = [[i, p.descricao, f"R$ {p.custo:.2f}", p.profissional.nome]
                  for i, p in enumerate(procedimentos, start=1)]
        self.__mostrar_tabela(self.TAB_PROC, linhas)
        if not linhas:
            self.__janela.mensagem("Nenhum procedimento cadastrado.")

    # --------------------------------------------------------------- pagamento
    def __alternar_campos(self, modalidade_texto: str):
        modalidade = int(modalidade_texto.split(" - ")[0])
        self.__janela.atualizar(f"{self.FORM_PAG}.linha_pix", visible=(modalidade == 2))
        self.__janela.atualizar(f"{self.FORM_PAG}.linha_cartao", visible=(modalidade == 3))

    def __ao_evento_pagamento(self, evento, valores):
        if evento == f"{self.FORM_PAG}.modalidade":
            self.__alternar_campos(valores[evento])

    def __converter_pagamento(self, v: dict) -> dict:
        modalidade = int(v["modalidade"].split(" - ")[0])
        obrigatorios = ["modalidade", "data", "valor_pago"]
        if modalidade == 2:
            obrigatorios.append("cpf_pagador")
        elif modalidade == 3:
            obrigatorios += ["num_cartao", "bandeira"]
        exigir_campos(v, self.CAMPOS_PAG, obrigatorios)
        dados = {"modalidade": modalidade,
                 "data": ler_data(v["data"], "Data do pagamento"),
                 "valor_pago": ler_decimal(v["valor_pago"], "Valor pago")}
        if modalidade == 2:
            dados["cpf_pagador"] = v["cpf_pagador"]
        elif modalidade == 3:
            dados["num_cartao"] = v["num_cartao"]
            dados["bandeira"] = v["bandeira"]
        return dados

    def coletar_dados_pagamento(self) -> dict:
        self.__alternar_campos(self.MODALIDADES[0])
        return self.__janela.formulario(self.FORM_PAG, "Dados do pagamento", self.CAMPOS_PAG,
                                        self.__converter_pagamento,
                                        iniciais={"modalidade": self.MODALIDADES[0]},
                                        ao_evento=self.__ao_evento_pagamento)

    def escolher_pagamento(self) -> int:
        texto = self.__janela.perguntar("Número do pagamento:")
        try:
            return int(texto)
        except (TypeError, ValueError):
            return 0

    def exibir_pagamentos(self, pagamentos: list[AbstractPagamento]):
        linhas = []
        for i, pagamento in enumerate(pagamentos, start=1):
            detalhes = pagamento.detalhar_pagamento()
            extras = " | ".join(f"{chave}: {valor}" for chave, valor in detalhes.items()
                                if chave not in ("modalidade", "valor_pago"))
            linhas.append([i,
                           pagamento.data.strftime("%d/%m/%Y"),
                           pagamento.modalidade(),
                           f"R$ {pagamento.valor_pago:.2f}",
                           extras])
        self.__mostrar_tabela(self.TAB_PAG, linhas)
        if not linhas:
            self.__janela.mensagem("Nenhum pagamento cadastrado.")

    def exibir_valor_restante(self, valor_restante: Decimal):
        texto = f"Valor restante: R$ {valor_restante:.2f}"
        self.__janela.atualizar(self.RESTANTE, value=texto)
        self.__janela.atualizar(self.RESTANTE_FORM, value=texto)

    def limite_mensagem(self, mensagem: str):
        self.__janela.mensagem(mensagem)