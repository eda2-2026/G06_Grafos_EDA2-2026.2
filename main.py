"""Ponto de entrada do mini projeto RotaGrafos (EDA2 - Grafos)."""

from __future__ import annotations

import argparse

from src.algoritmos import (
    bfs_menor_caminho_paradas,
    componentes_conexos,
    dfs_alcancaveis,
    dijkstra,
    kruskal_mst,
)
from src.dados import criar_grafo_urbano_df
from src.grafo import Grafo


def _exibir_locais(grafo: Grafo) -> None:
    print("\n=== Locais na Rede ===")
    for i, nome in enumerate(grafo.vertices(), start=1):
        v = grafo.obter_vertice(nome)
        grau = len(grafo.vizinhos(nome, apenas_ativas=True))
        print(f"  {i:2d}. {v.nome:<18} | {v.categoria:<17} | conexões ativas: {grau}")


def _exibir_vias(grafo: Grafo) -> None:
    print("\n=== Vias Cadastradas ===")
    for i, a in enumerate(grafo.arestas_unicas(apenas_ativas=False), start=1):
        status = "ATIVA" if a.ativa else "BLOQUEADA"
        print(
            f"  {i:2d}. {a.origem:<16} <-> {a.destino:<16} | "
            f"{a.distancia_km:5.1f} km | {a.tempo_min:4.0f} min | [{status}]"
        )


def _escolher_vertice(grafo: Grafo, prompt: str) -> str:
    vertices = grafo.vertices()
    for i, nome in enumerate(vertices, start=1):
        print(f"  {i:2d}. {nome}")
    while True:
        entrada = input(prompt).strip()
        if entrada.isdigit():
            idx = int(entrada) - 1
            if 0 <= idx < len(vertices):
                return vertices[idx]
        if grafo.contem_vertice(entrada):
            return entrada
        print("Local inválido. Digite o número da lista ou o nome exato.")


def _imprimir_resultado_caminho(titulo: str, res) -> None:
    print(f"\n--- {titulo} ---")
    if not res.encontrado:
        print("Nenhum caminho ativo disponível entre a origem e o destino.")
        return
    print(f"Rota: {' -> '.join(res.caminho)}")
    print(f"Paradas (arestas): {res.paradas}")
    print(f"Distância total:   {res.distancia_km:.1f} km")
    print(f"Tempo estimado:    {res.tempo_min:.0f} min")
    print(f"Ordem visitada:    {', '.join(res.visitados_em_ordem)}")
    if res.trechos:
        print("Trechos:")
        for t in res.trechos:
            print(
                f"  - {t['origem']} -> {t['destino']} "
                f"({t['distancia_km']:.1f} km, {t['tempo_min']:.0f} min)"
            )


def executar_demo() -> None:
    """Executa uma demonstração automática completa dos algoritmos."""
    grafo = criar_grafo_urbano_df()
    print("============================================================")
    print("  RotaGrafos — Mini Projeto de Grafos (EDA2 2026.2)")
    print("  Cenário: Rede de Entregas e Mobilidade Urbana (DF)")
    print("============================================================")
    print(f"Vértices (|V|): {grafo.ordem()} | Arestas (|E|): {grafo.tamanho()}")

    origem = "UnB FGA (Gama)"
    destino = "UnB Darcy"

    res_bfs = bfs_menor_caminho_paradas(grafo, origem, destino)
    _imprimir_resultado_caminho(
        f"BFS (Menor nº de paradas): {origem} -> {destino}", res_bfs
    )

    res_dist = dijkstra(grafo, origem, destino, criterio="distancia")
    _imprimir_resultado_caminho(
        f"Dijkstra (Menor distância em km): {origem} -> {destino}", res_dist
    )

    res_tempo = dijkstra(grafo, origem, destino, criterio="tempo")
    _imprimir_resultado_caminho(
        f"Dijkstra (Menor tempo em min): {origem} -> {destino}", res_tempo
    )

    print("\n--- Simulação de Incidente na Vida Real ---")
    print("Bloqueando a via 'Sudoeste <-> UnB Darcy' (acidente/obra)...")
    grafo.definir_bloqueio_via("Sudoeste", "UnB Darcy", True)
    res_desvio = dijkstra(grafo, origem, destino, criterio="distancia")
    _imprimir_resultado_caminho(
        f"Dijkstra após bloqueio: {origem} -> {destino}", res_desvio
    )
    grafo.definir_bloqueio_via("Sudoeste", "UnB Darcy", False)

    comps = componentes_conexos(grafo)
    print(f"\n--- Conectividade da Rede (DFS / Componentes Conexos) ---")
    print(f"Total de componentes conexos: {len(comps)}")
    for idx, comp in enumerate(comps, start=1):
        print(f"  Componente {idx}: {', '.join(comp)}")

    mst = kruskal_mst(grafo, criterio="distancia")
    print("\n--- Árvore Geradora Mínima (Kruskal - Menor Malha em km) ---")
    print(f"Rede totalmente conectada: {'Sim' if mst.conexo else 'Não'}")
    print(f"Extensão total mínima: {mst.distancia_total_km:.1f} km ({mst.tempo_total_min:.0f} min)")
    for aresta in mst.arestas:
        print(
            f"  - {aresta.origem:<16} <-> {aresta.destino:<16} "
            f"({aresta.distancia_km:.1f} km | {aresta.tempo_min:.0f} min)"
        )


