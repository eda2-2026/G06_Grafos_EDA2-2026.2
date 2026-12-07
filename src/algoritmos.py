"""Algoritmos clássicos de Grafos implementados do zero para EDA2."""

from __future__ import annotations

import heapq
from collections import deque
from dataclasses import dataclass

from src.grafo import Aresta, Grafo


@dataclass
class ResultadoCaminho:
    """Resultado de busca de caminho entre dois vértices."""

    encontrado: bool
    caminho: list[str]
    custo_total: float
    distancia_km: float
    tempo_min: float
    paradas: int
    visitados_em_ordem: list[str]
    trechos: list[dict]


@dataclass
class ResultadoMST:
    """Resultado da Árvore (ou Floresta) Geradora Mínima via Kruskal."""

    arestas: list[Aresta]
    custo_total: float
    distancia_total_km: float
    tempo_total_min: float
    conexo: bool
    criterio: str


class UnionFind:
    """Estrutura Disjoint Set Union (Union-Find) com compressão de caminho e rank."""

    def __init__(self, elementos: list[str]) -> None:
        self.pai: dict[str, str] = {e: e for e in elementos}
        self.rank: dict[str, int] = {e: 0 for e in elementos}

    def find(self, x: str) -> str:
        """Encontra o representante do conjunto de `x` com compressão de caminho."""
        if self.pai[x] != x:
            self.pai[x] = self.find(self.pai[x])
        return self.pai[x]

    def union(self, a: str, b: str) -> bool:
        """Une os conjuntos de `a` e `b`. Retorna True se houve união."""
        raiz_a = self.find(a)
        raiz_b = self.find(b)
        if raiz_a == raiz_b:
            return False

        if self.rank[raiz_a] < self.rank[raiz_b]:
            self.pai[raiz_a] = raiz_b
        elif self.rank[raiz_a] > self.rank[raiz_b]:
            self.pai[raiz_b] = raiz_a
        else:
            self.pai[raiz_b] = raiz_a
            self.rank[raiz_a] += 1
        return True


def _validar_origem_destino(grafo: Grafo, origem: str, destino: str) -> None:
    if not grafo.contem_vertice(origem):
        raise KeyError(f"Origem '{origem}' não encontrada no grafo.")
    if not grafo.contem_vertice(destino):
        raise KeyError(f"Destino '{destino}' não encontrado no grafo.")


def _resumir_caminho(grafo: Grafo, caminho: list[str], criterio: str = "distancia") -> tuple[float, float, float, list[dict]]:
    """Calcula distância total, tempo total e lista de trechos de um caminho."""
    if len(caminho) < 2:
        return 0.0, 0.0, 0.0, []

    distancia_total = 0.0
    tempo_total = 0.0
    trechos: list[dict] = []
    vizinhos_cache: dict[str, dict[str, Aresta]] = {}

    for i in range(len(caminho) - 1):
        u, v = caminho[i], caminho[i + 1]
        if u not in vizinhos_cache:
            vizinhos_cache[u] = {a.destino: a for a in grafo.vizinhos(u, apenas_ativas=True)}
        aresta = vizinhos_cache[u][v]
        distancia_total += aresta.distancia_km
        tempo_total += aresta.tempo_min
        trechos.append(
            {
                "origem": u,
                "destino": v,
                "distancia_km": aresta.distancia_km,
                "tempo_min": aresta.tempo_min,
            }
        )

    custo = tempo_total if criterio == "tempo" else distancia_total
    return round(custo, 2), round(distancia_total, 2), round(tempo_total, 2), trechos


def bfs_menor_caminho_paradas(grafo: Grafo, origem: str, destino: str) -> ResultadoCaminho:
    """Busca em Largura (BFS): encontra o trajeto com menor número de paradas/saltos.

    Complexidade: O(|V| + |E|).
    """
    _validar_origem_destino(grafo, origem, destino)

    if origem == destino:
        return ResultadoCaminho(
            encontrado=True,
            caminho=[origem],
            custo_total=0.0,
            distancia_km=0.0,
            tempo_min=0.0,
            paradas=0,
            visitados_em_ordem=[origem],
            trechos=[],
        )

    fila: deque[str] = deque([origem])
    visitados: set[str] = {origem}
    predecessor: dict[str, str | None] = {origem: None}
    ordem_visita: list[str] = []

    encontrado = False
    while fila:
        atual = fila.popleft()
        ordem_visita.append(atual)
        if atual == destino:
            encontrado = True
            break

        vizinhos = sorted(grafo.vizinhos(atual, apenas_ativas=True), key=lambda a: a.destino)
        for aresta in vizinhos:
            if aresta.destino not in visitados:
                visitados.add(aresta.destino)
                predecessor[aresta.destino] = atual
                fila.append(aresta.destino)

    if not encontrado:
        return ResultadoCaminho(
            encontrado=False,
            caminho=[],
            custo_total=0.0,
            distancia_km=0.0,
            tempo_min=0.0,
            paradas=0,
            visitados_em_ordem=ordem_visita,
            trechos=[],
        )

    caminho: list[str] = []
    cursor: str | None = destino
    while cursor is not None:
        caminho.append(cursor)
        cursor = predecessor[cursor]
    caminho.reverse()

    custo, dist, tempo, trechos = _resumir_caminho(grafo, caminho, criterio="distancia")
    return ResultadoCaminho(
        encontrado=True,
        caminho=caminho,
        custo_total=custo,
        distancia_km=dist,
        tempo_min=tempo,
        paradas=len(caminho) - 1,
        visitados_em_ordem=ordem_visita,
        trechos=trechos,
    )


