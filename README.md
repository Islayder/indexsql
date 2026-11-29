# SQLite Index Lab — dashboard Streamlit

Dashboard independente do [Laboratório 5 de Experimentação de Software](https://github.com/fesoaress/Laboratorio-Medicao-e-experimentacao/tree/Laboratorio-5/lab05), da PUC Minas.

O objetivo é mostrar **quando vale a pena criar um índice no SQLite**: buscas pontuais, consultas por intervalo, custo de inserções e armazenamento. Há gráficos interativos e um simulador ilustrativo.

## Como apresentar (10 minutos)

- **1 · Visão geral (1 min):** pergunta do estudo e três descobertas.
- **2 · Consultas (3 min):** busca pontual (~331×) e seletividade (0,1% até 100%).
- **3 · Custos (2 min):** inserções (+12,4%) e armazenamento (+644 KiB).
- **4 · Simulador (2 min):** perfil de leitura/escrita e saldo ilustrativo.
- **5 · Metodologia (2 min):** controle, duas campanhas, limites e conclusão.

Os detalhes estatísticos e CSVs ficam recolhidos para consulta, sem sobrecarregar a apresentação.

## Publicação

1. No [Streamlit Community Cloud](https://share.streamlit.io/deploy), selecione este repositório.
2. **Repository:** `Islayder/indexsql`.
3. **Branch:** `main`.
4. **Main file path:** `app.py`.
5. **App URL:** escolha um endereço disponível, como `indexsql-puc`.
6. Clique em **Deploy**.

A nuvem instala `requirements.txt` automaticamente. Não são necessárias chaves ou variáveis de ambiente.

## Executar localmente

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

O aplicativo usa apenas os CSVs e JSONs de `dados/`, sem executar benchmarks durante o acesso.

**Atenção metodológica:** os resultados foram medidos em ambiente local Linux, SQLite 3.46.1, com dados sintéticos. Não representam produção. O simulador extrapola linearmente as medições, sem contabilizar concorrência, cache ou criação do índice. As campanhas experimentais de 21/11 e 28/11 são distintas.

O relatório acadêmico e os scripts completos permanecem no repositório do grupo.
