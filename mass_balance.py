"""
Mass Balance Calculator
=======================

Solves steady-state, non-reacting mass balance problems for simple
process units. Every stream has two components (for example ethanol
and water). A stream is described by:

    flow : total mass flow in kg/h (must be positive)
    x    : mass fraction of the FIRST component, between 0 and 1
           (the second component's fraction is simply 1 - x)

The two rules used everywhere:
    1. Total mass in  = total mass out
    2. Mass of each component in = mass of that component out
"""


# ----------------------------------------------------------------------
# Unit operations: one function per unit
# ----------------------------------------------------------------------

def mixer(f1, x1, f2, x2):
    """
    Two streams in, one stream out.

    Total balance:      f3 = f1 + f2
    Component balance:  f3 * x3 = f1 * x1 + f2 * x2

    Returns (f3, x3): the mixed flow and its composition.
    """
    f3 = f1 + f2
    x3 = (f1 * x1 + f2 * x2) / f3
    return f3, x3


def evaporator(feed, x_feed, x_product):
    """
    Pure water leaves as vapour, so the dissolved solid (for example
    salt) all stays in the product.

    Here x is the fraction of the SOLID (salt, sugar, ...).

        Solid balance:  feed * x_feed = product * x_product
        Total balance:  feed = product + water_removed

    Returns (product_flow, water_removed).
    """
    product = feed * x_feed / x_product
    water_removed = feed - product
    return product, water_removed
