# Drone Intelligence
## Destription
This repository presents the code for our solution to the "Drone Intelligence" problem, the final project of the "Machine Learning for Embedded Systems" course at TalTech university.\
The idea is that a set of drones, given a set of primitivies and affordance, should connect to each other in a network, select the admin and subdivide an "high-level" task among different drones to take full advantage of their primitives.



## The Code
1. [main](main.py)\
High level controller that calls the other functions

2. [Admin Selector](./CODE/select_admin.py)\
This program takes care of "creating the network" of drones, by sharing information between drones and selecting the admin.\
The admin is selected by flagging "True" the admin field.

3. [Task Subdivisor](./CODE/distribute_task.py)\
This program reads the metadata and the primitives, it then takes higher level tasks and subdivides them between dronesusing such information.



## The Metadata
1. [Drone Specifics](./DRONES)\
Contains the affordances file for every available drone.\
In a python simulation the script takes as input the drone id to be simulated.\ 
In a real-world implementation, this folder is substituted by a single file: "my_affordances.json". This is the file that the drone should share with the others. 

2. [Drone Metadata](./DATA/metadata.json)\
This file contains for every drone the metadata and the affordances.

3. [General Primitives](./DATA/primitives.json)\
It is a list of all the primitives that the admin can decide to use.



## How to Git
```bash
git add .
git commit -m "Keyword: Brief description" -m "Long description"
git push origin --branch--
```
The possible Keywords are:
1. Feat > For new features, such as code or functionalities
2. Fix > For fixed bugs
3. Ref > Code refactories that did not bring change in code behaviour

