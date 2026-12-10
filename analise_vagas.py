"""Análise de vagas de TI júnior em Suporte, Dados e Cibersegurança.

Lê um CSV de alertas de vagas (mesmo formato do projeto 2), remove
duplicadas, classifica cada vaga por área, nível e modalidade, conta as
tecnologias mais pedidas e gera:

- ``analise.md`` — resumo com as 3 conclusões principais
- ``graficos/vagas_por_area.png``
- ``graficos/vagas_por_nivel.png``
- ``graficos/tecnologias_mais_pedidas.png``

Só usa Python 3, pandas e matplotlib — nada pago, nada de rede.

Uso:
    python3 analise_vagas.py dados/alertas_exemplo.csv
    python3 analise_vagas.py meus_alertas.csv --saida minha_analise.md --graficos meus_graficos
"""

from __future__ import annotations

import argparse
import re
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

AREAS = {
    "Suporte de TI": ["suporte", "help desk", "helpdesk", "atendimento a usuários", "chamados"],
    "Dados": ["dados", "data", "bi ", "business intelligence", "analytics", "etl"],
    "Cibersegurança": ["segurança", "cibersegurança", "cyber", "soc", "siem", "firewall", "incidentes"],
}

TECNOLOGIAS = [
    "python", "sql", "power bi", "excel", "windows", "linux",
    "redes", "aws", "cloud", "siem", "firewall",
]

NIVEIS = ["júnior", "junior", "estágio", "estagio", "trainee"]


def _texto(linha: pd.Series) -> str:
    return " ".join(str(linha.get(c, "") or "") for c in ("titulo", "descricao")).lower()


def classificar_area(texto: str) -> str:
    for area, palavras in AREAS.items():
        if any(p in texto for p in palavras):
            return area
    return "Outro"


def classificar_nivel(texto: str) -> str:
    if "sênior" in texto or "senior" in texto:
        return "Sênior"
    if "pleno" in texto:
        return "Pleno"
    if any(p in texto for p in NIVEIS):
        return "Júnior / Estágio"
    return "Não informado"


def classificar_modalidade(local: str) -> str:
    local = (local or "").lower()
    if "remoto" in local:
        return "Remoto"
    if "híbrido" in local or "hibrido" in local:
        return "Híbrido"
    if "presencial" in local:
        return "Presencial"
    return "Não informado"


def tecnologias_pedidas(texto: str) -> list[str]:
    return [t for t in TECNOLOGIAS if re.search(rf"\b{re.escape(t)}\b", texto)]


def carregar(caminho: Path) -> pd.DataFrame:
    df = pd.read_csv(caminho, dtype=str).fillna("")
    # Remove duplicadas: mesmo link (só quando há link), ou mesmo título + empresa.
    # Linhas sem link não podem ser agrupadas pelo link vazio.
    com_link = df[df["link"] != ""].drop_duplicates(subset=["link"], keep="first")
    sem_link = df[df["link"] == ""].drop_duplicates(subset=["titulo", "empresa"], keep="first")
    df = pd.concat([com_link, sem_link]).drop_duplicates(
        subset=["titulo", "empresa"], keep="first"
    )
    df = df.copy()
    df["texto"] = df.apply(_texto, axis=1)
    df["area"] = df["texto"].apply(classificar_area)
    df["nivel"] = df["texto"].apply(classificar_nivel)
    df["modalidade"] = df.apply(
        lambda r: classificar_modalidade(
            f"{r.get('local', '') or ''} {r.get('tipo', '') or ''}"
        ),
        axis=1,
    )
    df["tecnologias"] = df["texto"].apply(tecnologias_pedidas)
    return df


def grafico_barras(contagem: Counter, titulo: str, saida: Path) -> None:
    itens = contagem.most_common()
    if not itens:
        return
    rotulos, valores = zip(*itens)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(rotulos, valores)
    ax.set_title(titulo)
    ax.set_ylabel("Vagas")
    for i, v in enumerate(valores):
        ax.text(i, v + 0.15, str(v), ha="center")
    ax.set_ylim(0, max(valores) + 1)
    fig.tight_layout()
    fig.savefig(saida, dpi=150)
    plt.close(fig)


def grafico_horizontal(contagem: Counter, titulo: str, saida: Path) -> None:
    itens = contagem.most_common(8)
    if not itens:
        return
    rotulos, valores = zip(*reversed(itens))
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(rotulos, valores)
    ax.set_title(titulo)
    ax.set_xlabel("Vagas que pedem a tecnologia")
    for i, v in enumerate(valores):
        ax.text(v + 0.15, i, str(v), va="center")
    ax.set_xlim(0, max(valores) + 1)
    fig.tight_layout()
    fig.savefig(saida, dpi=150)
    plt.close(fig)


