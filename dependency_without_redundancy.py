#--------------------------------------------------------------------
#Removal of redundant relational attributes in the dependency graph
#---------------------------------------------------------------------

import pydot # pour les manipulations sur le graphe
#from dependency_graph import nodes_graph_creation, concepts_infos, concepts_infos_merge


def nodes_graph_creation(input_file_path, result_file_path):
    """ prend un ficchier dot rca et supprime la ligne
    node [fontname="DejaVu Sans", margin="0.03,0.03"]; 
    qui est consideré comme un noeud lors de recuperation des noeuds dans le dot 
    et cree et retourne un nouveau graph ##(paramètre result_file_path) qui ne contient que des noeuds, car les relations 
    de subsomption du treillis ne sont pas traités  pour le moment """

    result_file_path = str(result_file_path) + ".dot"
    (input_graph,) = pydot.graph_from_dot_file(str(input_file_path))
    rcl = pydot.Dot("rcl_graph") # creation du graphe resultat
    
 
    for node in input_graph.get_nodes(): # ajout des noeuds dans rcl
        rcl.add_node(node)
    # reformulation des arêtes
    for edge in input_graph.get_edges():
        source = edge.get_source().split(":")# renommage des arêtes
        destination = edge.get_destination().split(":")
        source = source[0]
        destination = destination[0]
        new_edge =pydot.Edge(source, destination, style= "dotted")   #creation de la nouvelle arête
        rcl.add_edge(new_edge)
    rcl.write_raw(result_file_path)  # pour la sauvegarde
 
    with open(result_file_path, 'r') as file:
        lines = file.readlines()
    filtered_lines = [line for line in lines if not line.startswith("node")] # supprimer la line  node [fontname="DejaVu Sans", margin="0.03,0.03"] qui est considéré comme un noeud
    with open(result_file_path, 'w') as file:
        file.writelines(filtered_lines)

    return result_file_path #, lattice_edges




def concepts_infos(input_file,result_file_path):
    """ construit le dictionnaire des informations 
     sur les concepts du fichier dot """
    
    concept_infos = {} # dictionnaire qui à chaque nom de concept en clé associe son id [0], intent [1], extent[2]
    concept_id = {} # dictionnaire qui à chaque nom de concept (dans le treillis) associe son son id dans le  dot
    #new_lattice, lattice_edges = nodes_graph_creation(input_file, result_file_path)
    (input_file_path,) = pydot.graph_from_dot_file(nodes_graph_creation(input_file, result_file_path)) 


    for node in input_file_path.get_nodes():
        infos = [node.get_name()] # id du concept/noeud
    
        label_details = node.get_label().split("<tr>") # contient  : le nom du concept, son intent et son extent dans des balises <tr>        
        concept_name = label_details[1].split("</td>")
        concept_name = concept_name[0][4:]# on supprime <td>
        concept_name = concept_name.replace("Concept_", "C_", 1) # remplacement de la première occurence de  "Concept_" par "C_"

        intent = label_details[2].split("<br/>")
        intent[0] = intent[0][4:] # on supprime <td>
        intent = intent[:-1]
        infos.append(intent)

        extent = label_details[3].split("<br/>")
        extent[0] = extent[0][4:] # on supprime <td>
        extent = extent[:-1] 
        extent = "\n".join(extent)
        infos.append(extent)
        concept_infos[concept_name] = infos
        concept_id[concept_name] = node.get_name()
    return concept_infos#, concept_id #"", lattice_edges


      
def concepts_infos_merge(pydot_rcl_list, result_file_path):
    """ prend une famille de treillis et retourne le grand dictionnaire
     contenant les infos sur l'ensemble des concepts de cette rcl """
    
    concept_infos_merge = {}
    #concept_id_merge = {}
    for lattice in pydot_rcl_list:
        
        concept_infos= concepts_infos(lattice, result_file_path)

        for concept_name in concept_infos.keys() : 
            concept_infos_merge[concept_name] = concept_infos[concept_name]

    return concept_infos_merge #, concept_id_merge, 




def delete_redundant_attributes(concept_infos_merge, concept, concept_name):
    """ prend un concept et supprime les attributs relationnels redondants dans son intent. 
    Le paramètre "concept" est une liste contenant les informations sur le concept correspondant
    et le paramètre id est l'indentifiant du dictionnaire dans concept_infos_merge.
    "concept_name" est le nom du concept dont les infos sont contenues dans la liste concept"""
    
    formal_attributes = []
    relationnel_attributes = []

    #recuperation des relations/contextes relationnels distinctes impliqués dans l'intent de ce concept
    for attribut in concept[1]:
        target_concept =attribut.split('(') # split('(') sur chaque elemt de intent pour verifier s'il est relationnel
        if len(target_concept) == 2 and target_concept[1][-1]==')':# c'est un attribut relationnel
            #relation_name.append(target_concept[0]) # on tien egalement compte du quantificateur, les 2 vont ensembles on laisse un peu de côté
            target_name =target_concept[1][:-1]
            target2 = target_concept[1][:-1] # nom complet du noeud cible
            target1 = concept_name.replace("C", "Concept", 1)# nom complet de concept_name
            target_name = target_name.replace("Concept_", "C_", 1)
            target_concept = str(target_concept[0]) # 1ere moitié de l'attribut relationnel

            if target_concept.endswith("_r"): #l'attribut relationnel est induit par une relation inverse 
                relation = target_concept[:-2] + "(" + target1 + ")" # construction de la relation inverse(donc directe) de l'attribut
                if relation in concept_infos_merge[target_name][1]:# il s'agit d'un attribut relationnel non redondant, car la relation existe dans les 2 sens
                    relationnel_attributes.append(target_concept + "(" + target2+ ")")
        
            else:
                relation = target_concept + "_r(" + target1 + ')'
                if relation in concept_infos_merge[target_name][1]:
                    relationnel_attributes.append(target_concept + "(" + target2 + ")")
             
        elif attribut != '':
            formal_attributes.append(attribut)


    return relationnel_attributes, formal_attributes


