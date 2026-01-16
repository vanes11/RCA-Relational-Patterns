# From Relational Context Family (RCF) to  Relational Patterns.


> RCA (Relational Concept Analysis) result on an Relational Context Family (RCF), is a set of inter-connected lattices through relational attributes, 
called Concept Lattice Family (CLF), one lattice per formal context of the RCF.  Interpreting such a CLF is known as a difficult task because it requires navigating between the lattices.

> This proposes transforming the CLF into a set of RCA relational patterns (called EAR-patterns) providing a compact and readable representation of the RCA results. These EAR patterns improve both the exploration and interpretation of results by providing a synthetic and structured view of inter-concept relationships.


This repository contains:

    - *dependency_graph.py*: for the construction of the dependency graph of a relational concept lattices family.
    - *dependency_without_redundancy.py*: for the construction of the dependency graph of a relational concept lattices family **with the removal of redundant relational attributes**.
    - *scc.py* : for calculating the SCCs of the dependency graph. SCCs have edges induced by subsumption relationships and those induced by relational attributes.
    - *scc_without_subsomption.py*: for calculating the SCCs of the dependency graph without the subsumption relationships 
    - *rca-concept-pattern.py*: for calculating RCA relational patterns (EAR-patterns) of the dependency graph. These EAR-patterns SCCS without *subsumption relationships and  redundant relational attributes*.

For example, the files *anima*ls.dot* and *food.dot* contain the results of RCA on an RCF about animals and the food they eat.

    - *animals_food_dependency_graph.dot*:  contains the corresponding dependency graph. 
    - *EAR_patterns_animals_food_dependency_graph.dot*: represents the set of EAR_patterns in .dot format.
    - *EAR-patterns_animals_food_dependency_graph.svg*:  is the svg output of these EAR patterns.

> The article transformation process is available here: https://www.sciencedirect.com/science/article/pii/S0888613X25001379?casa_token=-GPBTbgrrckAAAAA:bm3K9KEJJ6SLStOL2oz898cA8IJm-ReQIu5auXWftLnCXWDKzeAALoTanform3CMIfJiBykXdQ