import pytest

from color_palettes import (
    get_palette,
    get_text_color_for_background,
    get_complementary_color,
    lighten_color,
    darken_color,
    blend_colors,
    create_gradient_colors,
    get_impact_color,
    get_emoji_palette,
    VIBRANT,
    PALETTES,
    IMPACT_COLORS,
    EMOJI_PALETTES,
)


class TestGetPalette:
    def test_known_palette_vibrant(self):
        assert get_palette("vibrant") is VIBRANT

    def test_case_insensitive(self):
        assert get_palette("VIBRANT") is VIBRANT
        assert get_palette("Dark") is PALETTES["dark"]

    def test_unknown_name_defaults_to_vibrant(self):
        assert get_palette("nonexistent") is VIBRANT

    def test_all_palettes_have_required_keys(self):
        required = {"primary", "secondary", "accent", "success", "background", "text", "text_light"}
        for name, palette in PALETTES.items():
            missing = required - set(palette.keys())
            assert not missing, f"Palette '{name}' missing keys: {missing}"

    def test_all_palette_colors_are_valid_rgb(self):
        for name, palette in PALETTES.items():
            for key, color in palette.items():
                assert len(color) == 3, f"{name}.{key} is not a 3-tuple"
                for ch in color:
                    assert 0 <= ch <= 255, f"{name}.{key} channel {ch} out of [0, 255]"


class TestGetTextColorForBackground:
    def test_white_background_gives_black_text(self):
        assert get_text_color_for_background((255, 255, 255)) == (0, 0, 0)

    def test_black_background_gives_white_text(self):
        assert get_text_color_for_background((0, 0, 0)) == (255, 255, 255)

    def test_light_gray_gives_black_text(self):
        assert get_text_color_for_background((200, 200, 200)) == (0, 0, 0)

    def test_dark_gray_gives_white_text(self):
        assert get_text_color_for_background((50, 50, 50)) == (255, 255, 255)

    def test_returns_only_black_or_white(self):
        for color in [(128, 0, 0), (0, 128, 0), (0, 0, 128), (200, 100, 50)]:
            result = get_text_color_for_background(color)
            assert result in ((0, 0, 0), (255, 255, 255))


class TestGetComplementaryColor:
    def test_complement_of_red_has_high_green_and_blue(self):
        result = get_complementary_color((255, 0, 0))
        assert result[1] > 200 and result[2] > 200

    def test_double_complement_returns_original(self):
        original = (100, 150, 200)
        comp = get_complementary_color(original)
        double_comp = get_complementary_color(comp)
        for a, b in zip(original, double_comp):
            assert abs(a - b) <= 2  # floating-point rounding tolerance

    def test_output_in_valid_rgb_range(self):
        for color in [(255, 0, 0), (0, 255, 0), (0, 0, 255), (128, 64, 32)]:
            result = get_complementary_color(color)
            assert len(result) == 3
            for ch in result:
                assert 0 <= ch <= 255


class TestLightenColor:
    def test_lightens_dark_color(self):
        original = (100, 100, 100)
        result = lighten_color(original, 0.5)
        assert all(result[i] > original[i] for i in range(3))

    def test_white_stays_white(self):
        assert lighten_color((255, 255, 255), 0.5) == (255, 255, 255)

    def test_full_amount_produces_white(self):
        result = lighten_color((0, 0, 0), 1.0)
        assert result == (255, 255, 255)

    def test_zero_amount_no_change(self):
        original = (100, 150, 200)
        assert lighten_color(original, 0.0) == original

    def test_channels_capped_at_255(self):
        result = lighten_color((200, 220, 240), 1.0)
        for ch in result:
            assert ch == 255


class TestDarkenColor:
    def test_darkens_light_color(self):
        original = (200, 200, 200)
        result = darken_color(original, 0.5)
        assert all(result[i] < original[i] for i in range(3))

    def test_black_stays_black(self):
        assert darken_color((0, 0, 0), 0.5) == (0, 0, 0)

    def test_full_amount_produces_black(self):
        result = darken_color((255, 255, 255), 1.0)
        assert result == (0, 0, 0)

    def test_zero_amount_no_change(self):
        original = (100, 150, 200)
        assert darken_color(original, 0.0) == original

    def test_channels_floored_at_zero(self):
        result = darken_color((10, 20, 30), 1.0)
        for ch in result:
            assert ch == 0


class TestBlendColors:
    def test_ratio_zero_returns_color1(self):
        c1, c2 = (255, 0, 0), (0, 255, 0)
        assert blend_colors(c1, c2, 0.0) == c1

    def test_ratio_one_returns_color2(self):
        c1, c2 = (255, 0, 0), (0, 255, 0)
        assert blend_colors(c1, c2, 1.0) == c2

    def test_midpoint_is_average(self):
        r, g, b = blend_colors((0, 0, 0), (100, 200, 100), 0.5)
        assert r == 50
        assert g == 100
        assert b == 50

    def test_blend_is_not_symmetric(self):
        # ratio=0.25 weights color1 more heavily
        r1, _, _ = blend_colors((0, 0, 0), (100, 0, 0), 0.25)
        r2, _, _ = blend_colors((0, 0, 0), (100, 0, 0), 0.75)
        assert r1 < r2


class TestCreateGradientColors:
    def test_returns_correct_count(self):
        colors = create_gradient_colors((0, 0, 0), (255, 255, 255), 5)
        assert len(colors) == 5

    def test_first_color_matches_start(self):
        start = (10, 20, 30)
        colors = create_gradient_colors(start, (200, 200, 200), 5)
        assert colors[0] == start

    def test_last_color_matches_end(self):
        end = (200, 100, 50)
        colors = create_gradient_colors((10, 10, 10), end, 5)
        assert colors[-1] == end

    def test_single_step_returns_start(self):
        colors = create_gradient_colors((0, 0, 0), (255, 255, 255), 1)
        assert len(colors) == 1
        assert colors[0] == (0, 0, 0)

    def test_two_steps_returns_start_and_end(self):
        start, end = (0, 0, 0), (255, 255, 255)
        colors = create_gradient_colors(start, end, 2)
        assert colors[0] == start
        assert colors[1] == end


class TestGetImpactColor:
    def test_known_effect_types(self):
        assert get_impact_color("flash") == IMPACT_COLORS["flash"]
        assert get_impact_color("fire") == IMPACT_COLORS["fire"]
        assert get_impact_color("magic") == IMPACT_COLORS["magic"]

    def test_unknown_type_defaults_to_flash(self):
        assert get_impact_color("nonexistent") == IMPACT_COLORS["flash"]

    def test_all_impact_colors_are_valid_rgb(self):
        for name, color in IMPACT_COLORS.items():
            assert len(color) == 3, f"{name} is not a 3-tuple"
            for ch in color:
                assert 0 <= ch <= 255


class TestGetEmojiPalette:
    def test_returns_list_of_rgb_tuples(self):
        palette = get_emoji_palette("simple")
        assert isinstance(palette, list)
        assert len(palette) > 0
        for color in palette:
            assert len(color) == 3

    def test_all_channels_in_valid_range(self):
        for name in EMOJI_PALETTES:
            for color in get_emoji_palette(name):
                for ch in color:
                    assert 0 <= ch <= 255

    def test_unknown_defaults_to_simple(self):
        assert get_emoji_palette("nonexistent") == EMOJI_PALETTES["simple"]
