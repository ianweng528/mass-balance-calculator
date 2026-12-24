"""Mass balance calculator for steady-state, non-reacting binary mixtures.
All compositions are mass fractions (0 to 1).
Run: python mass_balance.py
"""
import math
import numpy as np
import matplotlib.pyplot as plt


def check_amount(value):
    if not math.isfinite(value) or value <= 0:
        raise ValueError('Mass or flow must be positive and finite.')


def check_fraction(value):
    if not 0 <= value <= 1:
        raise ValueError('Mass fractions must be between 0 and 1.')


def mixer(f1, x1, f2, x2):
    check_amount(f1)
    check_amount(f2)
    check_fraction(x1)
    check_fraction(x2)
    total = f1 + f2
    fraction = (f1 * x1 + f2 * x2) / total
    return total, fraction


def separator(feed, x_feed, x_top, x_bottom):
    check_amount(feed)
    check_fraction(x_feed)
    check_fraction(x_top)
    check_fraction(x_bottom)
    if not min(x_top, x_bottom) < x_feed < max(x_top, x_bottom):
        raise ValueError('Feed fraction must be between the product fractions.')
    A = np.array([[1, 1],
                  [x_top, x_bottom]])
    b = np.array([feed, feed * x_feed])
    top, bottom = np.linalg.solve(A, b)
    return top, bottom


def blend(total, x_target, x_a, x_b):
    check_amount(total)
    check_fraction(x_target)
    check_fraction(x_a)
    check_fraction(x_b)
    if not min(x_a, x_b) < x_target < max(x_a, x_b):
        raise ValueError('Target fraction must be between the two stock fractions.')
    A = np.array([[1, 1],
                  [x_a, x_b]])
    b = np.array([total, total * x_target])
    amount_a, amount_b = np.linalg.solve(A, b)
    return amount_a, amount_b


def evaporator(feed, x_feed, x_product):
    check_amount(feed)
    check_fraction(x_feed)
    check_fraction(x_product)
    if not 0 < x_feed < x_product:
        raise ValueError('Product fraction must be greater than a positive feed fraction.')
    product = feed * x_feed / x_product
    return product, feed - product


def number(prompt, fraction=False):
    value = float(input(prompt))
    if not math.isfinite(value):
        raise ValueError('Enter a finite number.')
    if fraction and not 0 <= value <= 1:
        raise ValueError('Mass fractions must be between 0 and 1.')
    if not fraction and value <= 0:
        raise ValueError('Mass or flow must be positive.')
    return value


def read_stream(name, unit='kg/h'):
    flow = number(f'{name} amount ({unit}): ')
    x = number(f'{name} component 1 fraction: ', True)
    return flow, x


def show_results(inlets, outlets, unit):
    # Each stream contains its name, total amount and component 1 fraction.
    print(f'\n{"Stream":<22}{unit:>12}{"Fraction 1":>14}{"Fraction 2":>14}')
    for name, flow, x in inlets + outlets:
        print(f'{name:<22}{flow:>12.2f}{x:>14.3f}{1-x:>14.3f}')

    total_in = sum(s[1] for s in inlets)
    total_out = sum(s[1] for s in outlets)
    component_in = sum(s[1] * s[2] for s in inlets)
    component_out = sum(s[1] * s[2] for s in outlets)
    print(f'Total mass: {total_in:.2f} in, {total_out:.2f} out')
    print(f'Component 1: {component_in:.2f} in, {component_out:.2f} out')
    if math.isclose(total_in, total_out) and math.isclose(component_in, component_out, abs_tol=1e-8):
        print('Mass balance satisfied.')
    else:
        print('Mass balance not satisfied.')


def plot_streams(streams, unit):
    names = [s[0] for s in streams]
    component1 = [s[1] * s[2] for s in streams]
    component2 = [s[1] * (1 - s[2]) for s in streams]
    plt.figure(figsize=(9, 4))
    plt.bar(names, component1, label='Component 1')
    plt.bar(names, component2, bottom=component1, label='Component 2')
    plt.ylabel(unit)
    plt.title('Mass balance by stream')
    plt.legend()
    plt.tight_layout()
    plt.savefig('mass_balance_chart.png', dpi=150)
    plt.show()
    plt.close()


