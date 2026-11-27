from pathlib import Path

import easyocr

from processamento import PASTA_PROJETO, carregar_placas


def main():
    leitor = easyocr.Reader(["en"], gpu=False)
    resultados = []

    for nome_imagem, placa in carregar_placas():
        if placa is None:
            resultados.append(f"{nome_imagem}: PLACA_NAO_LOCALIZADA")
            print(resultados[-1])
            continue

        placa = placa[20:-20, 20:-20]
        leituras = leitor.readtext(
            placa,
            detail=0,
            paragraph=False,
            allowlist="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
        )
        leituras = [
            "".join(caractere for caractere in leitura if caractere.isalnum())
            for leitura in leituras
        ]
        leituras = [
            leitura for leitura in leituras
            if len(leitura) >= 6 and leitura not in {"BRASIL", "MERCOSUL"}
        ]
        texto = max(leituras, key=len, default="").upper()
        texto = texto or "SEM_TEXTO"
        resultados.append(f"{nome_imagem}: {texto}")
        print(resultados[-1])

    pasta_resultados = PASTA_PROJETO / "resultados"
    pasta_resultados.mkdir(exist_ok=True)
    (pasta_resultados / "easyocr.txt").write_text(
        "\n".join(resultados) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
