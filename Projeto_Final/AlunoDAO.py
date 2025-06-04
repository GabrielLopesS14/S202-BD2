from cli import Aluno

class AlunoDAO:
    def __init__(self, database):
        self.db = database 

    def create_aluno(self, aluno: Aluno):
        try:
            aluno_dict = {
                "matricula": aluno.matricula,
                "nome": aluno.nome,
                "idade": aluno.idade,
                "periodo": aluno.periodo,
                "materias_matriculadas": [
                    {
                        "materia": materia["materia"],
                        "nota": materia["nota"]
                    }
                    for materia in aluno.materias_matriculadas
                ]
            }
            res = self.db.collection.insert_one(aluno_dict)
            print(f"Aluno criado com id: {res.inserted_id}")
            return res.inserted_id
        except Exception as e:
            print(f"Ocorreu um erro ao criar aluno: {e}")
            return None

    def read_aluno_by_matricula(self, matricula: str):
        try:
            data = self.db.collection.find_one({"matricula": matricula})
            if data:
                aluno = Aluno(
                    data["matricula"],
                    data["nome"],
                    data["idade"],
                    data["periodo"]
                )
                for materia in data.get("materias_matriculadas", []):
                    aluno.adicionar_materia(materia["materia"], materia["nota"])
                print(f"Aluno encontrado: {aluno}")
                return aluno
            else:
                print("Aluno não encontrado.")
                return None
        except Exception as e:
            print(f"Ocorreu um erro ao buscar aluno: {e}")
            return None

    def update_aluno(self, matricula: str, update_data: dict):
        try:
            result = self.db.collection.update_one(
                {"matricula": matricula},
                {"$set": update_data}
            )
            if result.modified_count == 0:
                print("Nenhum documento foi modificado. Verifique se a matrícula existe.")
            else:
                print(f"Aluno atualizado: {result.modified_count} documento(s) modificado(s)")
            return result.modified_count
        except Exception as e:
            print(f"Ocorreu um erro ao atualizar aluno: {e}")
            return None

    def delete_aluno(self, matricula: str):
        try:
            result = self.db.collection.delete_one({"matricula": matricula})
            if result.deleted_count == 0:
                print("Nenhum documento foi deletado. Verifique se a matrícula existe.")
            else:
                print(f"Aluno deletado: {result.deleted_count} documento(s) deletado(s)")
            return result.deleted_count
        except Exception as e:
            print(f"Ocorreu um erro ao deletar aluno: {e}")
            return None
