from pathlib import Path
import shutil

import cv2
import pytesseract

from processamento import PASTA_PROJETO, carregar_placas


def main():
    if shutil.which("tesseract") is None:
        caminho_padrao = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
        if caminho_padrao.is_file():
            pytesseract.pytesseract.tesseract_cmd = str(caminho_padrao)

    try:
        pytesseract.get_tesseract_version()
    except pytesseract.TesseractNotFoundError as erro:
        raise RuntimeError(
            "Tesseract não encontrado. Instale o Tesseract OCR e configure o PATH."
        ) from erro

    resultados = []
    for nome_imagem, placa in carregar_placas():
        if placa is None:
            resultados.append(f"{nome_imagem}: PLACA_NAO_LOCALIZADA")
            print(resultados[-1])
            continue

        imagem_sem_margem = placa[20:-20, 20:-20]
        _, binaria = cv2.threshold(
            imagem_sem_margem, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )
        binaria = cv2.copyMakeBorder(
            binaria, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255
        )
        texto = pytesseract.image_to_string(
            binaria,
            lang="eng",
            config=(
                "--psm 8 "
                "-c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
            ),
        )
        texto = "".join(caractere for caractere in texto if caractere.isalnum())
        texto = texto.upper() or "SEM_TEXTO"
        resultados.append(f"{nome_imagem}: {texto}")
        print(resultados[-1])

    pasta_resultados = PASTA_PROJETO / "resultados"
    pasta_resultados.mkdir(exist_ok=True)
    (pasta_resultados / "tesseract.txt").write_text(
        "\n".join(resultados) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
