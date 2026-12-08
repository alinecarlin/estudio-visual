"""Render the two TikTok LIVE story pages from one campaign JSON."""

from html import escape
from os.path import relpath
from pathlib import Path
from runpy import run_path
from urllib.parse import quote

MODELO = Path(__file__).resolve().parent
ROOT = MODELO.parents[1]
ASSETS = ROOT / "assets"
CANVAS = (1080, 1920)
COMPONENTES = run_path(str(MODELO / "componentes.py"))
icon = run_path(str(ASSETS / "icones.py"))["icon"]
AMBIENCE = COMPONENTES["AMBIENCE"]
VIDRO = run_path(str(ASSETS / "liquid-glass/optica.py"))
MARCADOR = VIDRO["MARCADOR_VIDRO"]
finalizar = VIDRO["finalizar_vidro"]


def url(destino, arquivo):
    return quote(relpath(arquivo, destino).replace("\\", "/"), safe="/")


def asset(destino, arquivo):
    path = (ASSETS / arquivo).resolve()
    if not path.is_relative_to(ASSETS) or not path.is_file():
        raise ValueError(f"Recurso inválido em assets/: {arquivo}")
    return url(destino, path)


def mensagem(dados, tag="strong"):
    texto = escape(dados.get("texto", ""))
    destaque = dados.get("destaque")
    if destaque:
        separador = ("<br>" if dados.get("quebra") else " ") if texto else ""
        texto += f"{separador}<{tag}>{escape(destaque)}</{tag}>"
    return texto


def footer(dados):
    return f'<footer class="end"><p class="thanks">{mensagem(dados, "em")}</p></footer>'


def linhas(valores):
    return "<br>".join(escape(valor) for valor in valores)


def marca(dados, destino):
    if logo := dados.get("logo"):
        return (
            '<header class="brand brand-logo" translate="no">'
            f'<img src="{asset(destino, logo["arquivo"])}" width="{int(logo["largura"])}" '
            f'height="{int(logo["altura"])}" alt="{escape(logo["alternativo"])}"></header>'
        )
    ano = dados.get("ano")
    ano_html = f' <span class="year">{escape(ano)}</span>' if ano else ""
    return (
        '<header class="brand" translate="no">'
        f'<span class="live">{escape(dados["selo"])}</span>'
        f'<span class="fest">{escape(dados["nome"])}{ano_html}</span></header>'
    )


def titulo(dados):
    complemento = dados.get("complemento")
    extra = f' <span class="fest-accent">{escape(complemento)}</span>' if complemento else ""
    if ano := dados.get("ano"):
        extra += f' <span class="title-year">{escape(ano)}</span>'
    return (
        f'<h1 class="title">{escape(dados["linha"])} <span class="second" translate="no">'
        f'<em class="accent">{escape(dados["destaque"])}</em>{extra}</span></h1>'
    )


def card(tema, identificador, classe, heading, corpo):
    if tema == "liquid-glass":
        classe = f"glass-card {classe}"
        espessura = 60 if identificador == "agenda" else 70
        atributos = (
            f' data-optics="glass-{identificador}" data-glass-thickness="{espessura}"'
            f' style="--glass-refraction:url(#glass-{identificador})"'
        )
    else:
        atributos = ""
    return f'<section class="{classe}"{atributos}><h2 class="panel-title">{heading}</h2>{corpo}</section>'


def evento(dados):
    descricao = dados.get("descricao")
    classe = "event feature" if dados.get("destaque", bool(descricao)) else "event"
    detalhe = f"<small>{escape(descricao)}</small>" if descricao else ""
    return (
        f'<li class="{classe}"><span class="label">{escape(dados["rotulo"])}</span>'
        f'<strong>{escape(dados["valor"])}</strong>{detalhe}</li>'
    )


def imagem_hero(dados, destino):
    return (
        f'<img class="hero" src="{asset(destino, dados["arquivo"])}" width="{int(dados["largura"])}"'
        f' height="{int(dados["altura"])}" alt="{escape(dados["alternativo"])}">'
    )


def apresentacao(dados, tema, destino):
    categoria = dados.get("categoria")
    categoria_html = f'<p class="league">{escape(categoria)}</p>' if categoria else ""
    hero = dados.get("imagem")
    agenda = dados["agenda"]
    eventos = '<ol class="events">' + "".join(evento(item) for item in agenda["itens"]) + "</ol>"
    agenda_html = card(tema, "agenda", "agenda", icon("calendar") + escape(agenda["titulo"]), eventos)
    scene = "scene" if hero else "scene without-hero"
    intro = dados.get("mensagem", {})
    lead = ""
    if intro and tema not in intro.get("ocultar_em", ()):
        lead = f'<p class="lead">{mensagem(intro)}</p>'
    return (
        titulo(dados["titulo"])
        + categoria_html
        + lead
        + f'<div class="{scene}">'
        + (imagem_hero(hero, destino) if hero else "")
        + agenda_html + "</div>"
        + footer(dados["rodape"])
    )


