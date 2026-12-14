import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        # TODO
        self.G = nx.Graph()  # [GRAFO] Non orientato e pesato
        self._magazzini = []
        self._id_map = {}  # [ID MAP] {id: Magazzino}
        self._best_path = []
        self._best_weight = float("inf")

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        # TODO
        self.G.clear()  # [CLEAR] Reset se l'utente cambia anno

        self._magazzini = DAO.read_all_magazzini()
        for m in self._magazzini:
            self._id_map[m.id] = m

        fattori = {"autostrada": 1.0, "statale": 1.5, "sterrata": 2.0}

        rotte = DAO.read_rotte_by_year(year)
        for r in rotte:
            u = self._id_map[r.id_magazzino1]
            v = self._id_map[r.id_magazzino2]
            peso = float(r.distanza) * fattori[r.tipo_strada]  # [DECIMAL] Cast obbligatorio
            self.G.add_edge(u, v, weight=peso)  # [WEIGHT] Chiave standard NetworkX
            #Nessun return

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        # TODO
        if self.G.number_of_edges() == 0:
            return None, None

        pesi = []
        for u, v, p in self.G.edges(data="weight"):
            pesi.append(p)

        return min(pesi), max(pesi)


    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        # TODO
        minori = 0
        maggiori = 0
        for u, v, p in self.G.edges(data="weight"):
            if p < soglia:
                minori += 1
            elif p > soglia:
                maggiori += 1

        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    # TODO
    def get_shortest_path_recursive(self, soglia):
        self._best_path = []
        self._best_weight = float("inf")  # [INIT MIN] Sempre +infinito

        for nodo in self.G.nodes():  # [LOOP SORGENTI] Nessuna partenza fissa
            self._ricorsione([nodo], 0.0, soglia)

        return self._best_path, self._best_weight

    def _ricorsione(self, parziale, peso_corrente, soglia):
        if peso_corrente >= self._best_weight:  # [PRUNING] Taglia rami gia peggiori
            return

        if len(parziale) >= 3:  # [CASO BASE] Almeno 2 archi (pesi > 0 -> stop subito)
            self._best_weight = peso_corrente
            self._best_path = list(parziale)  # [COPIA] Mai assegnare parziale diretto
            return

        ultimo = parziale[-1]
        for vicino in self.G.neighbors(ultimo):
            w = self.G[ultimo][vicino]["weight"]
            if vicino not in parziale and w > soglia:
                parziale.append(vicino)
                self._ricorsione(parziale, peso_corrente + w, soglia)
                parziale.pop()  # [BACKTRACKING]

    def get_shortest_path_nx(self, soglia):
        G_filt = nx.Graph()
        for u, v, w in self.G.edges(data="weight"):
            if w > soglia:
                G_filt.add_edge(u, v, weight=w)

        best_path = []
        best_weight = float("inf")
        nodi = list(G_filt.nodes())

        for i in range(len(nodi)):
            for j in range(i + 1, len(nodi)):
                u = nodi[i]
                v = nodi[j]
                peso_diretto = None

                if G_filt.has_edge(u, v):  # [ESCLUDI 1 ARCO] Rimuovi arco diretto temporaneamente
                    peso_diretto = G_filt[u][v]["weight"]
                    G_filt.remove_edge(u, v)

                try:
                    w_tot, path = nx.single_source_dijkstra(G_filt, u, v, weight="weight")
                    if len(path) >= 3 and w_tot < best_weight:
                        best_weight = w_tot
                        best_path = path
                except nx.NetworkXNoPath:
                    pass

                if peso_diretto is not None:  # [RIPRISTINA] Rimetti l'arco diretto
                    G_filt.add_edge(u, v, weight=peso_diretto)

        return best_path, best_weight

