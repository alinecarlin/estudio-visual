# Estúdio Visual

modelos/ guarda formatos e temas reutilizáveis. geracoes/ guarda cada campanha e os seus arquivos finais. assets/ concentra imagens, fontes, ícones e o componente Liquid Glass.

    assets/
    ├── fonts/
    └── liquid-glass/
    modelos/
    └── story-live-tiktok/
        ├── conteudo-exemplo.json
        ├── default/previews/
        ├── liquid-glass/previews/
        └── signature/previews/
    geracoes/
    └── story-live-tiktok/
        └── aline-live-fest-2026/
            ├── conteudo.json
            ├── default/previews/
            ├── liquid-glass/previews/
            └── signature/previews/

## Gerar

Requer Python, Google Chrome e Playwright. Instale o Playwright uma vez com python -m pip install playwright.

Na raiz do projeto:

    python gerar_previews.py story-live-tiktok
    python gerar_previews.py story-live-tiktok aline-live-fest-2026
    python gerar_previews.py story-live-tiktok minha-live --novo

O primeiro comando gera a demonstração dos três temas. O segundo regenera a campanha da Aline. O terceiro cria uma campanha com o conteúdo de exemplo e gera seus HTMLs e PNGs. Ele recusa um nome já usado. Edite o conteudo.json dentro da nova campanha e rode o mesmo comando sem --novo. Acrescente `--tema default`, `--tema liquid-glass` ou `--tema signature` para exportar somente um tema.

O gerador aguarda imagens e fontes, valida o canvas e salva os PNGs dentro de previews/ de cada tema. Cada tema recebe o mesmo conteúdo. É possível abrir os HTMLs diretamente no Chrome. Ao copiar o projeto, mantenha assets/, modelos/ e geracoes/ juntos.

## Adicionar outro formato

Cada formato tem uma pasta em modelos/, um conteudo-exemplo.json, um renderizar.py e os CSS dos seus temas. Comece com default e liquid-glass. O renderizador declara CANVAS como (largura, altura) e expõe renderizar(conteudo, tema, destino), que devolve os HTMLs por nome de arquivo. Cada página identifica o elemento de exportação com data-preview. O gerador da raiz usa o mesmo fluxo para qualquer quantidade de páginas e qualquer canvas que o formato declarar.

Os renderizadores podem expor finalizar(pagina, html) para ajustar a página após carregar fontes e imagens, e validar(pagina) para checar o layout. O módulo assets/liquid-glass/optica.py já oferece finalizar_vidro para medir os cards e embutir os mapas. O card visual está em assets/liquid-glass/glass-card.css. Os SVGs gerados são incorporados aos HTMLs de saída, com as dimensões reais de cada card.
