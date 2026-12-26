from browser.chrome import (
    conectar_chrome,
    encontrar_aba,
    fechar_conexao,
    iniciar_chrome,
)


def main():
    iniciar_chrome()

    conexao = None
    try:
        conexao = conectar_chrome()
        aba = encontrar_aba(conexao, "https://www.google.com/")

        if aba is None:
            print("Aba não encontrada. Abra o Google no Chrome e tente de novo.")
        else:
            print(f"Aba encontrada: {aba['title']} ({aba['url']})")
    except (TimeoutError, ConnectionError, OSError) as erro:
        print(f"Não foi possível conectar ao Chrome: {erro}")
    finally:
        fechar_conexao(conexao)


if __name__ == "__main__":
    main()