def presente(dados, destino, moeda):
    coins = int(dados["moedas"])
    valor = f"{coins:,}".replace(",", ".")
    unidade = "moeda" if coins == 1 else "moedas"
    ingles = dados.get("ingles")
    traducao = f'<em class="gift-translation" lang="en" translate="no">{escape(ingles)}</em>' if ingles else ""
    detalhe = ""
    if desbloqueio := dados.get("desbloqueio"):
        pontos = f'{int(desbloqueio["pontos"]):,}'.replace(",", ".")
        detalhe = (
            f'<span class="gift-unlock">{icon("lock")}'
            f'<span>Desbloqueio {escape(desbloqueio["tipo"])}<br><strong>{pontos}</strong> pontos de recarga</span></span>'
        )
    largura = int(dados.get("largura", 1800))
    altura = int(dados.get("altura", 1800))
    recorte = dados.get("recorte")
    formato = ""
    if recorte:
        margens = " ".join(f"{int(valor)}px" for valor in recorte)
        formato = f' style="object-view-box: inset({margens})"'
    return (
        f'<figure class="gift"><img class="gift-art" src="{asset(destino, dados["imagem"])}" '
        f'width="{largura}" height="{altura}" alt=""{formato}>'
        f'<figcaption><span class="gift-name">{linhas(dados["nome"])}</span>{traducao}'
        f'<span class="gift-price"><img src="{moeda}" width="126" height="128" alt="">'
        f'<span>{valor} <small>{unidade}</small></span></span>{detalhe}</figcaption></figure>'
    )


def apoio(dados, tema, destino):
    acoes = "".join(
        f'<li class="action">{icon(item["icone"])}<span>{linhas(item["texto"])}</span></li>'
        for item in dados["acoes"]
    )
    nota = dados.get("nota")
    nota_html = ""
    if nota:
        equivalencia = nota.get("equivalencia")
        pontos = f'<span class="gift-equivalence">{escape(equivalencia)}</span>' if equivalencia else ""
        nota_html = f'<p class="gift-note">{mensagem(nota)}{pontos}</p>'
    grupos = []
    for indice, grupo in enumerate(dados.get("grupos", []), 1):
        itens = grupo["itens"]
        if not itens:
            continue
        moeda = asset(destino, "coin.png")
        ilustra = "".join(presente(item, destino, moeda) for item in itens)
        grade = f'<div class="gift-grid" style="--columns:{len(itens)}">{ilustra}</div>'
        classes = "gift-panel vault" if grupo.get("tipo") == "vault" else "gift-panel"
        grupos.append(card(tema, f"presentes-{indice}", classes, escape(grupo["titulo"]), grade))
    return (
        titulo(dados["titulo"])
        + f'<p class="lead">{mensagem(dados["mensagem"])}</p>'
        + f'<ul class="actions">{acoes}</ul>'
        + nota_html
        + "".join(grupos)
        + footer(dados["rodape"])
    )


def renderizar(conteudo, tema, destino):
    styles = [ASSETS / "fonts/fontes.css", MODELO / "base.css", MODELO / tema / "style.css"]
    if tema == "liquid-glass":
        styles.insert(0, ASSETS / "liquid-glass/glass-card.css")
    css = "\n".join(f'<link rel="stylesheet" href="{url(destino, style)}">' for style in styles)
    ambiente = AMBIENCE
    if tema == "default":
        ambiente = ambiente[:ambiente.index('\n<g class="light-traces"')] + "</svg>"
    elif tema == "signature":
        ambiente = ""
    theme_color = "#000000" if tema == "signature" else "#150c28"
    documents = {}
    paginas = (apresentacao(conteudo["apresentacao"], tema, destino), apoio(conteudo["apoio"], tema, destino))
    for numero, corpo in enumerate(paginas, 1):
        extra = " without-gifts" if numero == 2 and not conteudo["apoio"].get("grupos") else ""
        if tema == "signature":
            extra += " signature"
            if numero == 1 and conteudo["apresentacao"].get("imagem"):
                extra += " with-hero"
        documents[f"story{numero}.html"] = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width={CANVAS[0]}">
<meta name="theme-color" content="{theme_color}">
<title>{escape(conteudo["nome"])} — {numero}</title>
{css}
</head>
<body>
<main class="story s{numero}{extra}" data-preview>
{ambiente}
{MARCADOR if tema == "liquid-glass" else ""}
<div class="safe">{marca(conteudo["marca"], destino)}{corpo}</div>
</main>
</body>
</html>
"""
    return documents


def validar(pagina):
    cortes = pagina.locator(".safe").evaluate("""safe => {
        const limite = safe.getBoundingClientRect();
        const texto = document.createTreeWalker(safe, NodeFilter.SHOW_TEXT);
        const cortes = [];
        while (texto.nextNode()) {
            const node = texto.currentNode;
            if (!node.textContent.trim() || node.parentElement.closest('svg')) continue;
            const range = document.createRange();
            range.selectNodeContents(node);
            if ([...range.getClientRects()].some(rect =>
                rect.width && (rect.left < limite.left - 2 || rect.right > limite.right + 2
                    || rect.top < limite.top - 2 || rect.bottom > limite.bottom + 2))) {
                cortes.push(node.textContent.trim());
            }
        }
        return [...new Set(cortes)];
    }""")
    if cortes:
        raise ValueError("Texto fora da área segura: " + " / ".join(cortes[:3]))
