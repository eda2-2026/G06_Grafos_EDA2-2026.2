"""Servidor HTTP nativo (stdlib) para visualização interativa do grafo."""

from __future__ import annotations

import json
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from src.algoritmos import (
    bfs_menor_caminho_paradas,
    componentes_conexos,
    dfs_alcancaveis,
    dijkstra,
    kruskal_mst,
)
from src.dados import criar_grafo_urbano_df
from src.grafo import Grafo

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


def _serializar_caminho(res) -> dict[str, Any]:
    return {
        "encontrado": res.encontrado,
        "caminho": res.caminho,
        "custo_total": res.custo_total,
        "distancia_km": res.distancia_km,
        "tempo_min": res.tempo_min,
        "paradas": res.paradas,
        "visitados_em_ordem": res.visitados_em_ordem,
        "trechos": res.trechos,
    }


def criar_handler(estado: dict[str, Grafo]):
    """Cria o handler HTTP vinculado ao estado compartilhado do grafo."""

    class RotaGrafosHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            return

        def _enviar_json(self, dados: dict[str, Any], status: int = HTTPStatus.OK) -> None:
            corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)

        def _ler_json(self) -> dict[str, Any]:
            tamanho = int(self.headers.get("Content-Length", "0"))
            bruto = self.rfile.read(tamanho) if tamanho > 0 else b"{}"
            return json.loads(bruto.decode("utf-8"))

        def do_GET(self) -> None:
            if self.path in ("/", "/index.html"):
                arquivo = STATIC_DIR / "index.html"
                conteudo = arquivo.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(conteudo)))
                self.end_headers()
                self.wfile.write(conteudo)
                return

            if self.path == "/api/grafo":
                grafo = estado["grafo"]
                self._enviar_json(
                    {
                        "grafo": grafo.para_dict(),
                        "componentes": componentes_conexos(grafo),
                    }
                )
                return

            self._enviar_json({"erro": "Rota não encontrada."}, HTTPStatus.NOT_FOUND)

        def do_POST(self) -> None:
            grafo = estado["grafo"]
            try:
                payload = self._ler_json()

                if self.path == "/api/dijkstra":
                    origem = payload["origem"]
                    destino = payload["destino"]
                    criterio = payload.get("criterio", "distancia")
                    res = dijkstra(grafo, origem, destino, criterio=criterio)
                    self._enviar_json(_serializar_caminho(res))
                    return

                if self.path == "/api/bfs":
                    origem = payload["origem"]
                    destino = payload["destino"]
                    res = bfs_menor_caminho_paradas(grafo, origem, destino)
                    self._enviar_json(_serializar_caminho(res))
                    return

                if self.path == "/api/dfs":
                    origem = payload["origem"]
                    ordem = dfs_alcancaveis(grafo, origem)
                    comps = componentes_conexos(grafo)
                    self._enviar_json(
                        {
                            "origem": origem,
                            "ordem_visita": ordem,
                            "componentes": comps,
                        }
                    )
                    return

                if self.path == "/api/kruskal":
                    criterio = payload.get("criterio", "distancia")
                    mst = kruskal_mst(grafo, criterio=criterio)
                    self._enviar_json(
                        {
                            "arestas": [
                                {
                                    "origem": a.origem,
                                    "destino": a.destino,
                                    "distancia_km": a.distancia_km,
                                    "tempo_min": a.tempo_min,
                                }
                                for a in mst.arestas
                            ],
                            "custo_total": mst.custo_total,
                            "distancia_total_km": mst.distancia_total_km,
                            "tempo_total_min": mst.tempo_total_min,
                            "conexo": mst.conexo,
                            "criterio": mst.criterio,
                        }
                    )
                    return

                if self.path == "/api/bloqueio":
                    origem = payload["origem"]
                    destino = payload["destino"]
                    bloqueada = bool(payload["bloqueada"])
                    grafo.definir_bloqueio_via(origem, destino, bloqueada)
                    self._enviar_json(
                        {
                            "ok": True,
                            "grafo": grafo.para_dict(),
                            "componentes": componentes_conexos(grafo),
                        }
                    )
                    return

                if self.path == "/api/resetar":
                    estado["grafo"] = criar_grafo_urbano_df()
                    self._enviar_json(
                        {
                            "ok": True,
                            "grafo": estado["grafo"].para_dict(),
                            "componentes": componentes_conexos(estado["grafo"]),
                        }
                    )
                    return

                self._enviar_json({"erro": "Endpoint não encontrado."}, HTTPStatus.NOT_FOUND)
            except (KeyError, ValueError, json.JSONDecodeError) as err:
                self._enviar_json({"erro": str(err)}, HTTPStatus.BAD_REQUEST)

    return RotaGrafosHandler


def iniciar_servidor(
    grafo: Grafo | None = None,
    host: str = "127.0.0.1",
    port: int = 8000,
    abrir_navegador: bool = True,
) -> None:
    """Inicia o servidor web local para visualização do grafo."""
    estado = {"grafo": grafo if grafo is not None else criar_grafo_urbano_df()}
    servidor = ThreadingHTTPServer((host, port), criar_handler(estado))
    url = f"http://{host}:{port}"
    print(f"\nServidor web RotaGrafos iniciado em {url}")
    print("Pressione Ctrl+C para encerrar.\n")
    if abrir_navegador:
        webbrowser.open(url)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
    finally:
        servidor.server_close()
