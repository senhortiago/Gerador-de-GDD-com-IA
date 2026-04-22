# Diretrizes Estéticas do Gerador de GDD

## Visão Geral
O aplicativo utilizará **PySide6** para a construção da interface gráfica, garantindo compatibilidade multiplataforma, performance e suporte a personalização visual avançada através de Qt Style Sheets (QSS).

## Paleta de Cores
A paleta principal gira em torno de tons avermelhados, transmitindo energia e modernidade, mantendo o contraste necessário para leitura confortável.
- **Estética**: `Dark Neon Red`
- **Cor Primária (Fundo Escuro)**: `#1A0B0C` (Preto avermelhado profundo)
- **Vermelho Destaque (Accent)**: `#E63946` ou `#FF4D4D` (Para botões e elementos interativos)
- **Texto Principal**: `#F8F9FA` (Branco/Gelo)
- **Texto Secundário**: `#A89F9F` (Cinza avermelhado)

## Glassmorphism (Efeito Vidro)
O "excesso de glassmorphism" será a principal marca visual do app. No PySide6, isso é alcançado através de janelas com fundo translúcido e widgets com efeitos de blur.
- **Painéis e Cards**: Fundo com `rgba(255, 77, 77, 0.1)` (Vermelho altamente transparente).
- **Bordas**: Bordas finas e translúcidas, ex: `1px solid rgba(255, 255, 255, 0.2)`.
- **Blur/Desfoque**: Utilizar `QGraphicsBlurEffect` nos widgets e configurar o SO (com bibliotecas adicionais, se necessário) para permitir que a janela principal borre o fundo do desktop.
- **Sombras**: Drop shadows intensas ao redor dos painéis flutuantes (usando `QGraphicsDropShadowEffect`).

## Tipografia
- Recomenda-se o uso de uma fonte sem serifa moderna, como **Inter**, **Roboto** ou **Poppins**.

## Estrutura UI (PySide6)
- Janela sem bordas padrão do SO (`Qt.FramelessWindowHint`).
- Layouts limpos (`QVBoxLayout`/`QHBoxLayout`) com grande espaçamento (`spacing`, `margins`) para que os painéis pareçam "flutuar" no espaço.
