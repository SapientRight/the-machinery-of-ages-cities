"""Writes all small and medium city buildings. Building names as arguments limit the run to those.

midcity_lib: views, facades, stairs, roofs. midcity_rooms, midcity_public: furnished rooms. midcity_check: tests.
"""
import importlib

for part in ('aegean', 'aegean_more', 'nordic', 'rosewood', 'services', 'eixample', 'harbour', 'motor', 'shared', 'stairway'):
    importlib.import_module(f'midcity_{part}')
