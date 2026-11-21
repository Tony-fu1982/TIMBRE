"""歌词拼音路由：中文（含繁体）歌词 → 纯拼音。只读无状态：不落库、不出文件。
一次返回三种样式（带调/数字/无声调），前端本地切换；非汉字（英文/数字/标点/LRC 标签）原样保留。"""
from __future__ import annotations

import re

from fastapi import APIRouter
from opencc import OpenCC
from pydantic import BaseModel
from pypinyin import Style, lazy_pinyin

from ..errors import AppError

router = APIRouter(prefix="/api/pinyin", tags=["pinyin"])

MAX_CHARS = 20_000
# 〇 + 基本区 + 扩展 A/B…E + 兼容区；范围外字符按非汉字原样保留
_CJK = r"\u3007\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U0002ebef"
_SEG = re.compile(rf"[{_CJK}]+|[A-Za-z0-9]+")
_HAN = re.compile(rf"[{_CJK}]+").fullmatch
_CC = OpenCC("t2s")  # ponytail: 繁体先转简再注音；pypinyin 词库以简体为准
_STYLES = {"tone": Style.TONE, "tone3": Style.TONE3, "plain": Style.NORMAL}


def _convert(text: str, style: Style) -> str:
    out: list[str] = []
    pos, first = 0, True
    for m in _SEG.finditer(text):
        gap, seg = text[pos:m.start()], m.group()
        pos = m.end()
        out.append(gap)
        if _HAN(seg):
            # neutral_tone_with_five 只改变 tone3（de→de5），对 tone/plain 无影响
            seg = " ".join(lazy_pinyin(_CC.convert(seg), style=style, neutral_tone_with_five=True))
        out.append(seg if first or gap else " " + seg)  # 原文无空格时补一个，防 nǐhello 粘连
        first = False
    out.append(text[pos:])
    return "".join(out)


class PinyinIn(BaseModel):
    text: str


class PinyinResult(BaseModel):
    tone: str
    tone3: str
    plain: str


@router.post("")
def convert(body: PinyinIn) -> PinyinResult:
    text = (body.text or "").replace("\r\n", "\n")
    if not text.strip():
        raise AppError("INVALID_INPUT", "请先粘贴歌词文本。")
    if len(text) > MAX_CHARS:
        raise AppError("INVALID_INPUT", f"文本超过 {MAX_CHARS} 字上限，请分批转换。")
    return PinyinResult(**{k: _convert(text, st) for k, st in _STYLES.items()})
