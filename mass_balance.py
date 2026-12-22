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

import numpy as np


# ----------------------------------------------------------------------
# Input checks
# Each check raises a ValueError with a clear message if something is
# wrong. The menu catches these errors and prints the message.
# ----------------------------------------------------------------------

def check_flow(name, flow):
    """A flow (or amount) must be a positive number."""
    if flow <= 0:
        raise ValueError(f"{name} must be positive, but you entered {flow}.")


def check_fraction(name, x):
    """A mass fraction must be between 0 and 1."""
    if x < 0 or x > 1:
        raise ValueError(
            f"{name} must be a mass fraction between 0 and 1, but you entered {x}. "
            f"(Tip: 40% is written as 0.40.)"
        )


def check_between(name, x, low_name, a, high_name, b):
    """x must lie strictly between a and b (in either order)."""
    low, high = min(a, b), max(a, b)
    if not (low < x < high):
        raise ValueError(
            f"{name} ({x}) must lie between {low_name} ({a}) and {high_name} ({b}). "
            f"You can't make a mixture outside the range of what you mix."
        )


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
    check_flow("Stream 1 flow", f1)
    check_flow("Stream 2 flow", f2)
    check_fraction("Stream 1 fraction", x1)
    check_fraction("Stream 2 fraction", x2)

    f3 = f1 + f2
    x3 = (f1 * x1 + f2 * x2) / f3
    return f3, x3


def separator(feed, x_feed, x_top, x_bottom):
    """
    One feed in, two products out (for example a distillation column).
    The product compositions are known; the product flows are unknown.

    Unknowns: T (top flow) and B (bottom flow)

        Total balance:      1 * T     + 1 * B        = feed
        Component balance:  x_top * T + x_bottom * B = feed * x_feed

    Written as a matrix equation  A @ [T, B] = b  and solved with
    numpy.linalg.solve.

    Returns (top_flow, bottom_flow).
    """
    check_flow("Feed flow", feed)
    check_fraction("Feed fraction", x_feed)
    check_fraction("Top product fraction", x_top)
    check_fraction("Bottom product fraction", x_bottom)
    check_between("Feed fraction", x_feed,
                  "top fraction", x_top, "bottom fraction", x_bottom)

    A = np.array([[1.0,   1.0],
                  [x_top, x_bottom]])
    b = np.array([feed,
                  feed * x_feed])

    top, bottom = np.linalg.solve(A, b)
    return top, bottom


def evaporator(feed, x_feed, x_product):
    """
    Pure water leaves as vapour, so the dissolved solid (for example
    salt) all stays in the product.

    Here x is the fraction of the SOLID (salt, sugar, ...).

        Solid balance:  feed * x_feed = product * x_product
        Total balance:  feed = product + water_removed

    Returns (product_flow, water_removed).
    """
    check_flow("Feed flow", feed)
    check_fraction("Feed solid fraction", x_feed)
    check_fraction("Target product fraction", x_product)
    if x_feed <= 0:
        raise ValueError("Feed solid fraction must be above 0, or there is nothing to concentrate.")
    if x_product <= x_feed:
        raise ValueError(
            f"Target product fraction ({x_product}) must be higher than the feed "
            f"fraction ({x_feed}). Removing water can only concentrate the solution."
        )

    product = feed * x_feed / x_product
    water_removed = feed - product
    return product, water_removed


def blend(target_amount, x_target, x_a, x_b):
    """
    Mix two stock solutions (A and B) to make a target amount at a
    target composition. How much of each stock do you need?

    Unknowns: m_a and m_b

        Total balance:      1 * m_a   + 1 * m_b   = target_amount
        Component balance:  x_a * m_a + x_b * m_b = target_amount * x_target

    Solved with numpy.linalg.solve.

    Returns (m_a, m_b).
    """
    check_flow("Target amount", target_amount)
    check_fraction("Target fraction", x_target)
    check_fraction("Stock A fraction", x_a)
    check_fraction("Stock B fraction", x_b)
    check_between("Target fraction", x_target,
                  "stock A fraction", x_a, "stock B fraction", x_b)

    A = np.array([[1.0, 1.0],
                  [x_a, x_b]])
    b = np.array([target_amount,
                  target_amount * x_target])

    m_a, m_b = np.linalg.solve(A, b)
    return m_a, m_b
