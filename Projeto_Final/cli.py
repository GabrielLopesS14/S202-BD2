class SimpleCLI:
    def __init__(self):
        self.commands = {}

    def add_command(self, name, function):
        self.commands[name] = function

    def run(self):
        while True:
            command = input("Enter a command: ")
            if command == "quit":
                print("Goodbye!")
                break
            elif command in self.commands:
                self.commands[command]()
            else:
                print("Invalid command. Try again.")

class Aluno:
    def __init__(self, matricula: str, nome: str, idade: int, periodo: int):
        self.matricula = matricula
        self.nome = nome
        self.idade = idade
        self.periodo = periodo
        self.materias_matriculadas = [] 

    def adicionar_materia(self, materia: str, nota: float):
        self.materias_matriculadas.append({"materia": materia, "nota": nota})

    def __str__(self):
        materias_str = ", ".join([f"{m['materia']} (nota: {m['nota']})" for m in self.materias_matriculadas])
        return (f"Aluno(matricula={self.matricula}, nome={self.nome}, idade={self.idade}, "
                f"periodo={self.periodo}, materias=[{materias_str}])")

class AlunoCLI(SimpleCLI):
    def __init__(self, aluno_dao, grade_materias):
        super().__init__()
        self.aluno_dao = aluno_dao 
        self.grade_materias = grade_materias
        self.add_command("create", self.create_aluno)
        self.add_command("read", self.read_aluno)
        self.add_command("update", self.update_aluno)
        self.add_command("delete", self.delete_aluno)

    def create_aluno(self):
        matricula = input("Matrícula do aluno: ")
        nome = input("Nome do aluno: ")
        idade = int(input("Idade do aluno: "))
        periodo = int(input("Período do aluno: "))

        aluno = Aluno(matricula, nome, idade, periodo)

        materias_do_periodo = self.grade_materias.get(periodo, [])
        for materia in materias_do_periodo:
            while True:
                try:
                    nota = float(input(f"Informe a nota para a matéria '{materia}': "))
                    if 0 <= nota <= 100:
                        break
                    else:
                        print("Nota deve ser entre 0 e 100. Tente novamente")
                except ValueError:
                    print("Entrada inválida. Digite um número válido")
            aluno.adicionar_materia(materia, nota)

        if self.aluno_dao:
            self.aluno_dao.create_aluno(aluno)
            print(f"Aluno {nome} criado e matriculado com notas nas matérias do período {periodo}")
        else:
            print("Erro: DAO não definido para criação")

    def read_aluno(self):
        matricula = input("Matrícula do aluno: ")
        aluno = None
        if self.aluno_dao:
            aluno = self.aluno_dao.read_aluno_by_matricula(matricula)
        if aluno:
            print("\n--- Dados do Aluno ---")
            print(f"Matrícula: {aluno.matricula}")
            print(f"Nome: {aluno.nome}")
            print(f"Idade: {aluno.idade}")
            print(f"Período: {aluno.periodo}")
            print("Matérias Matriculadas:")
            for i, materia in enumerate(aluno.materias_matriculadas, 1):
                print(f" Matéria {i}: {materia['materia']} - Nota: {materia['nota']}")
        else:
            print("Aluno não encontrado")

    def update_aluno(self):
        matricula = input("Matrícula do aluno a atualizar: ")
        nova_matricula = input("Nova matrícula: ")
        nome = input("Novo nome: ")
        idade = int(input("Nova idade: "))
        periodo = int(input("Novo período: "))

        update_data = {
            "matricula": nova_matricula,
            "nome": nome,
            "idade": idade,
            "periodo": periodo
        }

        if self.aluno_dao:
            aluno_atual = self.aluno_dao.read_aluno_by_matricula(matricula)
            if aluno_atual and aluno_atual.periodo != periodo:
                print(f"Período alterado de {aluno_atual.periodo} para {periodo}. Informe as notas para as novas matérias")
                materias_do_periodo = self.grade_materias.get(periodo, [])
                materias_matriculadas = []
                for materia in materias_do_periodo:
                    while True:
                        try:
                            nota = float(input(f"Informe a nota para a matéria '{materia}': "))
                            if 0 <= nota <= 100:
                                break
                            else:
                                print("Nota deve ser entre 0 e 100. Tente novamente")
                        except ValueError:
                            print("Entrada inválida. Digite um número válido")
                    materias_matriculadas.append({"materia": materia, "nota": nota})
                update_data["materias_matriculadas"] = materias_matriculadas
            else:
                update_data["materias_matriculadas"] = aluno_atual.materias_matriculadas if aluno_atual else []

            self.aluno_dao.update_aluno(matricula, update_data)
            print("Atualização concluída")
        else:
            print("Erro: DAO não definido para atualização")

    def delete_aluno(self):
        matricula = input("Matrícula do aluno a deletar: ")
        if self.aluno_dao:
            self.aluno_dao.delete_aluno(matricula)
        else:
            print("Erro: DAO não definido para deleção")

    def run(self):
        print("Welcome to the aluno CLI!")
        print("Available commands: create, read, update, delete, quit")
        super().run()

