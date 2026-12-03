from Controller.ControladorSistema import ControladorSistema
from DAO.dao import PersistenciaError
from View.LimiteJanela import LimiteJanela

if __name__ == "__main__":
    janela = LimiteJanela.instancia()
    sistema = ControladorSistema()
    try:
        while True:
            try:
                sistema.abre_menu()
                break
            except PersistenciaError as erro:
                janela.mensagem(f"Erro ao acessar os dados: {erro}\n\n"
                                "O sistema voltará à tela inicial.", forcar=True)
    finally:
        janela.fechar()