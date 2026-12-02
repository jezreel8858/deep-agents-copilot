# Usar o Git Bash no terminal dos agents do VS Code (Windows)

## Resumo

| Contexto | Shell usado | Configurável? |
|---|---|---|
| Terminal integrado do VS Code | Git Bash (após este guia) | Sim |
| Agents locais (ferramenta de terminal integrada do chat) | Git Bash (após este guia) | Sim |
| **Session target = Copilot** (Copilot CLI / agent host) | PowerShell (`pwsh.exe` ou `powershell.exe`) | **Não** (limitação atual) |

> No VS Code 1.147 / Copilot CLI 1.0.39, a documentação oficial informa que
> `chat.tools.terminal.terminalProfile.*` "não configura o shell padrão do Copilot".
> A inspeção do runtime (`app.js` do Copilot CLI) confirma que, no Windows, a ferramenta
> de shell é fixada em PowerShell, sem variável de ambiente ou setting para trocar.

## Pré-requisitos

- Git for Windows instalado (verifique: `C:\Program Files\Git\bin\bash.exe`).
- Se estiver em outro caminho, ajuste `path` nos settings abaixo.

## Configuração (já aplicada em `.vscode/settings.json`)

```jsonc
{
  "terminal.integrated.profiles.windows": {
    "Git Bash": {
      "path": "C:\\Program Files\\Git\\bin\\bash.exe",
      "args": ["--login", "-i"],
      "icon": "terminal-bash"
    }
  },
  "terminal.integrated.defaultProfile.windows": "Git Bash",
  "chat.tools.terminal.terminalProfile.windows": {
    "path": "C:\\Program Files\\Git\\bin\\bash.exe",
    "args": ["--login"],
    "icon": "terminal-bash"
  }
}
```

Para valer em todos os projetos, copie o bloco para o `settings.json` de usuário
(`Ctrl+Shift+P` → *Preferences: Open User Settings (JSON)*).

## Como verificar

1. Abra um novo terminal (`Ctrl+Shift+'`): o prompt deve ser do bash.
2. Em um agent local, peça: `rode "echo $BASH_VERSION"`; deve imprimir a versão do bash.
3. Em uma sessão com target **Copilot**, o mesmo comando ainda executa em PowerShell.

## Sessões com target = Copilot

Não há setting que troque o shell padrão. Alternativas:

- **Prefixar o comando** com Git Bash, por exemplo:
  `& "C:\Program Files\Git\bin\bash.exe" -lc "<comando>"`.
- **Instrução permanente**: adicionar em `.github/copilot-instructions.md` uma diretriz como
  "em Windows, execute comandos de shell via `bash.exe -lc`".
- **Carregar o perfil do PowerShell** antes de cada comando com
  `chat.agentHost.shellTool.initScript.enabled: true` (útil para aliases/funções, não troca o shell).
- Acompanhe as release notes do VS Code: um seletor de shell para o Copilot pode surgir futuramente.

## Referências

- VS Code: *Use tools with agents* — seção "Run terminal commands" (`https://code.visualstudio.com/docs/agents/run/tools`).
