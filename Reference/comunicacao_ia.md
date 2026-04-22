# Comunicação com a IA (Google Gemini)

## Visão Geral
Para receber os dados do aluno e devolver uma proposta estruturada de GDD, utilizaremos o **Google Gemini** (através da SDK `google-generativeai`).

## Engenharia de Prompt Eficiente (Economia de Tokens)
Para manter o consumo de tokens o menor possível, a comunicação com o Gemini será estritamente enxuta, enviando os parâmetros como se fosse uma string estruturada ou JSON, e exigindo como saída *apenas* JSON.

### Estrutura do Input (Prompt)
```text
System: Você é um Game Designer Especialista. Responda estritamente com um JSON limpo, sem marcações markdown de código.
User:
Aluno:{nome},{idade}
Plataforma:{plataforma_alvo}
Ref:{jogos_selecionados}
Task: Qual o estilo de jogo ideal para este aluno criar nesta plataforma? Gere um conceito básico (GDD).
Format: {"titulo":"", "estilo_sugerido":"", "justificativa_plataforma":"", "historia":"", "mecanicas":[], "vitoria":"", "derrota":""}
```
*Nota: Ao evitar frases longas no input ("Olá, meu nome é... e eu gostaria de..."), economizamos tokens na requisição.*

### Tratamento e Validação (Parse)
- O Python receberá a resposta bruta (Raw String).
- Utilizaremos a biblioteca `json` para carregar (`json.loads()`).
- Antes do parse, é válido limpar possíveis resíduos de blocos de markdown que a IA às vezes gera (como \`\`\`json e \`\`\`).
- Se houver falha no parser, o sistema deve apresentar uma notificação visual via PySide6 informando o erro e pedindo para tentar novamente.

## Parametrização da IA
- **Temperature**: Manter por volta de `0.7`, proporcionando criatividade para o design do jogo, mas não sendo caótico a ponto de quebrar a estrutura do JSON.
