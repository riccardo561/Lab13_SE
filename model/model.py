import copy

import networkx as nx

from database.DAO import DAO


class Model:
    def __init__(self):
        self._lista_geni = []
        self._dizionario_geni = {}
        self._grafo = None


    # Legge i geni dal database, solo la prima volta
    def _leggi_geni(self):
        if len(self._lista_geni) == 0:
            self._lista_geni = DAO.read_all_genes()
            for g in self._lista_geni:  # Dalla lista costruisco anche il dizionario
                self._dizionario_geni[g.id_gene] = g


    # ESERCIZIO 1, GIÀ IMPLEMENTATO: costruzione del grafo.
    # Legge tutte le righe di interazione dal database ed elimina in Python
    # gli autoanelli e le coppie già inserite nell'altro verso
    def createGraph(self):
        self._leggi_geni()

        if self._grafo is not None:
            return self._grafo

        grafo = nx.Graph()
        grafo.add_nodes_from(self._lista_geni)

        for row in DAO.read_all_raw_interactions():
            gene1 = self._dizionario_geni[row["id_gene1"]]
            gene2 = self._dizionario_geni[row["id_gene2"]]
            if gene1 == gene2:  # Un gene che interagisce con se stesso: non è un arco
                continue
            if not grafo.has_edge(gene1, gene2):  # Se la coppia c'è già (nell'altro verso) non la inserisco di nuovo
                grafo.add_edge(gene1, gene2, correlazione=float(row["correlazione"]))

        self._grafo = grafo
        return self._grafo


    def ricerca_cammino(self, gene_sorgente, soglia):
        """
        ESERCIZIO 2: ricerca ricorsiva del cammino di costo massimo.
        :param gene_sorgente: il gene da cui partire
        :param soglia: soglia minima (esclusa) del peso degli archi
        :return: una tupla (cammino, costo), dove cammino è una lista di Gene.
                 Se non si può percorrere alcun arco, ([gene_sorgente], 0).
        """
        self._percorso_massimo=[]
        self._peso_massimo=0
        peso_attuale=0
        parziale=[gene_sorgente]
        self.ricorsione(parziale,peso_attuale,soglia)
        if self._percorso_massimo == []:
            return [], 0
        return self._percorso_massimo, self._peso_massimo
    def ricorsione(self,parziale,peso_attuale,soglia):
        if peso_attuale>self._peso_massimo:
            self._peso_massimo = peso_attuale
            self._percorso_massimo = copy.deepcopy(parziale)
        for vicini in self._grafo.neighbors(parziale[-1]):
            if vicini not in parziale:
                if self.verifica_vincoli(parziale,soglia,vicini):
                    parziale.append(vicini)
                    peso=self._grafo[parziale[-2]][parziale[-1]]['correlazione']
                    self.ricorsione(parziale,peso_attuale+peso,soglia)
                    parziale.pop()
    def verifica_vincoli(self,parziale,soglia,vicini):
        if self._grafo.has_edge(parziale[-1],vicini) is False:
            return False
        if self._grafo[parziale[-1]][vicini]['correlazione'] <= soglia:
            return False
        return True


















