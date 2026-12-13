# InfoAssist

Portal de solicitações de manutenção do IFRN, estruturado com Flask, Jinja/HTML, CSS, JavaScript, serviços e modelos, seguindo a organização do Física Flow.

## O que funciona

- Cadastro de clientes com nome, e-mail, telefone, vínculo, campus, matrícula/SIAPE e senha.
- Acesso do cliente e área com histórico de solicitações.
- Envio de solicitação de manutenção, inicialmente pendente de aprovação.
- Painel da equipe para aceitar ou recusar pedidos com mensagem/justificativa.
- Atualização do atendimento pelas etapas de recebimento, análise, manutenção, conclusão ou sem reparo.
- Consulta pública por número e código, além do histórico privado na conta do cliente.
- Avaliação após conclusão: serviço, equipe técnica e plataforma (notas de 1 a 5), com comentário editável.
- Painel de avaliações com médias e filtro por nota e período.
- SQLite persistente em `instance/infoassist.sqlite`.

## Executar no Windows

1. Instale Python 3.10 ou superior.
2. No diretório do projeto, crie e ative um ambiente virtual:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Instale as dependências e inicie o site:

   ```powershell
   python -m pip install -r requirements.txt
   python run.py
   ```

4. Abra http://127.0.0.1:5000.

A primeira inicialização cria automaticamente o banco SQLite e uma conta de equipe para demonstração:

- Usuário: `tecnico`
- Senha: `ifrn2025`

Clientes criam suas próprias contas pela tela inicial. Altere `SECRET_KEY` por variável de ambiente antes de publicar o sistema. Os arquivos CSS e JavaScript ficam em `app/static/`; as páginas HTML ficam em `app/templates/`.
