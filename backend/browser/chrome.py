import os
import subprocess
import time
import urllib.request
import urllib.error
import json
import websocket

PORTA_DEBUG = 19222


def encontrar_chrome():
    local_app_data = os.getenv("LOCALAPPDATA")

    caminhos = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]

    if local_app_data is not None:
        caminhos.append(
            os.path.join(
                local_app_data,
                "Google",
                "Chrome",
                "Application",
                "chrome.exe"
            )
        )

    for caminho in caminhos:
        if os.path.exists(caminho):
            return caminho

    raise FileNotFoundError("Google Chrome não encontrado.")


def iniciar_chrome():
    chrome = encontrar_chrome()

    arquivo_atual = os.path.abspath(__file__)

    pasta_browser = os.path.dirname(arquivo_atual)
    pasta_backend = os.path.dirname(pasta_browser)
    raiz_projeto = os.path.dirname(pasta_backend)

    perfil_chrome = os.path.join(
        raiz_projeto,
        "data",
        "chrome-profile"
    )

    os.makedirs(perfil_chrome, exist_ok=True)

    comando = [
        chrome,
        f"--remote-debugging-port={PORTA_DEBUG}",
        f"--remote-allow-origins=http://localhost:{PORTA_DEBUG}",
        f"--user-data-dir={perfil_chrome}"
    ]

    subprocess.Popen(comando)


def obter_websocket_url(tempo_limite=15, intervalo=0.5):
    """Espera o Chrome ficar pronto e retorna a URL do WebSocket do CDP.

    Tenta consultar /json/version repetidamente até o tempo limite,
    em vez de falhar se o Chrome ainda estiver abrindo.
    """
    url = f"http://localhost:{PORTA_DEBUG}/json/version"
    prazo_final = time.monotonic() + tempo_limite
    ultimo_erro = None

    while time.monotonic() < prazo_final:
        try:
            with urllib.request.urlopen(url, timeout=2) as resposta:
                conteudo = resposta.read().decode("utf-8")
            dados = json.loads(conteudo)
            return dados["webSocketDebuggerUrl"]
        except (urllib.error.URLError, ConnectionError, KeyError) as erro:
            ultimo_erro = erro
            time.sleep(intervalo)

    raise TimeoutError(
        f"O Chrome não respondeu na porta {PORTA_DEBUG} "
        f"em {tempo_limite} segundos. Último erro: {ultimo_erro}"
    )


# Nome antigo mantido por compatibilidade.
verificar_chrome = obter_websocket_url


def conectar_chrome(tempo_limite=15, timeout=10):
    websocket_url = obter_websocket_url(tempo_limite=tempo_limite)

    conexao = websocket.create_connection(websocket_url, timeout=timeout)
    conexao.settimeout(timeout)
    return conexao


def fechar_conexao(conexao):
    if conexao is None:
        return
    try:
        conexao.close()
    except Exception:
        pass


def enviar_comando(conexao, metodo):

    comando = {
        "id": 1,
        "method": metodo
    }

    mensagem = json.dumps(comando)
    conexao.send(mensagem)
    resposta = conexao.recv()
    return json.loads(resposta)


def listar_abas(conexao):
    resposta = enviar_comando(conexao, "Target.getTargets")
    targets = resposta["result"]["targetInfos"]

    abas = []

    for target in targets:
        if target["type"] == "page":
            abas.append(target)
    return abas


def encontrar_aba(conexao, url):
    abas = listar_abas(conexao)
    for aba in abas:
        if aba["url"].rstrip("/") == url.rstrip("/"):
            return aba

    return None
