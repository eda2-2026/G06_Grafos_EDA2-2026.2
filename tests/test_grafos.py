"""Testes unitários para o mini projeto RotaGrafos (EDA2)."""

import json
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

from src.algoritmos import (
    bfs_menor_caminho_paradas,
    componentes_conexos,
    dfs_alcancaveis,
    dijkstra,
    kruskal_mst,
)
from src.dados import criar_grafo_urbano_df
from src.grafo import Grafo
from src.web import criar_handler


class TestGrafoEstrutura(unittest.TestCase):
    def test_adicionar_vertices_e_arestas_bidirecionais(self) -> None:
        g = Grafo()
        g.adicionar_aresta("A", "B", distancia_km=5.0, tempo_min=10.0)
        self.assertEqual(g.ordem(), 2)
        self.assertEqual(g.tamanho(), 1)
        self.assertEqual(len(g.vizinhos("A")), 1)
        self.assertEqual(len(g.vizinhos("B")), 1)
        self.assertEqual(g.vizinhos("A")[0].destino, "B")
        self.assertEqual(g.vizinhos("B")[0].destino, "A")

    def test_bloqueio_de_via_desativa_dois_sentidos(self) -> None:
        g = Grafo()
        g.adicionar_aresta("A", "B", 3.0, 5.0)
        g.definir_bloqueio_via("A", "B", True)
        self.assertEqual(len(g.vizinhos("A", apenas_ativas=True)), 0)
        self.assertEqual(len(g.vizinhos("B", apenas_ativas=True)), 0)
        self.assertEqual(g.tamanho(apenas_ativas=True), 0)

        g.definir_bloqueio_via("B", "A", False)
        self.assertEqual(g.tamanho(apenas_ativas=True), 1)

    def test_validacoes_grafo(self) -> None:
        g = Grafo()
        with self.assertRaises(ValueError):
            g.adicionar_aresta("A", "A", 1.0, 1.0)
        with self.assertRaises(ValueError):
            g.adicionar_aresta("A", "B", -2.0, 5.0)


class TestAlgoritmosGrafos(unittest.TestCase):
    def setUp(self) -> None:
        self.grafo = Grafo()
        # A-D direto: poucas paradas (1), mas longo em km e tempo
        self.grafo.adicionar_aresta("A", "D", 30.0, 40.0)
        # A-B-D: menor distancia (8 + 7 = 15 km), tempo 25 min
        self.grafo.adicionar_aresta("A", "B", 8.0, 15.0)
        self.grafo.adicionar_aresta("B", "D", 7.0, 10.0)
        # A-C-D: mais longo em km (12 + 12 = 24 km), mais rapido em tempo (5 + 6 = 11 min)
        self.grafo.adicionar_aresta("A", "C", 12.0, 5.0)
        self.grafo.adicionar_aresta("C", "D", 12.0, 6.0)

    def test_bfs_menor_numero_paradas(self) -> None:
        res = bfs_menor_caminho_paradas(self.grafo, "A", "D")
        self.assertTrue(res.encontrado)
        self.assertEqual(res.caminho, ["A", "D"])
        self.assertEqual(res.paradas, 1)

    def test_dijkstra_por_distancia_e_tempo(self) -> None:
        res_dist = dijkstra(self.grafo, "A", "D", criterio="distancia")
        self.assertTrue(res_dist.encontrado)
        self.assertEqual(res_dist.caminho, ["A", "B", "D"])
        self.assertEqual(res_dist.distancia_km, 15.0)

        res_tempo = dijkstra(self.grafo, "A", "D", criterio="tempo")
        self.assertTrue(res_tempo.encontrado)
        self.assertEqual(res_tempo.caminho, ["A", "C", "D"])
        self.assertEqual(res_tempo.tempo_min, 11.0)

    def test_dijkstra_recalcula_com_bloqueio_e_falha_quando_isolado(self) -> None:
        self.grafo.definir_bloqueio_via("A", "B", True)
        res = dijkstra(self.grafo, "A", "D", criterio="distancia")
        self.assertEqual(res.caminho, ["A", "C", "D"])

        self.grafo.definir_bloqueio_via("A", "C", True)
        self.grafo.definir_bloqueio_via("A", "D", True)
        res_sem_rota = dijkstra(self.grafo, "A", "D", criterio="distancia")
        self.assertFalse(res_sem_rota.encontrado)
        self.assertEqual(res_sem_rota.caminho, [])

    def test_dfs_e_componentes_conexos(self) -> None:
        alcancaveis = dfs_alcancaveis(self.grafo, "A")
        self.assertEqual(set(alcancaveis), {"A", "B", "C", "D"})
        self.assertEqual(len(componentes_conexos(self.grafo)), 1)

        # Isola o vértice A
        self.grafo.definir_bloqueio_via("A", "B", True)
        self.grafo.definir_bloqueio_via("A", "C", True)
        self.grafo.definir_bloqueio_via("A", "D", True)
        comps = componentes_conexos(self.grafo)
        self.assertEqual(comps, [["A"], ["B", "C", "D"]])

    def test_kruskal_mst(self) -> None:
        mst = kruskal_mst(self.grafo, criterio="distancia")
        self.assertTrue(mst.conexo)
        self.assertEqual(len(mst.arestas), self.grafo.ordem() - 1)
        # A-B (8), B-D (7), C-D (12) => 27.0 km
        self.assertEqual(mst.distancia_total_km, 27.0)


class TestDatasetDF(unittest.TestCase):
    def test_dataset_urbano_conexo_e_consistente(self) -> None:
        grafo = criar_grafo_urbano_df()
        self.assertEqual(grafo.ordem(), 10)
        self.assertGreaterEqual(grafo.tamanho(), 15)
        self.assertEqual(len(componentes_conexos(grafo)), 1)

        res_dist = dijkstra(grafo, "UnB FGA (Gama)", "UnB Darcy", criterio="distancia")
        res_tempo = dijkstra(grafo, "UnB FGA (Gama)", "UnB Darcy", criterio="tempo")
        self.assertTrue(res_dist.encontrado)
        self.assertTrue(res_tempo.encontrado)
        self.assertLessEqual(res_dist.distancia_km, res_tempo.distancia_km)
        self.assertLessEqual(res_tempo.tempo_min, res_dist.tempo_min)

        mst = kruskal_mst(grafo, criterio="distancia")
        self.assertTrue(mst.conexo)
        self.assertEqual(len(mst.arestas), grafo.ordem() - 1)


class TestServidorWebAPI(unittest.TestCase):
    def test_endpoints_principais(self) -> None:
        estado = {"grafo": criar_grafo_urbano_df()}
        servidor = ThreadingHTTPServer(("127.0.0.1", 0), criar_handler(estado))
        port = servidor.server_address[1]
        thread = threading.Thread(target=servidor.serve_forever, daemon=True)
        thread.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/grafo") as resp:
                self.assertEqual(resp.status, 200)
                dados = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(len(dados["grafo"]["vertices"]), 10)

            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/dijkstra",
                data=json.dumps(
                    {
                        "origem": "UnB FGA (Gama)",
                        "destino": "UnB Darcy",
                        "criterio": "distancia",
                    }
                ).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req) as resp:
                self.assertEqual(resp.status, 200)
                rota = json.loads(resp.read().decode("utf-8"))
                self.assertTrue(rota["encontrado"])
                self.assertEqual(rota["distancia_km"], 41.5)
        finally:
            servidor.shutdown()
            servidor.server_close()


if __name__ == "__main__":
    unittest.main()
