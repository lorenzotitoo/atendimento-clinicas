from DAO.dao import DAO
from Model.profissionalDeSaude import ProfissionalDeSaude


class ClinicaDAO(DAO):
    def __init__(self, profissional_dao):
        # a clínica guarda a lista de profissionais vinculados
        super().__init__("clinicas.pkl", {ProfissionalDeSaude: profissional_dao})
