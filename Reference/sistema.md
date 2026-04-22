# Sistema e Fluxo Principal

## Arquitetura
A aplicação adotará um padrão modular separando:
1. **Interface (UI/PySide6)**: Lida apenas com a captura visual e efeitos de glassmorphism.
2. **Controller (Lógica)**: Gerencia as transições de tela e regras de negócio.
3. **Serviços**: Comunicação com APIs externas.

## Integração com IGDB (Busca de Jogos)
- A pesquisa de jogos utilizará a **IGDB API**.
- **Autenticação**: O app requer credenciais da Twitch (Client ID e Access Token), que deverão ser incluídas via variáveis de ambiente (`.env`).
- **Funcionalidade**: Quando o aluno digitar o nome do jogo, o Controller fará uma requisição assíncrona para a IGDB (trazendo capa e título) e as injetará no grid visual feito em PySide6.

## Fluxo das Telas do Aplicativo
1. **Tela 1: Boas Vindas**: Input para `Nome` e `Idade`.
2. **Tela 2: Busca de Referências**: 
   - Campo de pesquisa que bate na IGDB.
   - O aluno seleciona uma quantidade limitada de jogos (ex: 3 jogos) que ele gosta para servirem de referência.
3. **Tela 3: Configurações do Projeto**: 
   -Level do aluno (0, 1 , 2, 3, 4)
   - Seleção da **Plataforma Alvo** (ex: Mobile, PC, Console, Web).
   - Tempo estimado para Desenvolvimento 
   - O jogo é 2D ou 3D?
   - Perguntas adicionais baseadas nos jogos de referência para obter o máximo de detalhes possíveis.
   - Engine escolhida pelo aluno (Unreal, Unity, GameMaker, RPG Maker, Godot, Gdevelop, Construct, Scratch, Roblox Studio ou Outra).
4. **Tela 4: Loading de IA**: Tela de processamento animada, enquanto os dados são enviados e processados pelo Gemini.
5. **Tela 5: Resultado GDD**: Apresenta a análise gerada pela IA (título, mecânicas, história) em um formato de leitura, oferece um botão proeminente "Salvar PDF na Pasta do Projeto", alterar e gerar novamente ou solicitar uma modificação.

