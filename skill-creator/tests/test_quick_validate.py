import pytest
from pathlib import Path

from quick_validate import validate_skill


def make_skill(tmp_path, frontmatter=None, has_skill_md=True):
    skill_dir = tmp_path / "my-skill"
    skill_dir.mkdir()
    if has_skill_md:
        if frontmatter is None:
            frontmatter = "name: my-skill\ndescription: A test skill"
        (skill_dir / "SKILL.md").write_text(f"---\n{frontmatter}\n---\n\n# My Skill\n")
    return skill_dir


class TestValidateSkillValid:
    def test_valid_skill_passes(self, tmp_path):
        skill_dir = make_skill(tmp_path)
        valid, msg = validate_skill(skill_dir)
        assert valid is True

    def test_success_message_mentions_valid(self, tmp_path):
        skill_dir = make_skill(tmp_path)
        _, msg = validate_skill(skill_dir)
        assert "valid" in msg.lower()

    def test_name_with_digits_passes(self, tmp_path):
        skill_dir = make_skill(tmp_path, frontmatter="name: skill-v2\ndescription: A skill")
        valid, _ = validate_skill(skill_dir)
        assert valid is True

    def test_name_with_multiple_hyphens_passes(self, tmp_path):
        skill_dir = make_skill(tmp_path, frontmatter="name: my-cool-skill\ndescription: A skill")
        valid, _ = validate_skill(skill_dir)
        assert valid is True


class TestValidateSkillMissingFile:
    def test_missing_skill_md_fails(self, tmp_path):
        skill_dir = make_skill(tmp_path, has_skill_md=False)
        valid, msg = validate_skill(skill_dir)
        assert valid is False
        assert "SKILL.md" in msg


class TestValidateSkillFrontmatter:
    def test_no_frontmatter_fails(self, tmp_path):
        skill_dir = tmp_path / "my-skill"
        skill_dir.mkdir()
        (skill_dir / "SKILL.md").write_text("# My Skill\nNo frontmatter here.\n")
        valid, _ = validate_skill(skill_dir)
        assert valid is False

    def test_unclosed_frontmatter_fails(self, tmp_path):
        skill_dir = tmp_path / "my-skill"
        skill_dir.mkdir()
        (skill_dir / "SKILL.md").write_text("---\nname: test\n")  # missing closing ---
        valid, _ = validate_skill(skill_dir)
        assert valid is False

    def test_missing_name_fails(self, tmp_path):
        skill_dir = make_skill(tmp_path, frontmatter="description: A skill")
        valid, msg = validate_skill(skill_dir)
        assert valid is False
        assert "name" in msg.lower()

    def test_missing_description_fails(self, tmp_path):
        skill_dir = make_skill(tmp_path, frontmatter="name: my-skill")
        valid, msg = validate_skill(skill_dir)
        assert valid is False
        assert "description" in msg.lower()


class TestValidateSkillNamingConvention:
    def test_uppercase_name_fails(self, tmp_path):
        skill_dir = make_skill(tmp_path, frontmatter="name: MySkill\ndescription: A skill")
        valid, msg = validate_skill(skill_dir)
        assert valid is False
        assert "hyphen-case" in msg or "MySkill" in msg

    def test_name_with_spaces_fails(self, tmp_path):
        skill_dir = make_skill(tmp_path, frontmatter="name: my skill\ndescription: A skill")
        valid, _ = validate_skill(skill_dir)
        assert valid is False

    def test_name_with_underscores_fails(self, tmp_path):
        skill_dir = make_skill(tmp_path, frontmatter="name: my_skill\ndescription: A skill")
        valid, _ = validate_skill(skill_dir)
        assert valid is False

    def test_name_starting_with_hyphen_fails(self, tmp_path):
        skill_dir = make_skill(tmp_path, frontmatter="name: -my-skill\ndescription: A skill")
        valid, _ = validate_skill(skill_dir)
        assert valid is False

    def test_name_ending_with_hyphen_fails(self, tmp_path):
        skill_dir = make_skill(tmp_path, frontmatter="name: my-skill-\ndescription: A skill")
        valid, _ = validate_skill(skill_dir)
        assert valid is False

    def test_name_with_consecutive_hyphens_fails(self, tmp_path):
        skill_dir = make_skill(tmp_path, frontmatter="name: my--skill\ndescription: A skill")
        valid, _ = validate_skill(skill_dir)
        assert valid is False


class TestValidateSkillDescription:
    def test_description_with_angle_brackets_fails(self, tmp_path):
        skill_dir = make_skill(
            tmp_path, frontmatter="name: my-skill\ndescription: A <template> skill"
        )
        valid, msg = validate_skill(skill_dir)
        assert valid is False
        assert "angle" in msg.lower() or "<" in msg

    def test_description_with_only_opening_bracket_fails(self, tmp_path):
        skill_dir = make_skill(
            tmp_path, frontmatter="name: my-skill\ndescription: A <skill"
        )
        valid, _ = validate_skill(skill_dir)
        assert valid is False
