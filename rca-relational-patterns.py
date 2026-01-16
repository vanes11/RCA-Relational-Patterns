import networkx as nx
import pydot
#from networkx.drawing.nx_pydot import read_dot, write_dot
import matplotlib.pyplot as plt
import dependency_without_redundancy as rca_rcl

#-----------------------------------------------------------------------------------------------------------
# We are interested in lattices with complete extensions and intensions, knowing that the file containing 
# the entire lattice family only contains the reduced representation of the lattices.
#-------------------------------------------------------------------------------------------------------------

#notes : la gestion des labels multiples est à revoir (lorsque 2 conepts sont reliés par plusieurs relations différentes), voir *****

def relational_pattern(dot_list, dot_merge):
    """ dot_merge_result est une chaine.dot qui represente le nom fichier qui contiendra la fusion des
    fichiers dot et qui sera utilisé pour l'extraction des scc """

    input_file_path = rca_rcl.dependency_graph(dot_list, dot_merge)
    G = nx.drawing.nx_pydot.read_dot(input_file_path)

    DG = nx.DiGraph(G) # Convertir en graphe orienté de NetworkX
    scc = list(nx.strongly_connected_components(DG))
 
    H = nx.DiGraph() # graphe resultat

    # Ajouter les composantes connues comme sous-graphes
    # Afficher les attributs relationnels entre les concepts de chaque SCC
    for i, component in enumerate(scc):
        #subgraph = G.subgraph(component).copy()
        for node in component:
            H.add_node(node, label=G.nodes[node]['label'], shape='record') #on conserve les caractéristique des noeuds : record et autres
        for node1 in component:
            for node2 in component:
                if DG.has_edge(node1, node2) and DG[node1][node2].get('style', '') != 'dotted': #and  DG[node1][node2].get('label', '').endswith("_r"):# pour exclure les relations de subsomption
                    label = eval(DG[node1][node2].get('label', ''))# pour l'evaluation, pour faire comprende que c'est bien une chaine.
                    
                    #*****
            
                    # gestion de labels multiples 
                    #label_list = label.split('\\n')
                    #target = str(label_list[0])
                    #cond = label.endswith("_r") # condition à revoir, car on peut avoir une arête avec label multiple qui melange les attributs avec relation inverses et directes (il faudra tester chaque élément de la liste)
                    
                    #*****
                    if not label.endswith("_r"):
                        #on  affiche pas les attributs relationnels portés par les relations inverses  
                        H.add_edge(node1, node2, label=DG[node1][node2].get('label', ''))#, style = DG[node1][node2].get('style', ''))
    

    # Sauvegarder le nouveau graphe dans un fichier DOT
    file_path = dot_merge.split("dot") # nom du fichier de sortie
    result_file_path = "EAR_patterns_" + file_path[0] + "dot"
    nx.drawing.nx_pydot.write_dot(H, result_file_path) # savgegarde le graphe des composantes connexes dans le chemin indiqué

    (result_patterns,) = pydot.graph_from_dot_file(result_file_path) # Utiliser pydot pour visualiser le graphe

    
    result_patterns.write_svg("EAR-patterns_" + file_path[0]+"svg")

  





if __name__ =="__main__":
    
    animals_food = ["animals.dot", "food.dot"]
    relational_pattern(animals_food, "animals_food_dependency_graph.dot")
