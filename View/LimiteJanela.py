from datetime import datetime, date, time
from decimal import Decimal, InvalidOperation
import FreeSimpleGUI as sg

sg.theme("LightGrey1")
sg.set_options(font=("Helvetica", 11))

LARGURA_ROTULO = 32
LARGURA_CAMPO = 30


# ---------- Funções de leitura/validação (substituem entrada.py) ----------

def exigir_campos(valores: dict, rotulos: dict, chaves=None):
    """Levanta ValueError se algum campo obrigatório estiver vazio."""
    chaves = rotulos.keys() if chaves is None else chaves
    faltando = [rotulos[c] for c in chaves if not valores.get(c, "").strip()]
    if faltando:
        raise ValueError("Preencha todos os campos obrigatórios: " + ", ".join(faltando) + ".")


def ler_data(texto: str, rotulo: str = "Data") -> date:
    try:
        return datetime.strptime(texto, "%d/%m/%Y").date()
    except ValueError:
        raise ValueError(f"{rotulo} inválida. Use o formato DD/MM/AAAA.") from None


def ler_hora(texto: str, rotulo: str = "Horário") -> time:
    try:
        return datetime.strptime(texto, "%H:%M").time()
    except ValueError:
        raise ValueError(f"{rotulo} inválido. Use o formato HH:MM.") from None


def ler_decimal(texto: str, rotulo: str = "Valor") -> Decimal:
    try:
        valor = Decimal(texto.replace(",", "."))
    except InvalidOperation:
        raise ValueError(f"{rotulo} inválido.") from None
    if not valor.is_finite() or valor <= 0:
        raise ValueError(f"{rotulo} deve ser maior que zero.")
    return valor


# ---------- Construtores de elementos de layout ----------

def linha_campo(painel: str, chave: str, rotulo: str) -> list:
    return [sg.Text(rotulo, size=(LARGURA_ROTULO, 1)),
            sg.Input(key=f"{painel}.{chave}", size=(LARGURA_CAMPO, 1))]


def linha_combo(painel: str, chave: str, rotulo: str, valores: list, **opcoes) -> list:
    return [sg.Text(rotulo, size=(LARGURA_ROTULO, 1)),
            sg.Combo(valores, default_value=valores[0], key=f"{painel}.{chave}",
                     readonly=True, size=(LARGURA_CAMPO - 2, 1), **opcoes)]


def botoes_formulario(painel: str) -> list:
    return [sg.Button("Confirmar", key=f"{painel}.ok", size=(14, 1)),
            sg.Button("Cancelar", key=f"{painel}.cancelar", size=(14, 1))]


def botao_opcao(painel: str, numero: int, texto: str) -> sg.Button:
    return sg.Button(texto, key=f"{painel}.btn{numero}", size=(16, 1))


def tabela(chave: str, cabecalhos: list, larguras: list, linhas: int = 14, visivel: bool = True) -> sg.Table:
    return sg.Table(values=[], headings=cabecalhos, key=chave, col_widths=larguras,
                    auto_size_columns=False, num_rows=linhas, justification="left",
                    visible=visivel)


# ---------- Janela única ----------