def menu_interativo() -> None:
    """Inicia a interface de linha de comando interativa."""
    grafo = criar_grafo_urbano_df()

    while True:
        print("\n============================================")
        print("  RotaGrafos (EDA2) — Menu Interativo")
        print("============================================")
        print("1. Listar locais e vias")
        print("2. Menor rota por distância ou tempo (Dijkstra)")
        print("3. Rota com menos paradas (BFS)")
        print("4. Verificar alcance e componentes conexos (DFS)")
        print("5. Calcular rede mínima de conexão (Kruskal - MST)")
        print("6. Bloquear / Desbloquear uma via")
        print("7. Adicionar novo local ou via")
        print("8. Abrir visualizador web interativo")
        print("0. Sair")

        opcao = input("\nEscolha uma opção: ").strip()

        if opcao == "0":
            print("Encerrando RotaGrafos. Até mais!")
            break
        elif opcao == "1":
            _exibir_locais(grafo)
            _exibir_vias(grafo)
        elif opcao == "2":
            print("\nEscolha a ORIGEM:")
            origem = _escolher_vertice(grafo, "Origem (número ou nome): ")
            print("\nEscolha o DESTINO:")
            destino = _escolher_vertice(grafo, "Destino (número ou nome): ")
            criterio_op = input("Otimizar por [1] Distância (km) ou [2] Tempo (min)? ").strip()
            criterio = "tempo" if criterio_op == "2" else "distancia"
            res = dijkstra(grafo, origem, destino, criterio=criterio)
            _imprimir_resultado_caminho(f"Dijkstra ({criterio})", res)
        elif opcao == "3":
            print("\nEscolha a ORIGEM:")
            origem = _escolher_vertice(grafo, "Origem (número ou nome): ")
            print("\nEscolha o DESTINO:")
            destino = _escolher_vertice(grafo, "Destino (número ou nome): ")
            res = bfs_menor_caminho_paradas(grafo, origem, destino)
            _imprimir_resultado_caminho("BFS (Menor nº de paradas)", res)
        elif opcao == "4":
            print("\nEscolha o ponto inicial para DFS:")
            origem = _escolher_vertice(grafo, "Origem (número ou nome): ")
            ordem = dfs_alcancaveis(grafo, origem)
            comps = componentes_conexos(grafo)
            print(f"\nOrdem de visita DFS a partir de '{origem}':")
            print(" -> ".join(ordem))
            print(f"\nComponentes conexos na rede: {len(comps)}")
            for i, comp in enumerate(comps, start=1):
                print(f"  Componente {i} ({len(comp)} locais): {', '.join(comp)}")
        elif opcao == "5":
            criterio_op = input("Minimizar MST por [1] Distância (km) ou [2] Tempo (min)? ").strip()
            criterio = "tempo" if criterio_op == "2" else "distancia"
            mst = kruskal_mst(grafo, criterio=criterio)
            print(f"\n--- Árvore Geradora Mínima (Kruskal - {criterio}) ---")
            print(f"Conectada: {'Sim' if mst.conexo else 'Não'}")
            print(
                f"Custo total: {mst.distancia_total_km:.1f} km | {mst.tempo_total_min:.0f} min"
            )
            for a in mst.arestas:
                print(
                    f"  - {a.origem:<16} <-> {a.destino:<16} "
                    f"({a.distancia_km:.1f} km | {a.tempo_min:.0f} min)"
                )
        elif opcao == "6":
            arestas = grafo.arestas_unicas(apenas_ativas=False)
            _exibir_vias(grafo)
            escolha = input("\nNúmero da via para alternar bloqueio: ").strip()
            if escolha.isdigit() and 1 <= int(escolha) <= len(arestas):
                aresta = arestas[int(escolha) - 1]
                grafo.definir_bloqueio_via(aresta.origem, aresta.destino, aresta.ativa)
                novo_estado = "BLOQUEADA" if aresta.ativa else "ATIVA"
                print(f"Via '{aresta.origem} <-> {aresta.destino}' agora está {novo_estado}.")
            else:
                print("Número inválido.")
        elif opcao == "7":
            sub = input("Adicionar [1] Novo local ou [2] Nova via? ").strip()
            if sub == "1":
                nome = input("Nome do local: ").strip()
                cat = input("Categoria (ex: Bairro, Campus, Hub): ").strip() or "Local"
                try:
                    grafo.adicionar_vertice(nome, categoria=cat, x=450, y=260)
                    print(f"Local '{nome}' adicionado.")
                except ValueError as err:
                    print(f"Erro: {err}")
            elif sub == "2":
                print("\nOrigem da via:")
                o = _escolher_vertice(grafo, "Origem: ")
                print("\nDestino da via:")
                d = _escolher_vertice(grafo, "Destino: ")
                try:
                    dist = float(input("Distância (km): ").strip())
                    tempo = float(input("Tempo (min): ").strip())
                    grafo.adicionar_aresta(o, d, dist, tempo)
                    print(f"Via '{o} <-> {d}' adicionada.")
                except ValueError as err:
                    print(f"Erro: {err}")
        elif opcao == "8":
            from src.web import iniciar_servidor

            iniciar_servidor(grafo=grafo, abrir_navegador=True)
        else:
            print("Opção inválida.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="RotaGrafos — Mini projeto simples de Grafos para EDA2."
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Executa uma demonstração automática dos algoritmos no terminal.",
    )
    parser.add_argument(
        "--web",
        action="store_true",
        help="Inicia a interface visual web no navegador.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Porta do servidor web (padrão: 8000).",
    )
    args = parser.parse_args()

    if args.demo:
        executar_demo()
    elif args.web:
        from src.web import iniciar_servidor

        iniciar_servidor(port=args.port, abrir_navegador=True)
    else:
        menu_interativo()


if __name__ == "__main__":
    main()
