# RotaGrafos — Mini Projeto de Grafos (EDA2 2026.2)

Aplicação prática e simples usando **Grafos** para simular uma **rede de entregas e mobilidade urbana no Distrito Federal**, desenvolvida para a disciplina **Estruturas de Dados 2 (EDA2)**.

O projeto não utiliza bibliotecas externas: toda a estrutura do grafo, os algoritmos clássicos, a interface de terminal (CLI) e o visualizador web foram implementados apenas com a biblioteca padrão do Python 3.

> 🎥 **Vídeo de Apresentação / Explicação do Projeto:** [Assista no ScreenPal](https://go.screenpal.com/watch/cOljcYna3Ni)

## Autor

| Nome | Matrícula |
| :--- | :--- |
| Danilo Sarmento Barros | 222008468 |

---

## Problema da Vida Real Modelado

Em sistemas de logística, entregas e transporte urbano, precisamos responder diariamente a perguntas como:
1. **Qual é a rota mais curta (em km) ou mais rápida (em minutos) entre dois pontos?**
2. **Qual trajeto passa pelo menor número de paradas/bairros?**
3. **Se uma via for bloqueada (obra ou acidente), toda a cidade continua conectada ou alguma região ficou isolada?**
4. **Qual é a malha mínima de vias necessária para manter todos os pontos interligados com menor custo (ex.: planejamento de rotas tronco ou infraestrutura)?**

### Modelagem em Grafo
- **Grafo não-direcionado e ponderado**, representado por **Lista de Adjacência** (`src/grafo.py`).
- **Vértices ($V$)**: 10 locais reais do DF (`Taguatinga`, `Águas Claras`, `UnB FGA (Gama)`, `Guará`, `Sudoeste`, `Rodoviária`, `UnB Darcy`, `Asa Sul`, `Aeroporto`, `Lago Sul`).
- **Arestas ($E$)**: Vias ligando os locais com dois pesos reais (**distância em km** e **tempo em minutos**) e estado (`ativa` ou `bloqueada`).

---

## Algoritmos Implementados do Zero

| Algoritmo | Objetivo no Cenário Real | Estrutura Auxiliar | Complexidade |
| :--- | :--- | :--- | :--- |
| **BFS** (`bfs_menor_caminho_paradas`) | Trajeto com menor número de paradas | Fila (`collections.deque`) | $O(\|V\| + \|E\|)$ |
| **DFS** (`dfs_alcancaveis` / `componentes_conexos`) | Alcance e detecção de regiões isoladas após bloqueios | Pilha | $O(\|V\| + \|E\|)$ |
| **Dijkstra** (`dijkstra`) | Menor rota por distância (km) ou por tempo (min) | Min-Heap (`heapq`) | $O((\|V\| + \|E\|) \log \|V\|)$ |
| **Kruskal** (`kruskal_mst`) | Árvore Geradora Mínima (menor custo para conectar toda a rede) | Union-Find (compressão + rank) | $O(\|E\| \log \|E\|)$ |

---

## Estrutura do Repositório

```text
G06_Grafos_EDA2-2026.2/
├── main.py                # Ponto de entrada (CLI interativa, --demo e --web)
├── src/
│   ├── __init__.py
│   ├── grafo.py           # Classe Grafo (lista de adjacência) e bloqueio de vias
│   ├── algoritmos.py      # BFS, DFS, Componentes Conexos, Dijkstra e Kruskal (Union-Find)
│   ├── dados.py           # Grafo exemplo com locais e vias do Distrito Federal
│   └── web.py             # Servidor HTTP nativo com API JSON para o visualizador
├── static/
│   └── index.html         # Mapa interativo em SVG para testar rotas e bloqueios
└── tests/
    └── test_grafos.py     # Testes unitários com unittest
```

---

## Como Executar

Pré-requisito: **Python 3.10+** (nenhum `pip install` necessário).

### 1. Modo Demonstração Rápida (Terminal)
Executa automaticamente BFS, Dijkstra (km e min), simulação de bloqueio de via, Componentes Conexos e Kruskal:
```bash
python main.py --demo
```

### 2. Menu Interativo no Terminal
Permite escolher origem/destino, bloquear vias, adicionar novos locais/vias e rodar os algoritmos:
```bash
python main.py
```

### 3. Visualizador Web Interativo
Abre o mapa do grafo no navegador (`http://127.0.0.1:8000`), permitindo clicar nas arestas para bloquear/desbloquear vias e visualizar caminhos e MST em tempo real:
```bash
python main.py --web
```

### 4. Executar os Testes Unitários
```bash
python -m unittest discover -s tests -v
```
