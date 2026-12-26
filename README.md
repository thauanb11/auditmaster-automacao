# AuditMaster — automação de navegador via CDP

Camada de automação do **AuditMaster**, um sistema em desenvolvimento para automatizar consultas e o gerenciamento de documentos fiscais em um escritório de contabilidade.

Em vez de usar Selenium ou Playwright, este projeto conversa diretamente com o Google Chrome pelo **Chrome DevTools Protocol (CDP)**, via WebSocket — o mesmo protocolo das ferramentas de desenvolvedor do navegador. Esta é a versão pública e sanitizada do projeto: contém apenas a camada de automação, sem dados, credenciais ou rotinas de cliente.

> **Estado atual:** em desenvolvimento. Hoje a automação abre o Chrome com depuração remota, conecta via CDP e identifica as abas abertas.

## O problema

Rotinas fiscais envolvem muito trabalho manual e repetitivo no navegador: abrir sistemas, localizar abas, consultar e organizar documentos. Automatizar isso exige controlar um navegador real, com sessões logadas — e entender o protocolo por baixo das bibliotecas prontas dá controle fino sobre esse processo, além de deixar o projeto leve: a única dependência externa é o `websocket-client`.

## Como funciona

1. `iniciar_chrome()` localiza o executável do Chrome e o abre com `--remote-debugging-port`, usando um perfil dedicado e isolado do perfil pessoal.
2. `conectar_chrome()` consulta `http://localhost:<porta>/json/version` para descobrir a URL do WebSocket de depuração, aguardando o Chrome ficar pronto, e abre a conexão com timeout.
3. `enviar_comando()` envia comandos CDP em JSON. `listar_abas()` usa `Target.getTargets` e filtra os alvos do tipo `page`; `encontrar_aba()` localiza uma aba pela URL.

## Tecnologias

- **Python** (biblioteca padrão: `subprocess`, `urllib`, `json`, `os`, `time`)
- **websocket-client** — única dependência externa
- **Chrome DevTools Protocol (CDP)** — sem Selenium/Playwright

## Pré-requisitos

- Windows, com o Google Chrome instalado
- Python 3.10 ou superior

## Como rodar a demonstração

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

cd backend
python main.py
```

O script abre o Chrome com um perfil dedicado (criado em `data/chrome-profile/`), conecta via CDP, procura a aba do Google e imprime o resultado.

## Segurança

A porta de depuração remota dá controle total do navegador a quem conectar nela. Por isso ela é usada só localmente (`localhost`, porta não padrão, origem restrita) e nunca deve ser exposta na rede. O perfil dedicado e qualquer download ficam fora do Git (`.gitignore`), e nenhuma credencial fica no código.

## Roadmap

- [x] Abrir o Chrome com depuração remota e perfil dedicado
- [x] Conectar via CDP/WebSocket e identificar abas abertas
- [x] Conexão confiável: espera com novas tentativas, timeouts e fechamento limpo
- [ ] Cliente CDP com comandos parametrizados (navegar, avaliar JavaScript, baixar arquivos)
- [ ] Testes automatizados com pytest e mocks das respostas do CDP
- [ ] Rotina demonstrável ponta a ponta com dados fictícios

## Licença

Este projeto está sob a licença [MIT](LICENSE).

## Autor

Thauan Bruno Guedes — estudante de Engenharia de Computação (IFPB) e desenvolvedor full stack júnior, com foco em backend, automação e IA aplicada.
GitHub: [@thauanb11](https://github.com/thauanb11) · LinkedIn: [devthauanbruno](https://www.linkedin.com/in/devthauanbruno)