def dot_file_construction(input_file_path, concept_infos_merge, result_file_path):
    """ prend un .dot rca et formalise le nouveau fichier (i.e output_file.dot) dot adequat 
    pour  le calcul des scc 
    concept_id_merge est le dictionnaire qui associe au nom de concept (dans le treillis), s
    on id dans le dot file pour l'ensemle des treillis de la rcl"""

    concept_labels ={}
    (rcl,) = pydot.graph_from_dot_file(nodes_graph_creation(input_file_path, result_file_path)) # creation du graph associé à "input_file_path"
    concept_infos = concepts_infos(input_file_path,result_file_path)  #recuperation des infos sur les concepts : nom de concepts, intent, extent, # et ajout de nouvelles arêtes et formulation de nouveau label
    
    for concept in concept_infos.keys():
        multi_labels = {}
        relationnal_attributes, formal_attributes = delete_redundant_attributes(concept_infos_merge, concept_infos[concept], concept)
        #print(relationnal_attributes, formal_attributes, concept)

        for attribut in relationnal_attributes:
            target_concept =attribut.split('(') #on fait un split sur '(' sur chaque elemt de intent pour verifier s'il est relationnel
            if len(target_concept) == 2 and target_concept[1][-1]==')':
                target_name =target_concept[1][:-1]
                target_name = target_name.replace("Concept_", "C_", 1) # remplacement de la première occurence de  "Concept_" par "C_"
                target =concept_infos_merge[target_name][0] #noeud vers lequel l'attribut relationnel pointe


                #gestion des attributs multiples
                if target_name not in multi_labels:
                    multi_labels[target_name] =  [concept_infos[concept][0], target, target_concept[0]] # premier are : source, target, label   
                else:              # au moins le 2eme label
                    infos = multi_labels[target_name] 
                    infos[-1] = infos[-1] + "\n"+target_concept[0]  
                    multi_labels[target_name] = infos 

        
         #construction des arêtes orientés sortant/partant d'un concept
        for cle in multi_labels.keys(): #0: source, 1: target, 2: label
            new_edge =pydot.Edge(multi_labels[cle][0], multi_labels[cle][1], label = multi_labels[cle][2])#, style= "dotted")   #creation de la nouvelle arête
            rcl.add_edge(new_edge)
               
       #construction du nouveau label du concept comprenant : nom_concept, attribut_formel, extent  
        formal_attributes = "\n".join(formal_attributes)
        label=[concept, formal_attributes, concept_infos[concept][2]]
        label = "|".join(label)
        concept_labels[concept_infos[concept][0]] = "{" + label + "}"

     #remplacement des labels des noeuds dans le graphe
    for node in rcl.get_nodes():
        node.set_shape('record')
        node.set_label(concept_labels[node.get_name()])
       
    result_file_path = str(result_file_path) + ".dot"
    rcl.write_raw(result_file_path) # write_raw() pour la sauvegarde
    return result_file_path # retourne le nom du fichier resultat

   


            

    
def dependency_graph(dot_file_paths_list, merged_file_output):
    """ retourne le fichier dot final qui combine/fusionne les.dot de tous les treillis de la rcl
    dot_file_paths_list = pydot_rcl_list  dans la fonction concepts_infos_merge(). 
    Le resultat constitue alors le graphe de dépendances correspondant."""

    result_file_path = "intermediare" #fichier intermediare utile pour certaines fonctions ,le ".dot" sera rajouté après
    concept_id_merge = concepts_infos_merge(dot_file_paths_list,result_file_path)#,result_file_path)
    merged_dot = pydot.Dot(graph_type='digraph') # fichier dot resultant de la fusion
    new_dot_files = []
    #new_dot_files = [dot_file_construction(file, concept_id_merge, i) for i, file in enumerate(dot_file_paths_list)]
    for i, file in enumerate(dot_file_paths_list):
        new_dot_files.append(dot_file_construction(file, concept_id_merge, i))

    for dot_file in new_dot_files:
        (lattice,) = pydot.graph_from_dot_file(dot_file)

    # Ajouter tous les nœuds et arêtes de ce graphe au graphe fusionné
        for node in lattice.get_nodes():
            merged_dot.add_node(node)
        for edge in lattice.get_edges():
            merged_dot.add_edge(edge)
        #for subgraph in lattice.get_subgraphs():
            #merged_dot.add_subgraph(subgraph)

    # Sauvegarder le nouveau graphe fusionné dans un fichier DOT
    merged_dot.write(merged_file_output)
    return merged_file_output

        



if __name__ =="__main__":
    
    animals_food = ["animals.dot", "food.dot"]
  
    dependency_graph(animals_food, "animals_food_dependency_graph.dot")
    