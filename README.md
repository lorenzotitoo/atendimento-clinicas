Sistema de Atendimento de Clínicas

Sistema desktop desenvolvido em Python para apoiar o gerenciamento de clínicas, pacientes, profissionais de saúde e atendimentos. O projeto foi desenvolvido como trabalho acadêmico da disciplina INE5605 – Desenvolvimento de Sistemas Orientados a Objetos.

A aplicação possui uma interface gráfica para interação com o usuário e uma camada de persistência em arquivos, permitindo que os registros continuem disponíveis mesmo depois que o programa é fechado.

Funcionalidades

Clínicas

Cadastrar, listar, alterar e excluir clínicas.

Registrar informações como nome, cidade, descrição e horário de funcionamento.

Vincular e remover profissionais de saúde de uma clínica.

Pacientes

Cadastrar, listar, alterar e excluir pacientes.

Armazenar nome, celular, CPF e data de nascimento.

Validar o CPF e a data de nascimento, além de aplicar as regras relacionadas à idade mínima para atendimentos.

Profissionais de saúde

Cadastrar, listar, alterar e excluir profissionais.

Registrar dados pessoais, especialidade e número de registro profissional.

Associar profissionais às clínicas em que atuam.

Atendimentos

Cadastrar, listar, alterar e excluir atendimentos.

Relacionar cada atendimento a uma clínica, um paciente e um profissional.

Registrar data, horário, tipo de atendimento e valor.

Validar o horário de funcionamento da clínica e o vínculo do profissional com ela.

Procedimentos e pagamentos

Adicionar, listar, alterar e remover procedimentos vinculados a um atendimento.

Registrar o profissional responsável e o custo de cada procedimento.

Registrar pagamentos nas modalidades dinheiro, Pix e cartão de crédito.

Consultar pagamentos e calcular o valor restante do atendimento.

Relatórios

Clínicas ordenadas pela quantidade de atendimentos.

Atendimentos ordenados por valor.

Procedimentos ordenados pela quantidade de vezes em que foram realizados.

Procedimentos ordenados por custo.

Interface gráfica

A aplicação utiliza FreeSimpleGUI para apresentar uma janela principal com menu de navegação, formulários de cadastro e edição, tabelas para exibição dos registros e mensagens de validação. As áreas de clínicas, pacientes, profissionais, atendimentos e relatórios são acessadas pela própria interface, sem necessidade de interagir diretamente com o terminal durante o uso normal do sistema.

Persistência de dados

Os dados são armazenados localmente em arquivos no formato .pkl, dentro da pasta dados/, criada automaticamente pelo sistema quando necessário. Cada tipo de entidade possui seu próprio arquivo:

Arquivo

Conteúdo

pacientes.pkl

Pacientes cadastrados

profissionais.pkl

Profissionais de saúde cadastrados

clinicas.pkl

Clínicas e seus vínculos com profissionais

atendimentos.pkl

Atendimentos, procedimentos e pagamentos associados

A camada DAO centraliza as operações de inclusão, consulta, alteração e remoção. Os registros recebem identificadores internos (uid), utilizados para reconstruir os relacionamentos entre objetos durante a leitura dos arquivos. Dessa forma, um atendimento continua referenciando o mesmo paciente, clínica e profissional cadastrados no sistema, sem criar cópias independentes dessas entidades.

A gravação utiliza um arquivo temporário e a substituição do arquivo anterior ao final da operação, reduzindo o risco de deixar os dados parcialmente gravados em caso de falha.

Observação: os arquivos são locais à cópia do projeto e não são sincronizados entre computadores. A pasta dados/ está incluída no .gitignore, portanto os registros não são enviados ao GitHub. Como este é um projeto acadêmico e os arquivos não possuem criptografia, utilize apenas dados fictícios; não armazene informações reais de pacientes ou cartões.

Tecnologias utilizadas

Python – linguagem de programação.

FreeSimpleGUI – construção da interface gráfica.

Pickle – serialização dos objetos para persistência local.

Biblioteca padrão do Python – recursos de datas, horários, valores monetários, arquivos, exceções e outras operações.

Como executar

1. Pré-requisitos

Python 3.9 ou superior.

pip para instalação da dependência da interface gráfica.

2. Clonar o repositório

git clone https://github.com/lorenzotitoo/atendimento-clinicas.git
cd atendimento-clinicas

3. Criar e ativar um ambiente virtual (recomendado)

Windows (PowerShell):

python -m venv .venv
.venv\Scripts\Activate.ps1

Linux ou macOS:

python3 -m venv .venv
source .venv/bin/activate

4. Instalar a dependência

python -m pip install FreeSimpleGUI

Em algumas distribuições Linux, também pode ser necessário instalar o Tkinter por meio do gerenciador de pacotes do sistema.

5. Iniciar a aplicação

Execute o comando a partir da pasta raiz do projeto:

python main.py

Na primeira execução, a pasta dados/ e os arquivos de persistência serão criados conforme os registros forem cadastrados.

Organização do projeto

atendimento-clinicas/
│
├── Controller/   # Coordenação das operações e regras de fluxo do sistema
├── DAO/          # Acesso e persistência dos dados
├── Model/        # Entidades, regras de negócio, validações e exceções
├── View/         # Interface gráfica, formulários, tabelas e interação
│
├── main.py       # Ponto de entrada da aplicação
└── .gitignore    # Arquivos e diretórios ignorados pelo Git

A organização separa as responsabilidades em camadas: a View lida com a interface, os Controllers coordenam as ações, o Model concentra as entidades e regras de negócio, e os DAOs cuidam da leitura e gravação dos dados.

Objetivo acadêmico

O projeto foi desenvolvido para aplicar conceitos de programação orientada a objetos, organização em camadas, encapsulamento, reutilização de código, tratamento de exceções, validação de regras de negócio e persistência de objetos. A inclusão da interface gráfica e da camada DAO ampliou o sistema para além de uma execução baseada apenas em terminal, aproximando sua estrutura de uma aplicação desktop completa.
