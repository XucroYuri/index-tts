from pathlib import Path

import pytest

from indextts.utils import model_download


def test_existing_checkpoints_default_to_v2_without_reusing_directory_for_v25(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    legacy = tmp_path / "checkpoints"
    legacy.mkdir()
    (legacy / "bpe.model").touch()

    assert model_download.resolve_webui_model(None, None) == ("2", "./checkpoints")
    assert model_download.resolve_webui_model("2.5", None) == ("2.5", "./checkpoints_2.5")


def test_fresh_install_prefers_v25_and_accepts_documented_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert model_download.resolve_webui_model(None, None) == ("2.5", "./checkpoints")

    alternate = tmp_path / "checkpoints_25"
    alternate.mkdir()
    (alternate / "config.yaml").write_text("version: 2.5\n", encoding="utf-8")
    assert model_download.resolve_webui_model(None, None) == ("2.5", "./checkpoints_25")


def test_custom_path_detects_version_and_rejects_mismatch(tmp_path):
    (tmp_path / "multilingual_zh_ja_yue_char_del.tiktoken").touch()
    assert model_download.resolve_webui_model(None, str(tmp_path)) == ("2.5", str(tmp_path))
    with pytest.raises(ValueError, match=r"contains IndexTTS-2\.5 checkpoints"):
        model_download.resolve_webui_model("2", str(tmp_path))


def test_mixed_checkpoints_are_rejected(tmp_path):
    (tmp_path / "codec.pth").touch()
    (tmp_path / "config.yaml").write_text("version: 2.0\n", encoding="utf-8")
    with pytest.raises(ValueError, match="multiple IndexTTS versions"):
        model_download.resolve_webui_model(None, str(tmp_path))


@pytest.mark.parametrize("version, repo", [
    ("1", "IndexTeam/IndexTTS"),
    ("2", "IndexTeam/IndexTTS-2"),
    ("2.5", "IndexTeam/IndexTTS-2.5"),
])
def test_config_download_matches_selected_version(tmp_path, monkeypatch, version, repo):
    calls = []
    monkeypatch.setattr(model_download, "_download_single_file", lambda *args: calls.append(args))
    model_download.ensure_config_available(str(tmp_path), version=version)
    assert calls == [(repo, "config.yaml", str(tmp_path / "config.yaml"))]


def test_v25_cache_uses_bundled_codec_and_leaves_global_cache_setting(tmp_path, monkeypatch):
    monkeypatch.setenv("HF_HUB_CACHE", str(tmp_path / "other-cache"))
    model_dir = tmp_path / "checkpoints_2.5"
    downloaded_files = []

    def download_file(repo, filename, local_path):
        downloaded_files.append(filename)
        Path(local_path).parent.mkdir(parents=True, exist_ok=True)
        Path(local_path).touch()

    monkeypatch.setattr(model_download, "_download_single_file", download_file)
    monkeypatch.setattr(model_download, "snapshot_download", lambda repo_id, local_dir: Path(local_dir).mkdir())
    paths = model_download.ensure_models_available(str(model_dir), version="2.5")

    assert "semantic_codec" not in paths
    assert set(downloaded_files) == {"campplus_cn_common.bin", "config.json", "bigvgan_generator.pt"}
    assert Path(paths["w2v_bert"]).parent == model_dir / "hf_cache"
    assert model_download.os.environ["HF_HUB_CACHE"] == str(tmp_path / "other-cache")
