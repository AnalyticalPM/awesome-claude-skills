import pytest

from validators import validate_dimensions, check_slack_size, get_optimization_suggestions


class TestValidateDimensions:
    def test_128x128_emoji_is_optimal(self, capsys):
        passes, info = validate_dimensions(128, 128, is_emoji=True)
        assert passes is True
        assert info["optimal"] is True
        assert info["acceptable"] is True

    def test_64x64_emoji_is_acceptable_not_optimal(self, capsys):
        passes, info = validate_dimensions(64, 64, is_emoji=True)
        assert passes is True
        assert info["acceptable"] is True
        assert info["optimal"] is False

    def test_nonsquare_emoji_fails(self, capsys):
        passes, _ = validate_dimensions(128, 64, is_emoji=True)
        assert passes is False

    def test_too_small_emoji_fails(self, capsys):
        passes, _ = validate_dimensions(32, 32, is_emoji=True)
        assert passes is False

    def test_emoji_info_contains_expected_fields(self, capsys):
        _, info = validate_dimensions(128, 128, is_emoji=True)
        assert info["width"] == 128
        assert info["height"] == 128
        assert info["is_square"] is True
        assert info["type"] == "emoji"

    def test_nonsquare_emoji_is_not_square(self, capsys):
        _, info = validate_dimensions(100, 200, is_emoji=True)
        assert info["is_square"] is False

    def test_square_message_gif_with_good_size(self, capsys):
        passes, _ = validate_dimensions(400, 400, is_emoji=False)
        assert passes is True

    def test_message_gif_within_2_to_1_aspect_ratio(self, capsys):
        # 400x300 → ratio ≈ 1.33, should pass
        passes, info = validate_dimensions(400, 300, is_emoji=False)
        assert passes is True
        assert info["aspect_ratio"] == pytest.approx(400 / 300)

    def test_message_gif_extreme_aspect_ratio_and_small_fails(self, capsys):
        # 900x100 → 9:1 ratio and min_dim=100 < 320, both conditions fail
        passes, _ = validate_dimensions(900, 100, is_emoji=False)
        assert passes is False

    def test_message_gif_type_in_info(self, capsys):
        _, info = validate_dimensions(400, 400, is_emoji=False)
        assert info["type"] == "message"


class TestCheckSlackSize:
    def test_nonexistent_file_returns_error(self):
        passes, info = check_slack_size("/nonexistent/path/file.gif", is_emoji=True)
        assert passes is False
        assert "error" in info

    def test_emoji_within_64kb_limit(self, tmp_path, capsys):
        gif = tmp_path / "tiny.gif"
        gif.write_bytes(b"x" * 1024)  # 1 KB
        passes, info = check_slack_size(gif, is_emoji=True)
        assert passes is True
        assert info["type"] == "emoji"
        assert info["limit_kb"] == 64

    def test_emoji_over_64kb_limit(self, tmp_path, capsys):
        gif = tmp_path / "big.gif"
        gif.write_bytes(b"x" * 70_000)  # ~68 KB
        passes, _ = check_slack_size(gif, is_emoji=True)
        assert passes is False

    def test_message_gif_within_2mb_limit(self, tmp_path, capsys):
        gif = tmp_path / "medium.gif"
        gif.write_bytes(b"x" * 100_000)  # ~98 KB
        passes, info = check_slack_size(gif, is_emoji=False)
        assert passes is True
        assert info["type"] == "message"
        assert info["limit_kb"] == 2048

    def test_info_contains_size_fields(self, tmp_path, capsys):
        gif = tmp_path / "test.gif"
        gif.write_bytes(b"x" * 2048)
        _, info = check_slack_size(gif, is_emoji=True)
        assert info["size_bytes"] == 2048
        assert "size_kb" in info
        assert "size_mb" in info
        assert "passes" in info


class TestGetOptimizationSuggestions:
    def test_no_suggestions_when_passing(self):
        results = {"passes": True}
        assert get_optimization_suggestions(results) == []

    def test_suggestions_for_oversized_emoji(self):
        results = {
            "passes": False,
            "size": {
                "passes": False,
                "type": "emoji",
                "size_kb": 100.0,
                "limit_kb": 64.0,
            },
            "dimensions": {"passes": True, "optimal": True, "type": "emoji"},
        }
        suggestions = get_optimization_suggestions(results)
        assert len(suggestions) > 0
        assert any("KB" in s for s in suggestions)

    def test_suggestions_for_oversized_message_gif(self):
        results = {
            "passes": False,
            "size": {
                "passes": False,
                "type": "message",
                "size_kb": 3000.0,
                "limit_kb": 2048.0,
            },
            "dimensions": {"passes": True, "type": "message"},
        }
        suggestions = get_optimization_suggestions(results)
        assert len(suggestions) > 0

    def test_no_size_key_returns_empty(self):
        # size_info defaults to {} and size_info.get('passes', True) → True, so no suggestions
        results = {"passes": False, "dimensions": {}}
        assert get_optimization_suggestions(results) == []
