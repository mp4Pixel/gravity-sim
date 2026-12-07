import numpy as np

G = 6.674e-11


def gravitational_force(a, b):
    """Force vector on body a caused by body b."""
    r_vec = b.position - a.position
    r = np.linalg.norm(r_vec)
    if r == 0:
        return np.zeros(2)
    return G * a.mass * b.mass / r**2 * (r_vec / r)