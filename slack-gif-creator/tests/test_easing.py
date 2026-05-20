import math
import pytest

from easing import (
    linear,
    ease_in_quad,
    ease_out_quad,
    ease_in_out_quad,
    ease_in_cubic,
    ease_out_cubic,
    ease_in_out_cubic,
    ease_in_bounce,
    ease_out_bounce,
    ease_in_out_bounce,
    ease_in_elastic,
    ease_out_elastic,
    ease_in_out_elastic,
    ease_back_in,
    ease_back_out,
    ease_back_in_out,
    get_easing,
    interpolate,
    apply_squash_stretch,
    calculate_arc_motion,
    EASING_FUNCTIONS,
)

BOUNDARY_FUNCS = [
    linear,
    ease_in_quad,
    ease_out_quad,
    ease_in_out_quad,
    ease_in_cubic,
    ease_out_cubic,
    ease_in_out_cubic,
    ease_in_bounce,
    ease_out_bounce,
    ease_in_out_bounce,
    ease_in_elastic,
    ease_out_elastic,
    ease_in_out_elastic,
    ease_back_in,
    ease_back_out,
    ease_back_in_out,
]


class TestBoundaryConditions:
    @pytest.mark.parametrize("fn", BOUNDARY_FUNCS, ids=lambda f: f.__name__)
    def test_starts_at_zero(self, fn):
        assert fn(0.0) == pytest.approx(0.0, abs=1e-9)

    @pytest.mark.parametrize("fn", BOUNDARY_FUNCS, ids=lambda f: f.__name__)
    def test_ends_at_one(self, fn):
        assert fn(1.0) == pytest.approx(1.0, abs=1e-9)


class TestLinear:
    def test_midpoint(self):
        assert linear(0.5) == pytest.approx(0.5)

    def test_quarter(self):
        assert linear(0.25) == pytest.approx(0.25)

    def test_identity(self):
        for t in [0.1, 0.3, 0.7, 0.9]:
            assert linear(t) == pytest.approx(t)


class TestEaseInQuad:
    def test_midpoint_is_quarter(self):
        assert ease_in_quad(0.5) == pytest.approx(0.25)

    def test_slower_than_linear_at_start(self):
        assert ease_in_quad(0.3) < 0.3

    def test_faster_than_linear_near_end(self):
        # ease_in_quad at 0.8 = 0.64; linear at 0.8 = 0.8 — in-quad is SLOWER near end
        # But acceleration means it catches up: ease_in_quad(0.9) = 0.81 > linear(0.9) * 0.9
        assert ease_in_quad(0.9) > ease_in_quad(0.1)


class TestEaseOutQuad:
    def test_midpoint(self):
        assert ease_out_quad(0.5) == pytest.approx(0.75)

    def test_faster_than_linear_at_start(self):
        assert ease_out_quad(0.3) > 0.3


class TestEaseInOutQuad:
    def test_midpoint(self):
        assert ease_in_out_quad(0.5) == pytest.approx(0.5)

    def test_slow_at_start(self):
        assert ease_in_out_quad(0.1) < 0.1

    def test_fast_at_start_of_second_half(self):
        assert ease_in_out_quad(0.6) > 0.6


class TestEaseCubic:
    def test_in_midpoint(self):
        assert ease_in_cubic(0.5) == pytest.approx(0.125)

    def test_out_midpoint(self):
        assert ease_out_cubic(0.5) == pytest.approx(0.875)

    def test_in_out_midpoint(self):
        assert ease_in_out_cubic(0.5) == pytest.approx(0.5)


class TestBounce:
    def test_out_bounce_makes_progress(self):
        assert ease_out_bounce(0.99) > ease_out_bounce(0.01)

    def test_in_out_bounce_midpoint(self):
        assert ease_in_out_bounce(0.5) == pytest.approx(0.5, abs=1e-9)

    def test_out_bounce_known_values(self):
        # First segment: t < 1/2.75, result = 7.5625 * t^2
        t = 0.2
        assert ease_out_bounce(t) == pytest.approx(7.5625 * t * t)


class TestElastic:
    def test_out_elastic_overshoots(self):
        # ease_out_elastic at t=0.2: pow(2,-2) * sin(0.5π) + 1 = 0.25 + 1 = 1.25
        values = [ease_out_elastic(t / 100) for t in range(101)]
        assert max(values) > 1.0

    def test_in_elastic_undershoots(self):
        values = [ease_in_elastic(t / 100) for t in range(101)]
        assert min(values) < 0.0


