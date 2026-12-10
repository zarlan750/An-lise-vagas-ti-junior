# Análise de vagas de TI júnior

Como estão as vagas de TI júnior em Suporte, Dados e Cibersegurança?
Esta análise responde a essa pergunta a partir dos alertas de vagas que
chegam por e-mail — por exemplo, do LinkedIn — e mostra onde vale a pena
concentrar as candidaturas.

## Pergunta

Entre os alertas recebidos, em qual área há mais vagas júnior, qual é a
modalidade mais comum e quais tecnologias são mais pedidas?

## O que o projeto faz

A partir de um CSV de alertas de vagas, o script `analise_vagas.py`:

1. **Remove duplicadas** — mesmo link, ou mesmo título + empresa.
2. **Classifica cada vaga** por área (Suporte de TI, Dados,
   Cibersegurança ou Outro), por nível (Júnior/Estágio, Pleno, Sênior
   ou Não informado) e por modalidade (Remoto, Híbrido, Presencial).
3. **Conta as tecnologias mais pedidas** (Python, SQL, Power BI,
   Windows, redes, Linux e outras).
4. **Gera `analise.md`** com as contagens e as 3 conclusões, e **3
   gráficos** em `graficos/`: vagas por área, vagas por nível e
   tecnologias mais pedidas.

## Resultado com os dados de exemplo

15 alertas lidos, 13 vagas únicas. Empresas fictícias, só para
demonstrar o método — troque pelo seu CSV real para refazer a análise.

- **Por área:** Suporte de TI 6, Dados 4, Cibersegurança 2, Outro 1.
- **Por nível:** Júnior/Estágio 6, Não informado 4, Sênior 2, Pleno 1.
- **Por modalidade:** Remoto 7, Presencial 3, Híbrido 2, Não informado 1.
- **Tecnologias mais pedidas:** Windows, redes, Python e SQL, 3 vezes
  cada; Power BI e firewall, 2 vezes cada.

## 3 conclusões

1. **Suporte de TI é a maior área do exemplo:** 6 de 13 vagas únicas
   são de Suporte de TI, à frente de Dados e de Cibersegurança. Para
   quem está começando, é onde há mais volume.
2. **Júnior/estágio é o maior grupo por nível, e remoto é a modalidade
   mais comum:** 6 de 13 vagas são júnior/estágio e 7 de 13 são
   remotas. O filtro certo não é "qualquer vaga de TI", e sim júnior +
   remoto.
3. **Nenhuma tecnologia domina sozinha, mas quatro lideram empatadas:**
   Windows, redes, Python e SQL aparecem 3 vezes cada. Estudar essas
   quatro primeiro cobre os pedidos mais repetidos em Dados e em
   Suporte, sem espalhar esforço.

## Como rodar

Só precisa do Python 3, com pandas e matplotlib instalados. Não usa
nada pago, não faz chamada de rede.

```bash
python3 analise_vagas.py dados/alertas_exemplo.csv
```

Isso gera `analise.md` e os gráficos em `graficos/`. Para usar seus
próprios alertas, troque o CSV de entrada — o formato é o mesmo do
projeto 2 (triagem de vagas): `data, titulo, empresa, fonte, local,
tipo, link, descricao`.

```bash
python3 analise_vagas.py meus_alertas.csv --saida minha_analise.md --graficos meus_graficos
```

Para rodar os testes:

```bash
python3 test_analise.py
```

## Estrutura do projeto

```
projeto-1-analise-vagas/
├── analise_vagas.py        # script principal
├── test_analise.py         # testes: classificação, dedup, contagens
├── README.md               # este arquivo
├── analise.md              # análise gerada com os dados de exemplo
├── dados/
│   └── alertas_exemplo.csv # 15 alertas de exemplo (empresas fictícias)
└── graficos/
    ├── vagas_por_area.png
    ├── vagas_por_nivel.png
    └── tecnologias_mais_pedidas.png
```

## Por que isso tem valor

Para quem contrata ou contrata um freela, o projeto mostra, com dados
e gráficos:

- **Leitura de mercado com método:** a mesma base de alertas vira uma
  decisão — onde candidatar primeiro — em vez de uma lista solta.
- **Reprodutível:** basta trocar o CSV de entrada para refazer a
  análise com os alertas reais da semana.
- **Código testado:** 8 testes cobrem classificação, remoção de
  duplicadas e as contagens do exemplo.
