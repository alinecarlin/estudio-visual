"""Generate HTML and PNG previews for a model example or a saved generation."""

import argparse
import json
import re
import struct
from pathlib import Path
from runpy import run_path
from shutil import copyfile
from tempfile import NamedTemporaryFile

from playwright.sync_api import Error, sync_playwright

ROOT = Path(__file__).resolve().parent
MODELOS = ROOT / "modelos"
GERACOES = ROOT / "geracoes"


def slug(value):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value):
        raise argparse.ArgumentTypeError("Use letras minúsculas, números e hífens.")
    return value


def carregar(pagina, arquivo):
    pagina.goto(arquivo.as_uri(), wait_until="load")
    pagina.evaluate("""async () => {
        await document.fonts.ready;
        if ([...document.fonts].some(font => font.status === 'error')) {
            throw Error('Uma fonte não carregou.');
        }
        await Promise.all([...document.images].map(image => image.decode()));
    }""")


def captura(contexto, pasta, nome, html, tamanho, finalizar, validar):
    pagina = contexto.new_page()
    erros = []
    pagina.on("pageerror", lambda error: erros.append(str(error)))
    pagina.on("console", lambda message: erros.append(message.text) if message.type == "error" else None)
    with NamedTemporaryFile(dir=pasta, suffix=".html", delete=False) as temporario:
        temporario.write(html.encode("utf-8"))
    arquivo = Path(temporario.name)
    try:
        carregar(pagina, arquivo)
        if finalizar:
            final = finalizar(pagina, html)
            if final != html:
                html = final
                arquivo.write_text(html, encoding="utf-8", newline="\n")
                carregar(pagina, arquivo)
        if validar:
            validar(pagina)
        screenshot = pagina.locator("[data-preview]").screenshot(animations="disabled", scale="css")
        if erros:
            raise RuntimeError("; ".join(erros))
        if struct.unpack(">II", screenshot[16:24]) != tamanho:
            raise RuntimeError(f"Canvas incompatível com o modelo ({tamanho[0]} × {tamanho[1]}).")
        return html, screenshot
    except (Error, RuntimeError) as error:
        raise RuntimeError(f"{(pasta / nome).relative_to(ROOT)} — {error}") from error
    finally:
        pagina.close()
        arquivo.unlink()


def criar_geracao(parser, modelo, nome, destino, exemplo):
    if not nome:
        parser.error("Informe o nome da geração para usar --novo.")
    try:
        destino.mkdir(parents=True)
    except FileExistsError:
        parser.error(f"A geração {nome} já existe em {modelo}.")
    copyfile(exemplo, destino / "conteudo.json")
    print((destino / "conteudo.json").relative_to(ROOT))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modelo", nargs="?", type=slug, default="story-live-tiktok")
    parser.add_argument("geracao", nargs="?", type=slug, help="Pasta da peça em geracoes/. Sem ela, gera o exemplo do modelo.")
    parser.add_argument("--tema", type=slug, help="Gera somente este tema.")
    parser.add_argument("--novo", action="store_true", help="Cria a geração a partir do exemplo, sem sobrescrever arquivos.")
    args = parser.parse_args()

    modelo = MODELOS / args.modelo
    fonte = modelo / "renderizar.py"
    if not fonte.is_file():
        parser.error(f"Modelo desconhecido: {args.modelo}")
    exemplo = modelo / "conteudo-exemplo.json"
    destino = GERACOES / args.modelo / args.geracao if args.geracao else modelo
    arquivo = destino / "conteudo.json" if args.geracao else exemplo
    temas = sorted(path.name for path in modelo.iterdir() if (path / "style.css").is_file())
    if args.tema and args.tema not in temas:
        parser.error(f"Tema desconhecido: {args.tema}. Disponíveis: {', '.join(temas)}.")
    if args.novo:
        criar_geracao(parser, args.modelo, args.geracao, destino, exemplo)
    if not arquivo.is_file():
        parser.error(f"Conteúdo ausente: {arquivo.relative_to(ROOT)}.")

    saidas = []
    try:
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        renderer = run_path(str(fonte))
        tamanho = renderer["CANVAS"]
        with sync_playwright() as playwright:
            navegador = playwright.chromium.launch(channel="chrome")
            contexto = navegador.new_context(viewport={"width": tamanho[0], "height": tamanho[1]})
            for tema in (args.tema,) if args.tema else temas:
                pasta = destino / tema
                pasta.mkdir(parents=True, exist_ok=True)
                for nome, html in renderer["renderizar"](dados, tema, pasta).items():
                    final, png = captura(
                        contexto, pasta, nome, html, tamanho, renderer.get("finalizar"), renderer.get("validar")
                    )
                    saidas.append((pasta, nome, final, png))
            navegador.close()
    except (Error, KeyError, OSError, TypeError, ValueError, RuntimeError) as error:
        parser.exit(1, f"Falha ao gerar {arquivo.relative_to(ROOT)}: {error}\n")

    for pasta, nome, html, png in saidas:
        (pasta / nome).write_text(html, encoding="utf-8", newline="\n")
        preview = pasta / "previews" / f"{Path(nome).stem}-preview.png"
        preview.parent.mkdir(exist_ok=True)
        preview.write_bytes(png)
        print(preview.relative_to(ROOT))


if __name__ == "__main__":
    main()
