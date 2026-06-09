"""Terminal chat for testing Pampa Live Messenger core."""

from app.agents.orchestrator_agent import OrchestratorAgent


def main() -> None:
    """Run terminal chat."""
    orchestrator = OrchestratorAgent()

    print("Pampa Live Messenger")
    print("--------------------")
    print("Digite 'sair' para encerrar.")
    print()

    contact = input("Contato selecionado [Engenharia de Software]: ").strip()
    contact = contact or "Engenharia de Software"

    while True:
        question = input("\nVocê: ").strip()

        if question.lower() in {"sair", "exit", "quit"}:
            print("Encerrando conversa.")
            break

        answer = orchestrator.answer(question=question, contact=contact)

        print()
        print(f"{contact} diz:")
        print(answer)


if __name__ == "__main__":
    main()
