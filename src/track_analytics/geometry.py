"""Geospatial projection and computational geometry."""

import numpy as np


EARTH_RADIUS_M = 6_371_000


def gps_to_xy(lat, lon, lat0, lon0):
    """Project geographic coordinates onto a local metric plane."""

    delta_lat = np.radians(lat - lat0)
    delta_lon = np.radians(lon - lon0)

    x = (
        EARTH_RADIUS_M
        * delta_lon
        * np.cos(np.radians(lat0))
    )

    y = EARTH_RADIUS_M * delta_lat

    return x, y


def dot_product(u, v):
    """Compute the dot product of two 2D vectors."""

    return u[0] * v[0] + u[1] * v[1]


def cross_product_2d(u, v):
    """Compute the scalar cross product of two 2D vectors."""

    return u[0] * v[1] - u[1] * v[0]


def interpolate_time(time_a, time_b, t):
    """Interpolate time using a relative segment position."""

    return time_a + t * (time_b - time_a)

def segment_intersection(a, b, c, d, eps=1e-9):
    """Return the intersection of two finite 2D segments.

    Returns None when no unique intersection exists.
    Otherwise returns the intersection point and
    relative positions t and u.
    """

    a, b, c, d = [
        np.asarray(point, dtype=float)
        for point in (a, b, c, d)
    ]

    r = b - a
    s = d - c

    denominator = cross_product_2d(r, s)

    if np.isclose(denominator, 0, atol=eps):
        return None

    offset = c - a

    t = cross_product_2d(offset, s) / denominator
    u = cross_product_2d(offset, r) / denominator

    if -eps <= t <= 1 + eps and -eps <= u <= 1 + eps:

        t = float(np.clip(t, 0, 1))
        u = float(np.clip(u, 0, 1))

        return {
            "point": a + t * r,
            "t": t,
            "u": u
        }

    return None