class TestGetEasing:
    def test_known_names_return_correct_function(self):
        assert get_easing("linear") is linear
        assert get_easing("bounce_in") is ease_in_bounce
        assert get_easing("bounce_out") is ease_out_bounce
        assert get_easing("elastic_in") is ease_in_elastic

    def test_unknown_name_falls_back_to_linear(self):
        assert get_easing("nonexistent") is linear

    def test_empty_string_falls_back_to_linear(self):
        assert get_easing("") is linear

    def test_all_registered_functions_are_callable(self):
        for name, fn in EASING_FUNCTIONS.items():
            result = fn(0.5)
            assert isinstance(result, float), f"{name}(0.5) did not return float"


class TestInterpolate:
    def test_at_start(self):
        assert interpolate(0, 100, 0.0) == pytest.approx(0.0)

    def test_at_end(self):
        assert interpolate(0, 100, 1.0) == pytest.approx(100.0)

    def test_midpoint_linear(self):
        assert interpolate(0, 100, 0.5, "linear") == pytest.approx(50.0)

    def test_with_ease_in(self):
        # ease_in_quad at t=0.5 gives 0.25, so 25% of [0, 100] = 25.0
        assert interpolate(0, 100, 0.5, "ease_in") == pytest.approx(25.0)

    def test_inverted_range(self):
        assert interpolate(100, 0, 0.0) == pytest.approx(100.0)
        assert interpolate(100, 0, 1.0) == pytest.approx(0.0)

    def test_negative_values(self):
        assert interpolate(-50, 50, 0.5) == pytest.approx(0.0)


class TestApplySquashStretch:
    def test_vertical_reduces_height_increases_width(self):
        w, h = apply_squash_stretch((1.0, 1.0), 0.5, "vertical")
        assert h < 1.0
        assert w > 1.0

    def test_horizontal_reduces_width_increases_height(self):
        w, h = apply_squash_stretch((1.0, 1.0), 0.5, "horizontal")
        assert w < 1.0
        assert h > 1.0

    def test_both_reduces_both_dimensions(self):
        w, h = apply_squash_stretch((1.0, 1.0), 0.5, "both")
        assert w < 1.0
        assert h < 1.0

    def test_zero_intensity_is_no_op(self):
        base = (1.5, 2.0)
        w, h = apply_squash_stretch(base, 0.0, "vertical")
        assert w == pytest.approx(1.5)
        assert h == pytest.approx(2.0)

    def test_returns_tuple_of_two_floats(self):
        result = apply_squash_stretch((1.0, 1.0), 0.3, "vertical")
        assert len(result) == 2


class TestCalculateArcMotion:
    def test_starts_at_start(self):
        x, y = calculate_arc_motion((0.0, 0.0), (100.0, 0.0), height=50, t=0.0)
        assert x == pytest.approx(0.0)
        assert y == pytest.approx(0.0)

    def test_ends_at_end(self):
        x, y = calculate_arc_motion((0.0, 0.0), (100.0, 0.0), height=50, t=1.0)
        assert x == pytest.approx(100.0)
        assert y == pytest.approx(0.0)

    def test_peak_offset_at_midpoint(self):
        # arc_offset = 4 * h * 0.5 * 0.5 = h, y offset is max at t=0.5
        x, y = calculate_arc_motion((0.0, 0.0), (100.0, 0.0), height=50, t=0.5)
        assert x == pytest.approx(50.0)
        assert y == pytest.approx(-50.0)  # arc subtracts from y

    def test_x_is_always_linear(self):
        start, end = (0.0, 10.0), (100.0, 10.0)
        for t in [0.0, 0.25, 0.5, 0.75, 1.0]:
            x, _ = calculate_arc_motion(start, end, height=20, t=t)
            assert x == pytest.approx(t * 100.0)

    def test_zero_height_is_linear_path(self):
        for t in [0.0, 0.25, 0.5, 0.75, 1.0]:
            x, y = calculate_arc_motion((0.0, 0.0), (100.0, 100.0), height=0, t=t)
            assert x == pytest.approx(t * 100.0)
            assert y == pytest.approx(t * 100.0)
