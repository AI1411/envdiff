import os
import subprocess as sp
import tempfile
from pathlib import Path

exe = Path(__file__).resolve().with_name("envdiff")


def run(*args, code=0, **opts):
    p = sp.run([exe, *args], capture_output=True, text=True, timeout=10, **opts)
    assert p.returncode == code, (p.returncode, p.stdout, p.stderr)
    return p.stdout + p.stderr


with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    a = Path("a")
    b = Path("b")
    a.write_bytes(b'export A="x # y=z" # note\r\nB=\r\nC=SECRET\n')
    b.write_text("A='x # y=z'\nD=$(touch bad)\n")
    s = run("a", "b", code=1)
    assert "SECRET" not in s and "A set set same" in s and "B empty missing" in s
    assert not Path("bad").exists()
    run("generate-example", "a")
    assert Path(".env.example").read_text() == "A=\nB=\nC=\n"
    run("generate-example", "a", code=2)
    assert "B empty" in run("check", "a", code=1)
    b.write_text("A=1\nB=1\nC=1\nD=1")
    run("check", "b")
    for line in ["A=SECRET\nA=SECRET", 'A="SECRET']:
        a.write_text(line)
        assert "SECRET" not in run("a", "b", code=2)
    assert "SECRET" not in run("a", "b", code=2)
    a.write_text("A=token")
    run("generate-example", "a", "--output", "a", code=2)
    assert a.read_text() == "A=token"
    run("check", "a", "--example", "absent", code=2)
    run("a", "a")
    schema = Path("types.json")
    schema.write_text('{"URL":"url","N":"integer","OK":"boolean"}')
    a.write_text("URL=https://test.example\nN=-2\nOK=true")
    run("validate", "a", "--schema", schema)
    a.write_text("URL=https://user:SECRET@example.org:bad\nN=5.1")
    assert run("validate", "a", "--schema", schema, code=1).splitlines() == [
        "N integer",
        "OK boolean",
        "URL url",
    ]
    schema.write_text('{"N":"decimal"}')
    run("validate", "a", "--schema", schema, code=2)
print("CLI checks passed")
