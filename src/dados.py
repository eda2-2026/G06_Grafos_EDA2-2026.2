"""Conjunto de dados realistas: Rede de Entregas e Mobilidade Urbana (DF)."""

from src.grafo import Grafo


def criar_grafo_urbano_df() -> Grafo:
    """Cria um grafo representando uma rede logística urbana no Distrito Federal.

    Os pesos incluem distância real aproximada (km) e tempo estimado (min),
    permitindo comparar caminhos com menos paradas (BFS), menor distância e
    menor tempo (Dijkstra), além da malha mínima de conexão (Kruskal).
    """
    grafo = Grafo()

    locais = [
        ("Taguatinga", "Hub Oeste", 105, 195),
        ("Águas Claras", "Residencial", 205, 310),
        ("UnB FGA (Gama)", "Campus", 175, 450),
        ("Guará", "Residencial", 350, 295),
        ("Sudoeste", "Comercial", 435, 195),
        ("Rodoviária", "Terminal Central", 605, 200),
        ("UnB Darcy", "Campus", 625, 80),
        ("Asa Sul", "Centro / Saúde", 585, 325),
        ("Aeroporto", "Hub Aéreo", 495, 445),
        ("Lago Sul", "Residencial", 775, 330),
    ]

    for nome, categoria, x, y in locais:
        grafo.adicionar_vertice(nome, categoria=categoria, x=x, y=y)

    # (origem, destino, distancia_km, tempo_min)
    vias = [
        ("Taguatinga", "Águas Claras", 6.5, 14),
        ("Taguatinga", "Sudoeste", 18.0, 20),       # Via expressa (Estrutural): mais longa em km, mais rápida
        ("Taguatinga", "UnB FGA (Gama)", 24.0, 32),
        ("Águas Claras", "Guará", 9.0, 18),
        ("Águas Claras", "UnB FGA (Gama)", 19.5, 25),
        ("Guará", "Sudoeste", 7.0, 12),
        ("Guará", "Aeroporto", 10.5, 15),
        ("Guará", "Asa Sul", 11.0, 20),
        ("Sudoeste", "Rodoviária", 7.5, 15),
        ("Sudoeste", "UnB Darcy", 10.5, 19),
        ("Sudoeste", "Asa Sul", 6.0, 13),
        ("Rodoviária", "UnB Darcy", 5.5, 11),
        ("Rodoviária", "Asa Sul", 4.5, 12),
        ("Rodoviária", "Lago Sul", 9.5, 14),
        ("UnB Darcy", "Lago Sul", 12.0, 18),
        ("Asa Sul", "Aeroporto", 8.5, 13),
        ("Asa Sul", "Lago Sul", 8.0, 15),
        ("Aeroporto", "Lago Sul", 11.5, 16),
        ("Aeroporto", "UnB FGA (Gama)", 23.0, 24),
    ]

    for origem, destino, dist, tempo in vias:
        grafo.adicionar_aresta(origem, destino, distancia_km=dist, tempo_min=tempo)

    return grafo
