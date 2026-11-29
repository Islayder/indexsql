# SQLite Index Lab — dashboard Streamlit

Dashboard independente do [Laboratório 5 de Experimentação de Software](https://github.com/fesoaress/Laboratorio-Medicao-e-experimentacao/tree/Laboratorio-5/lab05), da PUC Minas.

O objetivo é mostrar **quando vale a pena criar um índice no SQLite**: buscas pontuais, consultas por intervalo, custo de inserções e armazenamento. Há gráficos interativos e um simulador ilustrativo.

## Organização da apresentação (10 minutos)

O sumário lateral é informativo; a navegação acontece pelas oito abas do painel. QP1–QP5 correspondem às RQ1–RQ5 do relatório.

| Aba | Conteúdo | Ensaio |
|---|---|---:|
| Objetivo geral | GQM, relevância do SQLite, desenho experimental e fundamentos em expansores | 2 min |
| QP1 | Busca pontual, latência, gráfico pareado e evidência estatística | 1 min |
| QP2 | Seletividade, gráfico de aceleração e exploração das faixas | 1 min 30 s |
| QP3 | Custo de inserções, gráfico pareado | 1 min |
| QP4 | Espaço adicional e gráfico de armazenamento | 45 s |
| QP5 | Plano SQL observado e ilustração | 45 s |
| Impacto | Cenários hipotéticos e simulador | 1 min 30 s |
| Conclusão | Resposta geral, ameaças à validade e recomendações | 1 min 30 s |

Cada QP abre diretamente com a pergunta, a métrica, a evidência e a resposta. Detalhes técnicos ficam em expansores. O painel complementa o [relatório acadêmico do grupo](https://github.com/fesoaress/Laboratorio-Medicao-e-experimentacao/blob/Laboratorio-5/lab05/documentos/Relatorio_Modelo_Professor.md); não substitui a validação das demais entregas.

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
