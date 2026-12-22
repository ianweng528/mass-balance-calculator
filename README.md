# Mass Balance Calculator

A Python tool that solves steady-state material balance problems (total mass in = total mass out) for simple process units.

Work in progress. So far: mixer, evaporator, separator and blending, with input checks. The separator and blending problems are solved as systems of linear equations with `numpy.linalg.solve`.
