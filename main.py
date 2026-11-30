import argparse
from CODE import distribute_task, select_admin





def main(drone_id):
    # The following code is used to share information between the drones, and set to "TRUE" the metadata of the drone that is selected as admin.
    select_admin(drone_id)

    # The following function uses the information shared by the drones to distribute the taksks among the drones.
    distribute_task()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Drone Intelligence System")
    parser.add_argument("-d", "--drone", type=int, help="Specify the drone ID to run the code on")
    args = parser.parse_args()
    
    
    main(args.drone)