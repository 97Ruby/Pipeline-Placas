# Leitura de placas veiculares

Projeto de Processamento de Imagens para localizar placas em imagens e comparar
os resultados do Tesseract OCR e do EasyOCR.

## Estrutura

- `placas_exercício/`: imagens de entrada.
- `processamento.py`: localização, recorte e pré-processamento compartilhados.
- `ocr_tesseract.py`: pipeline com Tesseract.
- `ocr_easyocr.py`: pipeline com EasyOCR.
- `resultados/`: arquivos de texto gerados pelos scripts.

## Instalação

Instale as dependências Python:

```bash
python -m pip install -r requirements.txt
```

O Tesseract também precisa estar instalado no sistema. O script procura o
executável no `PATH` e no local padrão `C:\Program Files\Tesseract-OCR`.
Se estiver instalado em outro local, ajuste
`pytesseract.pytesseract.tesseract_cmd` em `ocr_tesseract.py`.

Na primeira execução, o EasyOCR pode baixar os modelos de reconhecimento.

## Execução

Na pasta principal do projeto, execute cada pipeline:

```bash
python ocr_tesseract.py
python ocr_easyocr.py
```

Os dois scripts leem as imagens originais em `placas_exercício/` e usam a mesma
função para localizar, recortar e preparar a placa em memória. A segmentação
segue esta ordem: tons de cinza, filtro Gaussiano, detecção de bordas, fechamento
de falhas, busca de contornos e seleção de retângulos com tamanho e proporção de
placa. A faixa azul e a quantidade aproximada de caracteres ajudam a escolher
entre os candidatos. O recorte da linha principal é ampliado e convertido para
tons de cinza. O Tesseract recebe uma imagem binarizada por Otsu; o EasyOCR recebe
a imagem em tons de cinza sem a margem adicionada ao recorte e usa a leitura mais
longa com pelo menos seis caracteres.
Os textos reconhecidos são salvos em `resultados/tesseract.txt` e
`resultados/easyocr.txt`.

Reflexos, perspectiva, marcas sobrepostas e outros objetos retangulares podem
causar falhas. Confira os recortes e compare cada resultado com a imagem original.

## Comparação

Compare as linhas dos dois arquivos de resultado. Cada linha começa com o nome
da imagem correspondente. Os resultados variam conforme a qualidade do recorte,
a iluminação e os modelos de OCR instalados.
