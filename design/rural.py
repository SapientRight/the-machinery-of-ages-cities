"""Writes every village and town building: python -B design/rural.py"""
import rural_frontier
import rural_town
import rural_village
from rural_lib import BUILT


def make():
    rural_village.make()
    rural_frontier.make()
    rural_town.make()


if __name__ == '__main__':
    make()
    print(len(BUILT), 'buildings')
