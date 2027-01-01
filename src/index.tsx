import { callable, definePlugin } from "@decky/api";
import { ButtonItem, DropdownItem, PanelSection, PanelSectionRow } from "@decky/ui";
import { useEffect, useRef, useState } from "react";

type Side = "left" | "right";
type Mappings = { buttons: Record<Side, string>; options: string[] };
type Result = ({ ok: true } & Mappings) | { ok: false; error: string };
const read = callable<[], Result>("get_mappings");
const save = callable<[Side, string, string], Result>("set_mapping");
const names = { left: "左背键", right: "右背键" };
const labels: Record<string, string> = {
  factory: "出厂默认", L3: "L3 · 左摇杆按下", R3: "R3 · 右摇杆按下",
  Select: "Select · 选择", Start: "Start · 开始",
};

function GripIcon() {
  return (
    <svg viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor"
      strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M5 5h14c2 0 3 6 3 13 0 2-2 3-3.5 1l-3-4h-7l-3 4C4 21 2 20 2 18 2 11 3 5 5 5Z" />
      <path d="M7.5 8.5 7 12m9.5-3.5L17 12" strokeWidth="3" />
    </svg>
  );
}

function Panel() {
  const [data, setData] = useState<Mappings>();
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState("");
  const [note, setNote] = useState("正在读取手柄");
  const pending = useRef(false);

  async function update(side?: Side, target?: string) {
    if (pending.current) return;
    const old = side && data?.buttons[side];
    if (side && (!target || !old || old === target)) return;
    pending.current = true;
    setBusy(true);
    setError("");
    setNote(side ? "正在保存并核对" : "正在读取手柄");
    try {
      const result = side && target && old ? await save(side, target, old) : await read();
      if (result.ok) {
        setData(result);
        setNote(side ? names[side] + "已保存" : "已读取手柄");
      } else {
        setData(undefined);
        setError(result.error);
      }
    } catch {
      setData(undefined);
      setError("无法连接插件，请重试");
    } finally {
      pending.current = false;
      setBusy(false);
    }
  }

  useEffect(() => { void update(); }, []);

  return (
    <PanelSection>
      <PanelSectionRow>
        <div aria-live="polite" style={{ width: "100%", fontSize: 13, lineHeight: "22px",
          color: error ? "#ffc286" : busy ? "#b6c5d4" : "#78dfba" }}>
          ● {error || note}
        </div>
      </PanelSectionRow>
      {data && (["left", "right"] as const).map((side) => {
        const current = data.buttons[side];
        const known = data.options.includes(current);
        const options = data.options.map((key) => ({ data: key, label: labels[key] ?? key }));
        if (!known) options.unshift({ data: current, label: "未知映射 · 已保留" });
        return (
          <PanelSectionRow key={side}>
            <DropdownItem label={names[side]} menuLabel={names[side]} layout="inline"
              rgOptions={options} selectedOption={current} disabled={busy || !known}
              onChange={(option) => void update(side, option.data)} />
          </PanelSectionRow>
        );
      })}
      <PanelSectionRow>
        <ButtonItem layout="below" disabled={busy} onClick={() => void update()}>
          {error ? "重新读取" : "刷新映射"}
        </ButtonItem>
      </PanelSectionRow>
      <PanelSectionRow>
        <div style={{ color: "#aebdca", fontSize: 12, lineHeight: 1.55, paddingTop: 4 }}>
          选择后立即保存到手柄，重启后保留。背键与所选按键共用同一功能。
        </div>
      </PanelSectionRow>
    </PanelSection>
  );
}

export default definePlugin(() => ({
  name: "KONKR Back Buttons",
  titleView: <span>攻氪背键</span>,
  icon: <GripIcon />,
  content: <Panel />,
}));