class LimiteJanela:
    CANCELAR = "__cancelar__"
    TOPICOS = {1: "Clínicas", 2: "Pacientes", 3: "Profissionais",
               4: "Atendimentos", 5: "Relatórios", 0: "Sair"}
    _instancia = None

    @classmethod
    def instancia(cls) -> "LimiteJanela":
        if cls._instancia is None:
            cls._instancia = cls()
        return cls._instancia

    def __init__(self):
        self.__layouts = {}
        self.__janela = None
        self.__fechada = False
        self.__pendente = None          # tópico escolhido no menu lateral durante outra tela
        self.__base = None              # (painel, título) do último menu exibido
        self.__cancelou_prompt = False  # ver mensagem()

    # --- estado ---
    @property
    def fechada(self) -> bool:
        return self.__fechada

    @property
    def tem_pendente(self) -> bool:
        return self.__pendente is not None

    def consumir_pendente(self):
        pendente, self.__pendente = self.__pendente, None
        return pendente

    # --- construção da janela ---
    def registrar_painel(self, painel: str, layout: list):
        if self.__janela is not None:
            raise RuntimeError("Os painéis devem ser registrados antes de a janela ser criada.")
        self.__layouts[painel] = layout

    def __garantir_janela(self):
        if self.__janela is not None or self.__fechada:
            return
        menu = [[sg.Text("Clínica", font=("Helvetica", 18, "bold"), pad=(10, (15, 20)))]]
        for numero, nome in self.TOPICOS.items():
            menu.append([sg.Button(nome, key=f"topico.{numero}", size=(16, 2), pad=(10, 4))])

        paineis = [[sg.pin(sg.Column(layout, key=f"painel:{pid}", visible=False, pad=(0, 0)))]
                   for pid, layout in self.__layouts.items()]

        prompt = sg.pin(sg.Column(
            [[sg.Text("", key="prompt.rotulo", size=(LARGURA_ROTULO, 1)),
              sg.Input("", key="prompt.valor", size=(LARGURA_CAMPO, 1)),
              sg.Button("Confirmar", key="prompt.ok"),
              sg.Button("Cancelar", key="prompt.cancelar")]],
            key="prompt.col", visible=False, pad=(0, 0)))

        conteudo = [[sg.Text("", key="titulo", font=("Helvetica", 15, "bold"), size=(60, 1))],
                    *paineis,
                    [prompt],
                    [sg.Text("", key="erro", text_color="red", size=(90, 2))]]

        layout = [[sg.Column(menu, vertical_alignment="top"),
                   sg.VSeparator(),
                   sg.Column(conteudo, vertical_alignment="top")]]

        self.__janela = sg.Window("Sistema da Clínica", layout, finalize=True,
                                  size=(1280, 720), resizable=True)
        self.__janela["prompt.valor"].bind("<Return>", "_ENTER")

    def fechar(self):
        if self.__janela is not None and not self.__fechada:
            self.__janela.close()
        self.__fechada = True

    # --- operações básicas ---
    def atualizar(self, chave: str, **opcoes):
        if self.__fechada:
            return
        self.__garantir_janela()
        self.__janela[chave].update(**opcoes)

    def definir_erro(self, texto: str):
        self.atualizar("erro", value=texto)

    def mostrar_painel(self, painel: str, titulo: str = "", base: bool = False):
        if self.__fechada:
            return
        self.__garantir_janela()
        for pid in self.__layouts:
            self.__janela[f"painel:{pid}"].update(visible=(pid == painel))
        self.__janela["titulo"].update(titulo)
        self.__janela["prompt.col"].update(visible=False)
        self.__janela["erro"].update("")
        self.__cancelou_prompt = False
        if base:
            self.__base = (painel, titulo)

    def __voltar_base(self):
        if self.__base is not None and not self.__fechada and self.__pendente is None:
            self.mostrar_painel(*self.__base)

    def ler_evento(self):
        """Lê um evento. Fechar a janela ou clicar num tópico do menu lateral devolve CANCELAR."""
        if self.__fechada:
            return self.CANCELAR, {}
        self.__garantir_janela()
        evento, valores = self.__janela.read()
        if evento == sg.WIN_CLOSED:
            self.__fechada = True
            self.__janela.close()
            return self.CANCELAR, {}
        if isinstance(evento, str) and evento.startswith("topico."):
            self.__pendente = int(evento.split(".")[1])
            return self.CANCELAR, {}
        return evento, valores

    # --- telas ---
    def ler_opcao(self, painel: str, titulo: str) -> int:
        """Mostra um menu e devolve o número do botão clicado (0 = voltar/sair)."""
        if self.__fechada or self.__pendente is not None:
            return 0
        self.mostrar_painel(painel, titulo, base=True)
        prefixo = f"{painel}.btn"
        while True:
            evento, _ = self.ler_evento()
            if evento == self.CANCELAR or evento == f"{painel}.voltar":
                return 0
            if isinstance(evento, str) and evento.startswith(prefixo):
                return int(evento[len(prefixo):])

    def perguntar(self, rotulo: str):
        """Barra de entrada na parte de baixo da janela. Devolve o texto ou None se cancelado."""
        self.__cancelou_prompt = False
        if self.__fechada or self.__pendente is not None:
            return None
        self.__garantir_janela()
        self.definir_erro("")
        self.__janela["prompt.rotulo"].update(rotulo)
        self.__janela["prompt.valor"].update("")
        self.__janela["prompt.col"].update(visible=True)
        self.__janela["prompt.valor"].set_focus()
        resultado = None
        while True:
            evento, valores = self.ler_evento()
            if evento == self.CANCELAR:
                break
            if evento == "prompt.cancelar":
                self.__cancelou_prompt = True
                break
            if evento in ("prompt.ok", "prompt.valor_ENTER"):
                texto = str(valores.get("prompt.valor", "")).strip()
                if not texto:
                    self.definir_erro("Preencha o campo.")
                    continue
                resultado = texto
                break
        if not self.__fechada:
            self.__janela["prompt.col"].update(visible=False)
            self.__janela["erro"].update("")
        return resultado

    def formulario(self, painel: str, titulo: str, campos: dict, converter,
                   iniciais: dict = None, ao_evento=None):
        """Exibe um formulário e só devolve quando os dados forem válidos (dict) ou cancelado (None).
        campos: {chave: rótulo}. converter(valores_str) -> dict, levantando ValueError com a mensagem."""
        if self.__fechada or self.__pendente is not None:
            return None
        iniciais = iniciais or {}
        self.mostrar_painel(painel, titulo)
        for chave in campos:
            self.__janela[f"{painel}.{chave}"].update(value=iniciais.get(chave, ""))
        self.__janela[f"{painel}.{next(iter(campos))}"].set_focus()
        resultado = None
        while True:
            evento, valores = self.ler_evento()
            if evento == self.CANCELAR or evento == f"{painel}.cancelar":
                break
            if evento == f"{painel}.ok":
                brutos = {c: str(valores.get(f"{painel}.{c}", "")).strip() for c in campos}
                try:
                    resultado = converter(brutos)
                except ValueError as erro:
                    self.definir_erro(str(erro))
                    continue
                break
            if ao_evento is not None:
                ao_evento(evento, valores)
        self.__voltar_base()
        return resultado

    def mensagem(self, texto: str, forcar: bool = False):
        if self.__fechada:
            return
        if not forcar:
            # o usuário já está indo para outro tópico: não mostrar mensagens da tela abandonada
            if self.__pendente is not None:
                return
            # o usuário clicou em "Cancelar" numa busca: descarta o "não encontrado" que o Controller emite
            if self.__cancelou_prompt:
                self.__cancelou_prompt = False
                return
        self.__garantir_janela()
        self.__janela.refresh()
        sg.popup(texto, title="Sistema da Clínica", keep_on_top=True)