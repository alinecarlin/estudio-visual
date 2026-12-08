# Story para live do TikTok

Este modelo gera dois stories em 1080 × 1920, com os temas `default`, `liquid-glass` e `signature`. Edite o conteudo.json da geração para mudar a campanha. O conteudo-exemplo.json é a base usada para criar novas gerações.

- apresentacao define título, texto, agenda e rodapé. imagem e categoria são opcionais. A mensagem pode listar temas em `ocultar_em`.
- apoio define título, convite, ações, grupos de presentes e rodapé. O mesmo modelo aceita lives sem presentes.
- Arquivos de imagem devem estar em assets/ e os caminhos no JSON são relativos a essa pasta.

`base.css` guarda a composição comum. Cada tema define seu tratamento visual e pode ajustar a disposição dos componentes. `renderizar.py` monta os três temas com os mesmos componentes e sinaliza texto fora das margens do story. As fontes e os ícones são carregados de assets/.

No Liquid Glass, a exportação mede cada card no Chromium e gera seu mapa de refração e brilho. O card compartilhado, incluindo CSS e óptica, fica em assets/liquid-glass/ na raiz. Mudar a altura da agenda recalibra os mapas durante a geração.

A óptica usa o perfil convexo descrito no [artigo de Kube](https://kube.io/blog/liquid-glass-css-svg/). A refração se funde com o fundo em uma transição de desfoque, de 1,05 px perto do contorno a 3,4 px no centro. O brilho especular acompanha a orientação da borda e é composto em modo Screen. Mapas de cards com a mesma geometria são reaproveitados em uma mesma geração.

No Signature, o primeiro story usa uma composição de pôster, com retrato de largura total quando há imagem no JSON, título sobre a transição para o preto e agenda em uma moldura retangular. O segundo dedica o espaço às ações e aos presentes. As fontes locais Caprasimo, Montserrat e Water Brush têm licenças SIL Open Font License em `assets/fonts/`.
