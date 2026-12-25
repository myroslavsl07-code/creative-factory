"""One line to the graphics card (factory/gpu_queue.py): real files and a real second process, no card needed."""
import json
import sys
import threading
import time

from factory import gpu_queue as q

SERVER = """
import sys, json, os, time
sys.path.insert(0, {root!r})
from factory import gpu_queue as q
def work(jobs):
    with open({log!r}, "a") as f: f.write(json.dumps([os.getpid(), jobs]) + "\\n")
    if any(j.endswith("broken.json") for j in jobs): raise SystemExit("no voice")
    return ["voiced " + j for j in jobs]
q.serve(work, lambda: None, idle_min={idle}, poll=0.02)
"""


def _server(tmp_path, monkeypatch, idle=0.03):
    monkeypatch.setenv("VC_GPU_QUEUE", str(tmp_path / "queue"))
    log = tmp_path / "log.txt"
    return [sys.executable, "-c", SERVER.format(root=str(q.ROOT), log=str(log), idle=idle)], log


def _wait_end():
    t = time.monotonic()
    while q.Lock("server").busy() and time.monotonic() - t < 15:
        time.sleep(0.05)
    assert not q.Lock("server").busy()


def test_all_the_episodes_go_through_one_process(tmp_path, monkeypatch):
    cmd, log = _server(tmp_path, monkeypatch)
    tickets = [q.submit(tmp_path / f"ep{i}.json") for i in range(3)]
    got = {}

    def ask(ts):
        got.update({t: r for t, r in q.results(ts, cmd, poll=0.02)})
    pool = [threading.Thread(target=ask, args=(ts,)) for ts in (tickets[:2], tickets[2:])]
    for t in pool:
        t.start()
    for t in pool:
        t.join(30)
    assert [got[t]["ok"] for t in tickets] == [True] * 3 and "ep2.json" in got[tickets[2]]["log"]
    rows = [json.loads(x) for x in log.read_text().splitlines()]
    assert len({pid for pid, _ in rows}) == 1 and sum(len(j) for _, j in rows) == 3
    _wait_end()                                              # without work it leaves and gives the memory back
    assert not list((tmp_path / "queue").glob("*.ticket"))


def test_a_broken_episode_does_not_stop_its_neighbour(tmp_path, monkeypatch):
    cmd, _ = _server(tmp_path, monkeypatch)
    a, b = q.submit(tmp_path / "ep1.json"), q.submit(tmp_path / "broken.json")
    got = dict(q.results([a, b], cmd, poll=0.02))
    assert got[a]["ok"] and not got[b]["ok"] and "no voice" in got[b]["log"]
    _wait_end()


def test_a_server_that_cannot_start_is_said_in_words(tmp_path, monkeypatch):
    monkeypatch.setenv("VC_GPU_QUEUE", str(tmp_path))
    (t, res), = q.results([q.submit(tmp_path / "ep.json")], [sys.executable, "-c", "1"], poll=0.02, grace=0.2, starts=2)
    assert not res["ok"] and "server.log" in res["log"] and not t.exists()


def test_the_card_is_for_one_at_a_time(tmp_path, monkeypatch):
    monkeypatch.setenv("VC_GPU_QUEUE", str(tmp_path))
    with q.card():
        assert q.Lock("card").busy()
    assert not q.Lock("card").busy()
