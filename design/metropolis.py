"""Writes every building of the large cities and the mega city, and all props. Run from the project folder; prints CHECK lines for faults."""
import mega_hospital
import metropolis_dune
import metropolis_lakeshore
import metropolis_neon
import metropolis_props
import metropolis_services
import metropolis_shared
import metropolis_strait_high
import metropolis_strait_low
from metropolis_lib import report

if __name__ == '__main__':
    for part in (metropolis_props, metropolis_services, mega_hospital, metropolis_shared, metropolis_strait_low, metropolis_strait_high, metropolis_neon, metropolis_lakeshore, metropolis_dune):
        part.main()
    report()