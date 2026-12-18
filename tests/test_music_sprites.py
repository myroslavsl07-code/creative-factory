"""Project music under the voice and baked sprites: offline."""
import numpy as np
import yaml
from PIL import Image

from factory import loudness, sfx, splice, sprites


def test_music_bed_sits_under_the_voice_and_fades(tmp_path):
    sr = splice.SR
    tone = (0.5 * np.sin(2 * np.pi * 220 * np.arange(sr * 3) / sr)).astype(np.float32)
    f = tmp_path / "m.wav"
    splice.write_wav(f, tone)
    x = sfx.music_bed({"file": f, "under": 18.0}, -20.0, sr * 10)
    assert len(x) == sr * 10 and abs(x[0]) < 1e-4 and abs(x[-1]) < 1e-3          # looped to 10 s, faded
    db = loudness.active_db(x[sr * 4:sr * 6], sr)
    assert abs(db - (-38.0)) < 1.5


def test_music_of_reads_the_project_and_keeps_the_floor(tmp_path):
    (tmp_path / "project.yaml").write_text(yaml.safe_dump({"name": "x", "music": {"file": "m.wav", "under_voice_db": 3}}), encoding="utf-8")
    splice.write_wav(tmp_path / "m.wav", np.zeros(100, np.float32))
    m = sfx.music_of(tmp_path)
    assert m["file"] == tmp_path / "m.wav" and m["under"] == sfx.MUSIC_MIN_UNDER_DB   # never closer than the floor
    (tmp_path / "project.yaml").write_text(yaml.safe_dump({"name": "x"}), encoding="utf-8")
    assert sfx.music_of(tmp_path) is None


def test_sprites_bake_layers_into_one_script(tmp_path):
    for n, c in (("skin.png", (200, 150, 120, 255)), ("shirt.png", (255, 255, 255, 255)), ("tree.png", (0, 90, 0, 255))):
        im = Image.new("RGBA", (160, 64), (0, 0, 0, 0))
        im.putpixel((10, 10), c)
        im.save(tmp_path / n)
    (tmp_path / "sprites.yaml").write_text(yaml.safe_dump({
        "sheet": {"cell": [80, 64], "rows": {"idle": [0, 2]}},
        "characters": {"hero": ["skin.png", "shirt.png"]}, "images": {"tree": "tree.png"}}), encoding="utf-8")
    js = sprites.bake(tmp_path).read_text(encoding="utf-8")
    assert 'id="spr-hero"' in js and 'id="spr-tree"' in js and '"hero": {"w": 160, "h": 64}' in js
    assert "function actor(" in js and '"cell": [80, 64]' in js
