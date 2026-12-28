# Drone Intelligence
## Description
This repository presents the code for our solution to the "Drone Intelligence" problem, the final project of the "Machine Learning for Embedded Systems" course at TalTech university.\
The idea is that a set of drones, given a set of primitivies and affordance, should connect to each other in a network, select the admin and subdivide an "high-level" task among different drones to take full advantage of their primitives.



## The Code
1. [main](main.py)\
Entry point the drone

2. [config](./CODE/config.py)\
Contains the varibales and path used throughout the code.\
Examples are the hearthbeat of the drone beacon or the time before a drone is considered lost

3. [simulator](./CODE/SIMULATION/simulation.py)

3. Network Management
    - [__init\_\_](./CODE/NETWORK/__init__.py)\
    Wroks as an entrypoint for the network management and admin selection
    
    -  [network manager](./CODE/NETWORK/network_discovery.py)\
    Takes care or beaconing its presence to enter in a network and to share its affordances

    -  [admin selector](./CODE/NETWORK/admin_election.py)\
    Reads the metadata file contaning the affordances of every other peer in the network and decides which one is the best suited for being the admin

3. Task Decomposition
    - [task distributor](./CODE/TASK_DECOMPOSITION/distribute_task.py)\
    Receives a task to decompose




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

