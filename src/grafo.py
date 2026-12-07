"""Implementação da estrutura de dados Grafo usando Lista de Adjacência."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Vertice:
    """Representa um local/nó no grafo."""

    nome: str
    categoria: str = "Local"
    x: float = 0.0
    y: float = 0.0


@dataclass
class Aresta:
    """Representa uma via ponderada entre dois locais."""

    origem: str
    destino: str
    distancia_km: float
    tempo_min: float
    ativa: bool = True

    def peso(self, criterio: str = "distancia") -> float:
        """Retorna o peso da aresta segundo o critério escolhido."""
        if criterio == "tempo":
            return self.tempo_min
        if criterio == "distancia":
            return self.distancia_km
        raise ValueError(f"Critério inválido: {criterio!r}. Use 'distancia' ou 'tempo'.")


class Grafo:
    """Grafo não-direcionado ponderado representado por lista de adjacência.

    Internamente utiliza um dicionário que mapeia cada vértice para um dicionário
    de vizinhos (`dict[str, dict[str, Aresta]]`), permitindo consulta O(1) em média
    e evitando arestas paralelas duplicadas.
    """

    def __init__(self) -> None:
        self._vertices: dict[str, Vertice] = {}
        self._adjacencia: dict[str, dict[str, Aresta]] = {}

    def adicionar_vertice(
        self,
        nome: str,
        categoria: str = "Local",
        x: float = 0.0,
        y: float = 0.0,
    ) -> None:
        """Adiciona um vértice ao grafo caso ainda não exista."""
        nome = nome.strip()
        if not nome:
            raise ValueError("O nome do vértice não pode ser vazio.")
        if nome not in self._vertices:
            self._vertices[nome] = Vertice(nome=nome, categoria=categoria, x=x, y=y)
            self._adjacencia[nome] = {}

    def adicionar_aresta(
        self,
        origem: str,
        destino: str,
        distancia_km: float,
        tempo_min: float,
        ativa: bool = True,
    ) -> None:
        """Adiciona uma via bidirecional entre `origem` e `destino`."""
        if origem == destino:
            raise ValueError("Não são permitidos laços (origem igual ao destino).")
        if distancia_km <= 0 or tempo_min <= 0:
            raise ValueError("Distância e tempo devem ser maiores que zero.")

        if origem not in self._vertices:
            self.adicionar_vertice(origem)
        if destino not in self._vertices:
            self.adicionar_vertice(destino)

        self._adjacencia[origem][destino] = Aresta(
            origem=origem,
            destino=destino,
            distancia_km=float(distancia_km),
            tempo_min=float(tempo_min),
            ativa=ativa,
        )
        self._adjacencia[destino][origem] = Aresta(
            origem=destino,
            destino=origem,
            distancia_km=float(distancia_km),
            tempo_min=float(tempo_min),
            ativa=ativa,
        )

    def definir_bloqueio_via(self, origem: str, destino: str, bloqueada: bool) -> None:
        """Bloqueia ou desbloqueia uma via existente nos dois sentidos."""
        if origem not in self._adjacencia or destino not in self._adjacencia[origem]:
            raise KeyError(f"Via entre '{origem}' e '{destino}' não encontrada.")
        self._adjacencia[origem][destino].ativa = not bloqueada
        self._adjacencia[destino][origem].ativa = not bloqueada

    def contem_vertice(self, nome: str) -> bool:
        """Verifica se o vértice existe no grafo."""
        return nome in self._vertices

    def obter_vertice(self, nome: str) -> Vertice:
        """Retorna os metadados de um vértice."""
        if nome not in self._vertices:
            raise KeyError(f"Vértice '{nome}' não encontrado.")
        return self._vertices[nome]

    def vertices(self) -> list[str]:
        """Retorna a lista de nomes dos vértices em ordem alfabética."""
        return sorted(self._vertices.keys())

    def vizinhos(self, nome: str, apenas_ativas: bool = True) -> list[Aresta]:
        """Retorna as arestas que partem de `nome`."""
        if nome not in self._adjacencia:
            raise KeyError(f"Vértice '{nome}' não encontrado.")
        arestas = self._adjacencia[nome].values()
        if apenas_ativas:
            return [a for a in arestas if a.ativa]
        return list(arestas)

    def arestas_unicas(self, apenas_ativas: bool = False) -> list[Aresta]:
        """Retorna cada aresta não-direcionada apenas uma vez."""
        resultado: list[Aresta] = []
        vistos: set[tuple[str, str]] = set()
        for origem, mapa in self._adjacencia.items():
            for destino, aresta in mapa.items():
                par = (min(origem, destino), max(origem, destino))
                if par in vistos:
                    continue
                vistos.add(par)
                if apenas_ativas and not aresta.ativa:
                    continue
                resultado.append(
                    Aresta(
                        origem=par[0],
                        destino=par[1],
                        distancia_km=aresta.distancia_km,
                        tempo_min=aresta.tempo_min,
                        ativa=aresta.ativa,
                    )
                )
        resultado.sort(key=lambda a: (a.origem, a.destino))
        return resultado

    def ordem(self) -> int:
        """Retorna o número de vértices |V|."""
        return len(self._vertices)

    def tamanho(self, apenas_ativas: bool = False) -> int:
        """Retorna o número de arestas |E|."""
        return len(self.arestas_unicas(apenas_ativas=apenas_ativas))

    def para_dict(self) -> dict:
        """Serializa o grafo para dicionário compatível com JSON."""
        return {
            "vertices": [
                {
                    "nome": v.nome,
                    "categoria": v.categoria,
                    "x": v.x,
                    "y": v.y,
                }
                for v in (self._vertices[k] for k in self.vertices())
            ],
            "arestas": [
                {
                    "origem": a.origem,
                    "destino": a.destino,
                    "distancia_km": a.distancia_km,
                    "tempo_min": a.tempo_min,
                    "ativa": a.ativa,
                }
                for a in self.arestas_unicas(apenas_ativas=False)
            ],
        }
