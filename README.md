# SQLite Index Lab — dashboard Streamlit

Dashboard independente do [Laboratório 5 de Experimentação de Software](https://github.com/fesoaress/Laboratorio-Medicao-e-experimentacao/tree/Laboratorio-5/lab05), da PUC Minas.

O objetivo é mostrar **quando vale a pena criar um índice no SQLite**: buscas pontuais, consultas por intervalo, custo de inserções e armazenamento. Há gráficos interativos e um simulador ilustrativo.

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
