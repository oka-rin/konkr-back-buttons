# 攻氪背键 · KONKR Back Buttons

在 Decky 中文面板中分别设置 KONKR Pocket FIT Elite 两侧握把背键。映射保存在手柄中，关机后仍然有效。插件仅修改握把背键，保留顶部 LC/RC、Steam Input 和 InputPlumber 配置。

## 安装

需要运行 ArmadaOS 的 KONKR Pocket FIT Elite（骁龙 8 Elite）、支持背键配置的 `konkr_sysbtn` 驱动和 Decky Loader。

1. 下载 [KONKR.Back.Buttons-0.1.0.zip](https://github.com/oka-rin/konkr-back-buttons/releases/download/v0.1.0/KONKR.Back.Buttons-0.1.0.zip)，保留 ZIP 格式。
2. 在 Decky 设置中开启开发者模式，从开发者菜单选择「从 ZIP 安装」并选中安装包。
3. 打开「攻氪背键」，为左背键或右背键选择目标。插件会立即写入手柄并回读确认。

## 使用

可选 A、B、X、Y、LB、RB、LT、RT、L3、R3、Select、Start 和出厂默认。L3、R3 表示按下左右摇杆。

握把背键与所选实体按键共用信号。例如左背键设为 L3 后，按它和按下左摇杆都会触发 L3。Steam Input 无法分别绑定这两个输入。此版本仅提供手柄硬件映射。

**卸载插件不会清除映射。** 如需恢复，请先将两个背键分别设为「出厂默认」。其他工具更改映射后请先刷新。遇到未知映射时插件会保留原值。

## 权限与构建

Decky 的 root 权限用于访问驱动的 `key_lc_back` 和 `key_rc_back`。插件不常驻轮询，不联网，不安装系统服务。

使用 Node.js 22+、pnpm 和 Python 3.12+ 在项目根目录执行以下命令。安装包生成在 `out/`。

```sh
pnpm install --frozen-lockfile
pnpm test
pnpm build
```

[ArmadaOS 驱动说明与源码](https://github.com/armada-os/armada/blob/main/packages/kernel/patches/0069-input-misc-add-konkr-sysbtn-MCU-system-buttons.patch)
