from DAO.dao import DAO
from Model.paciente import Paciente
from Model.profissionalDeSaude import ProfissionalDeSaude
from Model.clinica import Clinica


class AtendimentoDAO(DAO):
    """Cada atendimento é gravado junto com seus procedimentos e pagamentos (fazem parte dele)."""

    def __init__(self, paciente_dao, profissional_dao, clinica_dao):
        super().__init__("atendimentos.pkl", {Paciente: paciente_dao,
                                              ProfissionalDeSaude: profissional_dao,
                                              Clinica: clinica_dao})
