"""Confere as taxas do PicPay Tap no site do PicPay e grava taxas.json.

Se algo vier estranho, para com erro e deixa a tabela anterior como está.
"""
import json
import urllib.request
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

URL = "https://picpay.com/spreadsheets/pj/calculadora-pj/tap-ate-20mil.json"
BANDEIRAS = ["Visa", "Mastercard", "Elo"]


def interpretar(texto):
    fixas, parcelado = {}, {}
    for linha in json.loads(texto)["data"]:
        linha = {chave.strip(): valor for chave, valor in linha.items()}
        forma, parcelas = linha["Forma de Pagamento"].strip(), int(linha["Parcelas"])
        if forma not in ("Débito", "Crédito à vista", "Parcelado"):
            continue
        taxas = [Decimal(linha[b].strip().replace(",", ".")) * 100 for b in BANDEIRAS]
        if parcelas < 1 or not all(0 < t < 5000 and t == int(t) for t in taxas):
            raise ValueError(f"taxa inesperada: {linha}")
        taxas = [int(t) for t in taxas]
        if forma == "Parcelado":
            parcelado[parcelas] = [f"{parcelas}x", parcelas, *taxas]
        else:
            fixas[forma] = [forma.replace("Crédito à vista", "À vista"), parcelas, *taxas]
    if len(fixas) != 2 or not parcelado:
        raise ValueError("tabela incompleta")
    return [fixas["Débito"], fixas["Crédito à vista"], *(parcelado[n] for n in sorted(parcelado))]


if __name__ == "__main__":
    pedido = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(pedido, timeout=30) as resposta:
        taxas = interpretar(resposta.read().decode("utf-8"))
    hoje = datetime.now(timezone(timedelta(hours=-3))).date().isoformat()
    texto = json.dumps({"conferido": hoje, "taxas": taxas}, ensure_ascii=False)
    Path(__file__).with_name("taxas.json").write_text(texto + "\n", "utf-8")
    print(texto)
