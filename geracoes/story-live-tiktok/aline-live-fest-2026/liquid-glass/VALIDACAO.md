# Validação técnica e visual

## Refração e desfoque progressivo

- Verificados no Chromium os três cards da campanha e a Agenda do exemplo, com deslocamento visível nos quatro lados ao comparar capturas sobre um fundo listrado.
- A comparação com o deslocamento zerado preservou o centro pixel a pixel. Os dois stories da campanha e os dois stories de exemplo foram renderizados em 1080 × 1920 px.

## Perfil convexo e brilho especular

- Os três cards abrem no Chromium e usam mapas de desvio orientados pela normal do perímetro. A máscara do centro é zerada nos mapas de refração e de brilho.
- Uma comparação de captura com o deslocamento ligado e zerado, sobre um fundo listrado, confirmou o efeito nas quatro bordas de cada card.
- Os PNGs regenerados medem 1080 × 1920 px.

### Verificação anterior do card compartilhado

- No Chromium, Agenda, Presentes FEST e Presentes do Cofre usam a mesma classe de card e um mapa específico para sua geometria.
- Com um fundo de teste listrado, a comparação com deslocamento ativo e zerado mostrou mudanças nos quatro lados de cada painel. Os mapas têm máscara zerada no centro.
- Os dois previews do modelo continuam em 1080 × 1920 px.

## Versão anterior em CSS

- O fundo da Agenda e dos dois painéis de presentes usa desfoque de 5 px. Os títulos, valores e ilustrações ficam fora do efeito.
- Os dois stories foram renderizados no Chromium e os PNGs continuam em 1080 × 1920 px.

## Versão anterior com refração SVG

- Os dois stories abriram como arquivos locais no Chromium.
- Agenda, Presentes FEST e Presentes do Cofre foram comparados com o deslocamento SVG ativo e zerado. A comparação RGB mostrou mudanças nas bordas e zero diferenças a mais de 20 px do perímetro.
- O conteúdo dos HTMLs coincide com o da pasta default.


## Revisão de recortes, tipografia e presentes

- Renderização local em Chromium de 1080 × 1920 px, com fontes itálicas, degradês no título, ícones Lucide e sem os filtros SVG que delimitavam as luzes de fundo.
- Revisão visual dos dois stories em prévia de 396 px de largura. As oito linhas de preço ficam dentro das respectivas colunas, com pelo menos 10 px entre valores vizinhos.
- Os oito PNGs no ZIP são os originais RGBA do projeto, em 1800 × 1800 px, com transparência verificada nas bordas.

## Versão anterior para Instagram Stories

- Os dois HTMLs abriram diretamente no Chromium, com fontes e imagens locais, sem erros de console e sem requisições externas.
- O conteúdo textual dos dois stories ficou dentro das margens de composição de 250 px acima e abaixo e 76 px nas laterais. Os oito preços couberam nas colunas e o painel do Cofre ficou 25 px acima do rodapé.
- As datas da agenda e os oito preços conferem com o projeto. As três traduções e os requisitos de desbloqueio do Cofre vieram da imagem de referência enviada.
- Em uma janela de 760 × 600 px, a rolagem vertical chegou ao rodapé nos dois stories e a horizontal chegou à borda do canvas.
- Os PNGs exportados medem 1080 × 1920 px e foram revisados em uma prévia de 396 px de largura.

## Registro da versão anterior

### Valores dos presentes e rolagem

- Story 2 aberto diretamente no Chromium a partir do HTML local. Os oito preços conferem com a imagem de referência e todos os ícones carregaram.
- No preview de 1080 × 1920 px, as oito faixas de preço cabem em suas colunas e há 30 px entre o painel do Cofre e o rodapé.
- Em uma janela de 760 × 600 px, a rolagem vertical chegou ao rodapé nos dois stories. A rolagem horizontal também chegou à borda do canvas.

### Registro anterior à inclusão dos preços

- Máscara única no avatar: opacidade integral até 87%, transição progressiva até 96,35%. Última linha não transparente do asset original: 1927 de 2000 (índice zero).
- Sem alterações no HTML, nos posicionamentos ou nos demais estilos; .scene-light continua ausente.
- Os nove PNGs foram comparados por SHA-256 aos arquivos aprovados: todos idênticos.
- Story 2: comparação RGB pixel a pixel com o preview anterior: nenhuma diferença.
- Story 1: diferença restrita ao retângulo de pixels (392, 1422, 1041, 1496) (extremidade inferior do avatar). Revisão visual ampliada: sem linha horizontal perceptível, preservando detalhes acima do fade.
- Os dois previews medem 1080 × 1920 px.
- Todos os links locais relativos resolvem para arquivos presentes no pacote; não há JavaScript nem URLs de dependências externas.
- Chromium offline: todos os 9 PNGs decodificados; CSS aplicado; sem erros de console na renderização com recursos locais incorporados em memória; sem overflow horizontal dos componentes verificados.

### Limitações do teste anterior
A abertura direta de file:// foi tentada, mas o Chromium administrado do ambiente bloqueia a navegação com ERR_BLOCKED_BY_ADMINISTRATOR. Portanto, a execução direta via file:// e a ausência de erros de console nesse modo não puderam ser comprovadas. Para os previews, o conteúdo exato dos HTMLs e CSS do pacote foi renderizado em Chromium offline, resolvendo os recursos relativos da cópia extraída e incorporando-os em memória, sem servidor. A pilha de fontes do sistema é a mesma da versão anterior; os arquivos de fonte não são incluídos, e não se garante igualdade tipográfica em outros computadores.
