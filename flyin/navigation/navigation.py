from __future__ import annotations
from flyin.drone import Drone
from flyin.zone import Zone, ZoneType, HubType, Color
from flyin.connection import Connection
from flyin.link import Link
# from flyin.display_term import DisplayTerm
# from flyin.display_graph import DisplayGraph


class Navigation():

    nb_turn: int = 0

    # def __init__(self) -> None:
    #     cls = type(self)
    #     print()
    #     DisplayTerm.display_drones_positions()
    #     while Zone.end_hub is not None \
    #             and len(Zone.end_hub.drones) < Drone.nb_drones:
    #         cls.next_turn()
    #     print()
    #     DisplayTerm.print_result()
    #     print()

    #     DisplayGraph().display_window()

#################################################################################################################3

    @classmethod
    def next_turn(cls) -> None:
        new_zone : Zone = Zone.end_hub # type: ignore
        cls.nb_turn += 1
        fleet_to_move: list[Drone] = Drone.fleet.copy()
        nb_drones_previous_move: int = len(fleet_to_move) + 42
        for c in Connection.network.values():
            c.drones.clear()
        while len(fleet_to_move) < nb_drones_previous_move:
            nb_drones_previous_move = len(fleet_to_move)
            for d in fleet_to_move:
                if d.pos != Zone.end_hub:
                    new_zone = cls.path_finding(d)
                    if new_zone != d.pos:
                        d.move(new_zone)
                        fleet_to_move.remove(d)
        # DisplayTerm.display_drones_positions()

    @classmethod
    def path_finding(cls, drone: Drone, target: Zone | None = None) -> Zone:
        if target is None:
            target = Zone.end_hub

        search_zones: set[tuple[Zone, Zone]] = set() # (search_zone, origin_zone)
        next_zone: Zone = drone.pos # type: ignore
        next_path: Zone = drone.pos # type: ignore


        visited_zones: set[Zone] = drone.histo_visited.copy()

        # print("visited", [z.name for z in visited_zones]) ##############################################################3

        for z in drone.pos.connect: # type: ignore
            if len(z.by.drones) < z.by.max_link_capacity:
                if z.to == target:
                    next_zone = z.to
                    next_path = z.to
                elif z.to not in visited_zones and len(z.to.drones) < z.to.max_drones:
                    search_zones.add((z.to, z.to))


        while len(search_zones) > 0 and next_zone != target:

            next_zone, next_path = search_zones.pop()


            if next_zone != target:
                if next_zone not in visited_zones:
                    visited_zones.add(next_zone)
                    for z in next_zone.connect:
                        search_zones.add((z.to, next_path))
                else:
                    next_path = drone.pos # type: ignore

        return (next_path)

##########################################################################################################################








    # @classmethod
    # def path_finding(cls, drone: Drone, target: Zone | None = None) -> Link:
    #     if target is None:
    #         target = Zone.end_hub
    #     pos: Zone = drone.pos # type: ignore
    #     search_zone: Zone = pos
    #     next_link: Link = Link(pos, Connection(pos, pos))
    #     search_path: list[tuple[Zone, Link]] = []

    #     # search_link: Link = Link(pos, Connection(pos, pos))
    #     # search_path: list[tuple[Link, Link]] = []

    #     zones_visited: set[Zone] = drone.histo_visited.copy()

    #     for l in pos.connect:
    #         if l.to == target:
    #             search_zone = target # type: ignore
    #             next_link = l
    #         elif l.to not in zones_visited and len(l.to.drones) < l.to.max_drones:
    #             search_path.append((pos, l))


    #     # next_link: Link = l # type: ignore

    #     while len(search_path) > 0 and search_zone != target:
    #         print("visited ==> ", [z.name for z in zones_visited]) ###################################
    #         print([(z.name, l.to.name) for z, l in search_path]) #########################################
    #         search_zone, next_link = search_path.pop()
    #         print(search_zone.name, next_link.to.name, " | ") ############################################
    #         if search_zone != target:
    #             if search_zone not in zones_visited and len(search_zone.drones) < search_zone.max_drones:
    #                 zones_visited.add(search_zone)
    #                 for l in search_zone.connect:
    #                     search_path.append((l.to, next_link))
        
    #     print(drone.id) ##########################################3333
    #     # if search_zone != target:
    #     #     next_link = Link(pos, Connection(pos, pos))
    #     if next_link.to.name == "dead_end":
    #         exit(24)
    #     return (next_link)



    