def main():
    while True:
        print('\n1. Mixer\n2. Separator\n3. Evaporator\n4. Blending\n5. Mixer and separator\nq. Quit')
        choice = input('Choose a process: ').strip().lower()
        if choice == 'q':
            break
        unit = 'kg/h'
        try:
            if choice in ('1', '5'):
                f1, x1 = read_stream('Stream 1')
                f2, x2 = read_stream('Stream 2')
                total, x = mixer(f1, x1, f2, x2)
                inlets = [('Stream 1', f1, x1), ('Stream 2', f2, x2)]
                outlets = [('Mixed stream', total, x)]
                if choice == '5':
                    show_results(inlets, outlets, unit)
                    xt = number('Top fraction: ', True)
                    xb = number('Bottom fraction: ', True)
                    top, bottom = separator(total, x, xt, xb)
                    products = [('Top', top, xt), ('Bottom', bottom, xb)]
                    show_results(outlets, products, unit)
                    outlets = products
            elif choice == '2':
                feed, x = read_stream('Feed')
                xt = number('Top fraction: ', True)
                xb = number('Bottom fraction: ', True)
                top, bottom = separator(feed, x, xt, xb)
                inlets = [('Feed', feed, x)]
                outlets = [('Top', top, xt), ('Bottom', bottom, xb)]
            elif choice == '3':
                feed, x = read_stream('Feed')
                xp = number('Target product fraction: ', True)
                product, solvent = evaporator(feed, x, xp)
                inlets = [('Feed', feed, x)]
                outlets = [('Product', product, xp), ('Solvent removed', solvent, 0)]
            elif choice == '4':
                unit = 'kg'
                total, x = read_stream('Target blend', unit)
                xa = number('Stock A fraction: ', True)
                xb = number('Stock B fraction: ', True)
                a, b = blend(total, x, xa, xb)
                inlets = [('Stock A', a, xa), ('Stock B', b, xb)]
                outlets = [('Blend', total, x)]
            else:
                print('Invalid choice.')
                continue
            show_results(inlets, outlets, unit)
            if input('Show chart? (y/n): ').lower() == 'y':
                plot_streams(inlets + outlets, unit)
        except ValueError as error:
            print('Invalid input:', error)


def run_tests():
    # Mixer calculation
    a, b = mixer(100, 0.2, 200, 0.5)
    if abs(a - 300) < 0.05 and abs(b - 0.4) < 0.05:
        print("Mixer: PASS")
    else:
        print("Mixer: FAIL")

    # Evaporator calculation
    a, b = evaporator(1000, 0.1, 0.25)
    if abs(a - 400) < 0.05 and abs(b - 600) < 0.05:
        print("Evaporator: PASS")
    else:
        print("Evaporator: FAIL")

    # Blend calculation
    a, b = blend(500, 0.4, 0.3, 0.7)
    if abs(a - 375) < 0.05 and abs(b - 125) < 0.05:
        print("Blend: PASS")
    else:
        print("Blend: FAIL")

    # Separator calculation
    a, b = separator(100, 0.4, 0.95, 0.05)
    if abs(a - 38.9) < 0.05 and abs(b - 61.1) < 0.05:
        print("Separator: PASS")
    else:
        print("Separator: FAIL")

    try:
        mixer(-100, 0.2, 200, 0.5)
        print("Negative mixer amount: FAIL")
    except ValueError:
        print("Negative mixer amount: PASS")

    try:
        mixer(100, 20, 200, 0.5)
        print("Invalid mixer fraction: FAIL")
    except ValueError:
        print("Invalid mixer fraction: PASS")

    try:
        evaporator(1000, 0.1, 1.5)
        print("Invalid evaporator fraction: FAIL")
    except ValueError:
        print("Invalid evaporator fraction: PASS")

    try:
        blend(500, 0.8, 0.3, 0.7)
        print("Invalid blend target: FAIL")
    except ValueError:
        print("Invalid blend target: PASS")


if __name__ == '__main__':
    choice = input('Run calculator (1) or tests (2)? ').strip()
    if choice == '2':
        run_tests()
    else:
        main()
