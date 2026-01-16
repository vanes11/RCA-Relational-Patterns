#-----------------------------------------------------------------
# Calcul des composantes fortements connexes (SCC) 
# du graphe dépendances d'une famille de treillis relationnelle.
#-----------------------------------------------------------------


import networkx as nx
import pydot
#import matplotlib.pyplot as plt
import dependency_graph as scc_complet

def rcl_scc(dot_list, dot_merge):
    """ dot_merge est une chaine.dot qui represente le nom fichier qui contiendra la fusion des
    fichiers dot et qui sera utilisé pour l'extraction des SCCs."""

    
    input_file_path = scc_complet.dependency_graph(dot_list, dot_merge)

    G = nx.drawing.nx_pydot.read_dot(input_file_path)

    DG = nx.DiGraph(G) # Convert to NetworkX directed graph
    scc = list(nx.strongly_connected_components(DG))
    H = nx.DiGraph() # graphe resultat

   
    # Ajouter les composantes connues comme sous-graphes
    # Afficher les attributs relationnels entre les concepts de chaque SCC
    for i, component in enumerate(scc):
        for node in component:
            H.add_node(node, label=G.nodes[node]['label'], shape='record') #on conserve les caractéristique des noeuds : record et autres
        for node1 in component:
            for node2 in component:
                if DG.has_edge(node1, node2):
                    H.add_edge(node1, node2, label=DG[node1][node2].get('label', ''), style = DG[node1][node2].get('style', ''))
    
    # Sauvegarder le nouveau graphe dans un fichier DOT
    file_path = dot_merge.split("dot") # nom du fichier de sortie
    result_file_path = "scc_" + file_path[0] + "dot"
    nx.drawing.nx_pydot.write_dot(H, result_file_path) # sauvegarde le graphe des composantes connexes dans le chemin indiqué

    (result_patterns,) = pydot.graph_from_dot_file(result_file_path) # Utiliser pydot pour visualiser le graphe

    #result_patterns.write_png("scc_" + file_path[0]+"png")
    #result_patterns.write_dot("rcl_to_scc.dot")
    result_patterns.write_svg("scc_" + file_path[0]+"svg")

    # Afficher l'image générée
    #img = plt.imread("scc_"+ file_path[0]+"png")
    #plt.imshow(img)
    #plt.axis('off')
    #plt.show()


if __name__ =="__main__":
    
   
    animals_food = ["animals.dot", "food.dot"]
    rcl_scc(animals_food, "animals_food_dependency_graph.dot")

    
