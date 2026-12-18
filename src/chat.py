from search import search_prompt


def main():
    try:
        chain = search_prompt()
    except Exception as e:
        print(f"Não foi possível iniciar o chat: {e}")
        return

    print("Faça sua pergunta (digite 'sair' para encerrar):\n")
    while True:
        try:
            pergunta = input("PERGUNTA: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if pergunta.lower() in ("sair", "exit", "quit"):
            break
        if not pergunta:
            continue
        try:
            print(f"RESPOSTA: {chain.invoke(pergunta)}\n")
        except Exception as e:
            print(f"Erro ao responder: {e}\n")


if __name__ == "__main__":
    main()
