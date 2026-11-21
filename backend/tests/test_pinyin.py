"""歌词拼音：三样式、非汉字保留、繁体转简、生僻字、上限。数据库隔离到 tmp，不碰真实 data/app.db。"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(isolate_env, monkeypatch):
    from app.db import Database
    monkeypatch.setattr("app.main.Database", lambda: Database(isolate_env / "data" / "grow.db"))
    with TestClient(app) as c:
        yield c


def test_styles_and_punctuation(client):
    r = client.post("/api/pinyin", json={"text": "[00:12.34]hello 我恨明月不照我，快乐。\n\n第二行"})
    assert r.status_code == 200
    d = r.json()
    assert d["tone"].startswith("[00:12.34]hello wǒ hèn míng yuè bù zhào wǒ")
    assert "kuài lè" in d["tone"] and "，" in d["tone"]
    assert d["tone3"].count("\n") == 2  # 空行原样保留
    assert "kuai4 le4" in d["tone3"]
    assert d["plain"].startswith("[00:12.34]hello wo hen ming yue bu zhao wo")
    assert "dì èr xíng" in d["tone"]  # 默认读音；「行」此处读 háng 属库的多音字误差（已接受）


def test_traditional_neutral_and_rare_han(client):
    r = client.post("/api/pinyin", json={"text": "歡樂 我的 〇 \U00020037"})
    d = r.json()
    assert d["tone"] == "huān lè wǒ de líng jī"
    assert d["tone3"] == "huan1 le4 wo3 de5 ling2 ji1"


def test_rejects_empty_and_too_long(client):
    assert client.post("/api/pinyin", json={"text": "   "}).status_code == 400
    r = client.post("/api/pinyin", json={"text": "字" * 20_001})
    assert r.status_code == 400
    assert r.json()["detail"]["code"] == "INVALID_INPUT"