def analisar(entrada: Path, saida_md: Path, pasta_graficos: Path) -> dict:
    df = carregar(entrada)
    pasta_graficos.mkdir(parents=True, exist_ok=True)
    por_area = Counter(df["area"])
    por_nivel = Counter(df["nivel"])
    por_modalidade = Counter(df["modalidade"])
    por_tec = Counter(t for lista in df["tecnologias"] for t in lista)

    grafico_barras(por_area, "Vagas únicas por área", pasta_graficos / "vagas_por_area.png")
    grafico_barras(por_nivel, "Vagas únicas por nível", pasta_graficos / "vagas_por_nivel.png")
    grafico_horizontal(por_tec, "Tecnologias mais pedidas", pasta_graficos / "tecnologias_mais_pedidas.png")

    total = len(df)
    junior = por_nivel.get("Júnior / Estágio", 0)
    remoto = por_modalidade.get("Remoto", 0)
    maior_area, maior_area_n = por_area.most_common(1)[0] if por_area else ("—", 0)
    if por_tec:
        top_tecs = por_tec.most_common()
        maior_tec_n = top_tecs[0][1]
        lideres = [t for t, n in top_tecs if n == maior_tec_n]
        texto_tecs = (
            f"**{', '.join(lideres)} lidera(m):** "
            + ", ".join(f"{t} ({n}x)" for t, n in top_tecs[:4])
            + ". "
            + (
                "Estudar as mais pedidas primeiro cobre os pedidos mais repetidos, sem espalhar esforço."
                if len(top_tecs) > 1
                else "Só uma tecnologia da lista apareceu nos alertas."
            )
        )
    else:
        texto_tecs = (
            "**Nenhuma tecnologia da lista foi identificada:** os alertas vieram "
            "só com título e empresa, sem descrição detalhada. Com a descrição "
            "completa, dá para refazer essa contagem."
        )
    conclusao_junior_remoto = (
        f"**Júnior/estágio e remoto:** {junior} de {total} vagas informam nível "
        f"júnior/estágio e {remoto} de {total} são remotas. "
        + (
            "O filtro certo não é 'qualquer vaga de TI', e sim júnior + remoto."
            if junior and remoto
            else "Neste lote, o filtro júnior + remoto quase não aparece — vale conferir a descrição de cada vaga antes de descartar."
        )
    )

    linhas = [
        "# Análise de vagas de TI júnior",
        "",
        f"- Alertas lidos: {len(pd.read_csv(entrada, dtype=str))}",
        f"- Vagas únicas analisadas: {total}",
        "",
        "## Por área",
        *[f"- {k}: {v}" for k, v in por_area.most_common()],
        "",
        "## Por nível",
        *[f"- {k}: {v}" for k, v in por_nivel.most_common()],
        "",
        "## Por modalidade",
        *[f"- {k}: {v}" for k, v in por_modalidade.most_common()],
        "",
        "## Tecnologias mais pedidas",
        *[f"- {k}: {v}" for k, v in por_tec.most_common()],
        "",
        "## 3 conclusões",
        "",
        f"1. **{maior_area} é a maior área:** {maior_area_n} de {total} "
        f"vagas únicas são de {maior_area}. Para quem está começando, é onde há mais volume neste lote.",
        "",
        f"2. {conclusao_junior_remoto}",
        "",
        f"3. {texto_tecs}",
        "",
        "---",
        "",
        "Gerado por `analise_vagas.py` a partir do CSV informado.",
    ]
    saida_md.write_text("\n".join(linhas), encoding="utf-8")
    return {
        "total": total,
        "por_area": dict(por_area),
        "por_nivel": dict(por_nivel),
        "por_modalidade": dict(por_modalidade),
        "por_tecnologia": dict(por_tec),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Analisa vagas de TI júnior a partir de um CSV de alertas.")
    ap.add_argument("entrada", type=Path)
    ap.add_argument("--saida", type=Path, default=Path("analise.md"))
    ap.add_argument("--graficos", type=Path, default=Path("graficos"))
    args = ap.parse_args()
    resumo = analisar(args.entrada, args.saida, args.graficos)
    print(f"Vagas únicas analisadas: {resumo['total']}")
    print(f"Por área: {resumo['por_area']}")
    print(f"Por nível: {resumo['por_nivel']}")
    print(f"Análise salva em {args.saida}; gráficos em {args.graficos}/")


if __name__ == "__main__":
    main()