def dfs_alcancaveis(grafo: Grafo, origem: str) -> list[str]:
    """Busca em Profundidade (DFS) iterativa a partir de `origem`.

    Complexidade: O(|V| + |E|).
    """
    if not grafo.contem_vertice(origem):
        raise KeyError(f"Vértice '{origem}' não encontrado no grafo.")

    visitados: set[str] = set()
    ordem: list[str] = []
    pilha: list[str] = [origem]

    while pilha:
        atual = pilha.pop()
        if atual in visitados:
            continue
        visitados.add(atual)
        ordem.append(atual)

        vizinhos = sorted(
            grafo.vizinhos(atual, apenas_ativas=True),
            key=lambda a: a.destino,
            reverse=True,
        )
        for aresta in vizinhos:
            if aresta.destino not in visitados:
                pilha.append(aresta.destino)

    return ordem


def componentes_conexos(grafo: Grafo) -> list[list[str]]:
    """Identifica todos os componentes conexos considerando apenas vias ativas.

    Complexidade: O(|V| + |E|).
    """
    visitados: set[str] = set()
    componentes: list[list[str]] = []

    for vertice in grafo.vertices():
        if vertice in visitados:
            continue
        alcancaveis = dfs_alcancaveis(grafo, vertice)
        visitados.update(alcancaveis)
        componentes.append(sorted(alcancaveis))

    return componentes


def dijkstra(
    grafo: Grafo,
    origem: str,
    destino: str,
    criterio: str = "distancia",
) -> ResultadoCaminho:
    """Algoritmo de Dijkstra: calcula a rota de menor peso ('distancia' ou 'tempo').

    Complexidade: O((|V| + |E|) log |V|) com heap binário (`heapq`).
    """
    _validar_origem_destino(grafo, origem, destino)
    if criterio not in ("distancia", "tempo"):
        raise ValueError(f"Critério inválido: {criterio!r}. Use 'distancia' ou 'tempo'.")

    distancias: dict[str, float] = {v: float("inf") for v in grafo.vertices()}
    predecessor: dict[str, str | None] = {v: None for v in grafo.vertices()}
    distancias[origem] = 0.0

    heap: list[tuple[float, str]] = [(0.0, origem)]
    visitados: set[str] = set()
    ordem_visita: list[str] = []

    while heap:
        custo_atual, atual = heapq.heappop(heap)
        if atual in visitados:
            continue
        visitados.add(atual)
        ordem_visita.append(atual)

        if atual == destino:
            break

        for aresta in grafo.vizinhos(atual, apenas_ativas=True):
            if aresta.destino in visitados:
                continue
            novo_custo = custo_atual + aresta.peso(criterio)
            if novo_custo < distancias[aresta.destino]:
                distancias[aresta.destino] = novo_custo
                predecessor[aresta.destino] = atual
                heapq.heappush(heap, (novo_custo, aresta.destino))

    if distancias[destino] == float("inf"):
        return ResultadoCaminho(
            encontrado=False,
            caminho=[],
            custo_total=0.0,
            distancia_km=0.0,
            tempo_min=0.0,
            paradas=0,
            visitados_em_ordem=ordem_visita,
            trechos=[],
        )

    caminho: list[str] = []
    cursor: str | None = destino
    while cursor is not None:
        caminho.append(cursor)
        cursor = predecessor[cursor]
    caminho.reverse()

    custo, dist, tempo, trechos = _resumir_caminho(grafo, caminho, criterio=criterio)
    return ResultadoCaminho(
        encontrado=True,
        caminho=caminho,
        custo_total=custo,
        distancia_km=dist,
        tempo_min=tempo,
        paradas=len(caminho) - 1,
        visitados_em_ordem=ordem_visita,
        trechos=trechos,
    )


def kruskal_mst(grafo: Grafo, criterio: str = "distancia") -> ResultadoMST:
    """Algoritmo de Kruskal: encontra a Árvore Geradora Mínima (MST) das vias ativas.

    Complexidade: O(|E| log |E|).
    """
    if criterio not in ("distancia", "tempo"):
        raise ValueError(f"Critério inválido: {criterio!r}. Use 'distancia' ou 'tempo'.")

    vertices = grafo.vertices()
    arestas = sorted(
        grafo.arestas_unicas(apenas_ativas=True),
        key=lambda a: (a.peso(criterio), a.origem, a.destino),
    )

    uf = UnionFind(vertices)
    selecionadas: list[Aresta] = []
    distancia_total = 0.0
    tempo_total = 0.0

    for aresta in arestas:
        if uf.union(aresta.origem, aresta.destino):
            selecionadas.append(aresta)
            distancia_total += aresta.distancia_km
            tempo_total += aresta.tempo_min
            if len(selecionadas) == max(0, len(vertices) - 1):
                break

    conexo = len(vertices) <= 1 or len(selecionadas) == len(vertices) - 1
    custo_total = tempo_total if criterio == "tempo" else distancia_total
    return ResultadoMST(
        arestas=selecionadas,
        custo_total=round(custo_total, 2),
        distancia_total_km=round(distancia_total, 2),
        tempo_total_min=round(tempo_total, 2),
        conexo=conexo,
        criterio=criterio,
    )
