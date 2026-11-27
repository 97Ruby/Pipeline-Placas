from pathlib import Path

import cv2
import numpy as np


PASTA_PROJETO = Path(__file__).resolve().parent
PASTA_IMAGENS = PASTA_PROJETO / "placas_exercício"


def localizar_placa(imagem):
    altura, largura = imagem.shape[:2]
    cinza = cv2.cvtColor(imagem, cv2.COLOR_BGR2GRAY)
    filtrada = cv2.GaussianBlur(cinza, (5, 5), 0)
    bordas = cv2.Canny(filtrada, 50, 150)
    # O fechamento une trechos da moldura antes da busca pelos contornos.
    kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT, (max(15, largura // 40), max(3, altura // 100))
    )
    bordas = cv2.morphologyEx(bordas, cv2.MORPH_CLOSE, kernel)
    contornos, _ = cv2.findContours(
        bordas, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE
    )

    candidatos = []
    candidatos_geometricos = []
    for contorno in contornos:
        x, y, w, h = cv2.boundingRect(contorno)
        proporcao = w / h if h else 0
        if (
            2.5 <= proporcao <= 7.5
            and largura * 0.08 <= w <= largura * 0.9
            and altura * 0.02 <= h <= altura * 0.35
        ):
            if proporcao > 5.2:
                centro_y = y + h // 2
                h = int(w / 4.0)
                y = max(0, centro_y - h // 2)

            candidatos_geometricos.append((w * h, x, y, w, h))
            caracteres = contar_caracteres(
                cinza[y + int(h * 0.25):y + int(h * 0.9), x:x + w]
            )
            if 5 <= caracteres <= 9:
                pontuacao = w * h / (
                    1 + abs(w / h - 4.0) * 0.5 + abs(caracteres - 7)
                )
                candidatos.append((pontuacao, x, y, w, h))

    hsv = cv2.cvtColor(imagem, cv2.COLOR_BGR2HSV)
    azul = cv2.inRange(hsv, (85, 20, 15), (145, 255, 255))
    faixas_azuis, _ = cv2.findContours(
        azul, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )
    for faixa in faixas_azuis:
        x, y, w, h = cv2.boundingRect(faixa)
        proporcao = w / h if h else 0
        if w < largura * 0.08 or h > altura * 0.25 or proporcao < 2.5:
            continue

        if proporcao > 6.5:
            altura_placa = int(w / 4.0)
            y = max(0, y - int(altura_placa * 0.05))
            h = altura_placa

        if h == 0 or w / h < 2.5 or w / h > 7.5:
            continue

        caracteres = contar_caracteres(
            cinza[y + int(h * 0.25):y + int(h * 0.9), x:x + w]
        )
        if 5 <= caracteres <= 9:
            pontuacao = w * h / (
                1 + abs(w / h - 4.0) * 0.5 + abs(caracteres - 7)
            )
            candidatos.append((pontuacao, x, y, w, h))
        else:
            candidatos_geometricos.append((w * h, x, y, w, h))

    if not candidatos:
        candidatos = candidatos_geometricos
    if not candidatos:
        raise ValueError("Não foi possível localizar a placa.")

    _, x, y, w, h = max(candidatos, key=lambda candidato: candidato[0])
    margem_x = int(w * 0.04)
    margem_y = int(h * 0.1)
    x1 = max(0, x - margem_x)
    y1 = max(0, y - margem_y)
    x2 = min(largura, x + w + margem_x)
    y2 = min(altura, y + h + margem_y)
    return imagem[y1:y2, x1:x2]


def contar_caracteres(linha):
    _, binaria = cv2.threshold(
        linha, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    )
    quantidade, _, estatisticas, _ = cv2.connectedComponentsWithStats(
        binaria, 8
    )
    return sum(
        1
        for componente in estatisticas[1:quantidade]
        if componente[3] >= linha.shape[0] * 0.4
        and componente[2] >= linha.shape[1] * 0.015
        and componente[2] <= linha.shape[1] * 0.25
    )


def preparar_placa(recorte):
    altura, largura = recorte.shape[:2]
    texto = recorte[
        int(altura * 0.25):int(altura * 0.92),
        int(largura * 0.08):int(largura * 0.96),
    ]
    cinza = cv2.cvtColor(texto, cv2.COLOR_BGR2GRAY)
    ampliada = cv2.resize(
        cinza, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC
    )
    filtrada = cv2.GaussianBlur(ampliada, (3, 3), 0)
    return cv2.copyMakeBorder(
        filtrada, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255
    )


def carregar_placas():
    if not PASTA_IMAGENS.is_dir():
        raise FileNotFoundError(f"Pasta de imagens não encontrada: {PASTA_IMAGENS}")

    for caminho in sorted(PASTA_IMAGENS.iterdir()):
        if caminho.suffix.lower() not in {".jpg", ".jpeg", ".png", ".bmp"}:
            continue

        dados_imagem = np.fromfile(caminho, dtype=np.uint8)
        imagem = cv2.imdecode(dados_imagem, cv2.IMREAD_COLOR)
        if imagem is None:
            raise ValueError(f"Não foi possível abrir a imagem: {caminho.name}")

        try:
            recorte = localizar_placa(imagem)
        except ValueError:
            yield caminho.name, None
            continue

        yield caminho.name, preparar_placa(recorte)
