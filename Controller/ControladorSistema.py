from Controller.ControladorClinica import ControladorClinica
from Controller.ControladorPaciente import ControladorPaciente
from Controller.ControladorProfissional import ControladorProfissional
from Controller.ControladorAtendimento import ControladorAtendimento
from Controller.ControladorRelatorio import ControladorRelatorio
from View.LimiteSistema import LimiteSistema
from DAO.pacienteDAO import PacienteDAO
from DAO.profissionalDAO import ProfissionalDAO
from DAO.clinicaDAO import ClinicaDAO
from DAO.atendimentoDAO import AtendimentoDAO

class ControladorSistema:
    def __init__(self):
        self.__limite_sistema = LimiteSistema()
        
        # A ordem importa: um DAO só pode referenciar DAOs que já existem (e já foram carregados).
        paciente_dao = PacienteDAO()
        profissional_dao = ProfissionalDAO()
        clinica_dao = ClinicaDAO(profissional_dao)
        atendimento_dao = AtendimentoDAO(paciente_dao, profissional_dao, clinica_dao)

        self.__controlador_clinicas = ControladorClinica(self, clinica_dao)
        self.__controlador_pacientes = ControladorPaciente(self, paciente_dao)
        self.__controlador_profissionais = ControladorProfissional(self, profissional_dao)
        self.__controlador_atendimentos = ControladorAtendimento(self, atendimento_dao)
        self.__controlador_relatorios = ControladorRelatorio(self)

    @property
    def limite_sistema(self) -> LimiteSistema:
        return self.__limite_sistema
    
    @property
    def controlador_clinicas(self) -> ControladorClinica:
        return self.__controlador_clinicas
 
    @property
    def controlador_pacientes(self) -> ControladorPaciente:
        return self.__controlador_pacientes
 
    @property
    def controlador_profissionais(self) -> ControladorProfissional:
        return self.__controlador_profissionais
 
    @property
    def controlador_atendimentos(self):
        return self.__controlador_atendimentos
 
    @property
    def controlador_relatorios(self):
        return self.__controlador_relatorios

    def abre_menu(self):
        opcoes = {
            1: self.cadastrar_clinicas,
            2: self.cadastrar_pacientes,
            3: self.cadastrar_profissionais,
            4: self.gerenciar_atendimentos,
            5: self.gerar_relatorios,
            
        }

        while True:
            opcao = self.__limite_sistema.limite_opcoes()
            
            if opcao == 0:
                self.encerrar_sistema()
                break
                
            funcao_escolhida = opcoes.get(opcao)
            if funcao_escolhida:
                funcao_escolhida()
            else:
                self.__limite_sistema.limite_mensagem("Opção inválida! Digite um número do menu.")

    def cadastrar_clinicas(self):
        self.__controlador_clinicas.abre_menu()

    def cadastrar_pacientes(self):
        self.__controlador_pacientes.abre_menu()

    def cadastrar_profissionais(self):
        self.__controlador_profissionais.abre_menu()

    def gerenciar_atendimentos(self):
        self.__controlador_atendimentos.abre_menu()

    def gerar_relatorios(self):
        self.__controlador_relatorios.abre_menu()

    def encerrar_sistema(self):
        self.__limite_sistema.limite_mensagem("Encerrando o Sistema de Clínicas... Até logo!")