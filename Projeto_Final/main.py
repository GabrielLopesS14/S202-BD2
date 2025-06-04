from database import Database
from cli import AlunoCLI
from AlunoDAO import AlunoDAO
import json

grade_materias = {
    1: ["Matemática", "Álgebra", "Circuitos I", "Introdução a Engenharia", "Química"],
    2: ["Cálculo I", "Física I", "Circuitos II", "Analógica I", "Desenho Técnico"],
    3: ["Cálculo II", "Física II", "Analógica II", "Algoritmos I", "Estatística"],
    4: ["Cálculo III", "Física III", "Algoritmos II", "Banco de Dados I", "Digital I"],
    5: ["Cálculo Numérico", "Probabilidade", "Sinais e Sistemas", "Banco de Dados II", "Digital II"],
    6: ["Algoritmos III", "Computação Gráfica", "Programação Orientada a Objetos", "Compiladores", "Sistemas Operacionais"],
    7: ["Microcontroladores", "Administração", "Arquitetura de Computadores", "Análise de Dados", "Inteligência Computacional"],
    8: ["Economia", "Engenharia de Software", "Redes", "Estágio Supervisionado"],
    9: ["Banco de Dados III", "Análise de Dados II", "Computação Gráfica II"],
    10: ["TCC"]
}

def inicializar_periodos_e_materias(db_periodos):
    if db_periodos.collection.count_documents({}) > 0:
        print("Períodos já inicializados no banco")
        return
    
    print("Inserindo períodos e matérias no banco")
    periodos = []
    for numero, materias in grade_materias.items():
        periodo_doc = {
            "numero": numero,
            "materias": materias
        }
        periodos.append(periodo_doc)
    db_periodos.collection.insert_many(periodos)
    print("Períodos e matérias inseridos")

def ficha_aluno(aluno_dao, matricula):
    aluno = aluno_dao.read_aluno_by_matricula(matricula)
    if not aluno:
        print(f"Aluno com matrícula {matricula} não encontrado.")
        return
    
    aluno_json = {
        "matricula": aluno.matricula,
        "nome": aluno.nome,
        "idade": aluno.idade,
        "periodo": aluno.periodo,
        "materias_matriculadas": aluno.materias_matriculadas
    }

    filename = f"ficha_{matricula}.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(aluno_json, f, ensure_ascii=False, indent=4)
    print(f"Ficha do aluno salva em '{filename}'.")

def gerar_relatorio_aprovacao(aluno_dao):
    periodo = int(input("Digite o número do período para gerar o relatório: "))

    alunos_cursor = aluno_dao.db.collection.find({"periodo": periodo})
    alunos = list(alunos_cursor)

    if not alunos:
        print(f"Nenhum aluno encontrado para o período {periodo}.")
        return

    relatorio = []
    for data in alunos:
        materias_status = []
        for materia in data.get("materias_matriculadas", []):
            nota = materia.get("nota", 0)
            if nota >= 60:
                status = "aprovado"
            elif 30 <= nota < 60:
                status = "recuperação"
            else:
                status = "reprovado"
            materias_status.append({
                "materia": materia.get("materia"),
                "nota": nota,
                "status": status
            })
        relatorio.append({
            "matricula": data.get("matricula"),
            "nome": data.get("nome"),
            "materias": materias_status
        })

    filename = f"relatorio_aprovacao_periodo_{periodo}.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(relatorio, f, ensure_ascii=False, indent=4)

    print(f"Relatório de aprovação salvo em '{filename}'.")

def main():
    #conexão periodos
    db_periodos = Database(database="faculdade", collection="periodos")
    inicializar_periodos_e_materias(db_periodos)

    #conexão alunos
    db_alunos = Database(database="faculdade", collection="alunos")
    aluno_dao = AlunoDAO(db_alunos)

    aluno_cli = AlunoCLI(aluno_dao, grade_materias)

    while True:
        print("\nEscolha uma opção:")
        print("1 - Gerenciar alunos")
        print("2 - Gerar ficha do aluno")
        print("3 - Gerar relatório de aprovação")
        print("0 - Sair")
        escolha = input("Opção: ").strip()

        if escolha == "1":
            aluno_cli.run()
        elif escolha == "2":
            matricula = input("Digite a matrícula do aluno para gerar a ficha: ").strip()
            ficha_aluno(aluno_dao, matricula)
        elif escolha == "3":
            gerar_relatorio_aprovacao(aluno_dao)
        elif escolha == "0":
            print("Encerrando o programa. Até mais!")
            break
        else:
            print("Opção inválida. Tente novamente.")

if __name__ == "__main__":
    main()
