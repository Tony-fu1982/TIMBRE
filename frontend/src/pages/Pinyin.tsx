/** 歌词拼音：粘贴中文歌词 → 纯拼音。三样式后端一次算好，前端本地切换；不存历史、不落库。 */
import { useState } from "react";
import { api } from "../api";
import { Button, CopyButton, Field, Panel } from "../components";
import { useStore } from "../store";
import type { PinyinResult, PinyinStyle } from "../types";

const STYLES: { id: PinyinStyle; label: string }[] = [
  { id: "tone", label: "带声调" },
  { id: "tone3", label: "数字声调" },
  { id: "plain", label: "无声调" },
];

export function PinyinPage() {
  const { errText } = useStore();
  const [text, setText] = useState("");
  const [out, setOut] = useState<PinyinResult | null>(null);
  const [style, setStyle] = useState<PinyinStyle>("tone");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");

  const run = async () => {
    setErr("");
    setBusy(true);
    try {
      setOut(await api.pinyin(text));  // 空/超限由后端统一校验与文案
    } catch (e) {
      setOut(null);  // 失败不留上一次结果，避免误复制
      setErr(errText(e));
    } finally { setBusy(false); }
  };

  const current = out?.[style] ?? "";

  return (
    <>
      <h1 className="page-title" style={{ marginBottom: "var(--sp-4)" }}>拼音转换</h1>
      <div className="two-col">
        <Panel title="歌词输入">
          <div className="stack">
            <Field label="中文歌词" hint="不限格式：纯歌词或 LRC 均可；英文、数字、标点、时间标签原样保留。">
              <textarea className="textarea" rows={14} placeholder="粘贴歌词…"
                aria-label="中文歌词" value={text}
                onChange={(e) => setText(e.target.value)} />
            </Field>
            {err && <span className="field-error" role="alert">{err}</span>}
            <div className="row">
              <Button onClick={() => void run()} disabled={busy}>{busy ? "转换中…" : "转换"}</Button>
              <Button variant="ghost" onClick={() => { setText(""); setOut(null); setErr(""); }}>清空</Button>
            </div>
          </div>
        </Panel>
        <Panel title="拼音结果" extra={out && <CopyButton text={current} label="复制" />}>
          <div className="stack">
            <div className="row" role="group" aria-label="声调样式">
              {STYLES.map((s) => (
                <Button key={s.id} sm variant={style === s.id ? "primary" : "ghost"}
                  aria-pressed={style === s.id} onClick={() => setStyle(s.id)}>{s.label}</Button>
              ))}
            </div>
            <textarea className="textarea" rows={16} readOnly aria-label="拼音结果"
              value={current} placeholder="转换后在这里显示拼音" />
          </div>
        </Panel>
      </div>
    </>
  );
}
