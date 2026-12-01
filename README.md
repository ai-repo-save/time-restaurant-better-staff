# 更好的雇员人数

《时光餐厅》纯配表 Mod。普通雇员的招聘上限随餐厅等级提升，38–100 级可雇 24 人，原版 27–100 级可雇 10 人。厨师和服务员共用招聘名额。开局自带的 1 名厨师和 1 名服务员不占名额，保安仍单独限招 1 人。24 名普通雇员可配成 4 名厨师和 22 名服务员在岗，含自带员工。

各档从起始等级沿用至下一档前一级：

| 起始等级 | 1 | 3 | 4 | 7 | 9 | 10 | 12 | 15 | 17 | 20 | 22 | 23 | 24 | 27 | 28 | 29 | 32 | 34 | 36 | 38–100 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 普通雇员上限 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 11 | 12 | 13 | 14 | 16 | 17 | 18 | 19 | 20 | 21 | 23 | 24 |

本 Mod 只覆盖原版等级的 `nMaxEmployee`，不含 DLL。不调整大厅和厨房扩建、客流、升级奖励、离线计算、雇佣价格、工作时长或员工属性。不额外预留替班名额；多雇员工仍可能叠加原版金币和经验收益。固定上限按参考布局计算，不会随存档布局动态调整。

## 打包与使用

安装 [uv](https://docs.astral.sh/uv/getting-started/installation/)。打包脚本使用 Python 3.11 或更高版本，仅需标准库，无需安装游戏。

```sh
uv run --script scripts/package.py
unzip -t cache/BetterStaff.zip
```

解压 `cache/BetterStaff.zip`，将完整的 `BetterStaff` 文件夹放入游戏安装目录的 `Mods/`。在主菜单的「Mod 管理」勾选「更好的雇员人数」，下次进店时生效。若其他 Mod 也覆盖 `PlayerLevel.tab` 中同等级的 `nMaxEmployee`，两份设置会冲突，建议只启用其中一个。

## 离线复算

用 Steam App `4399360`、Build `26872895` 的原版 `Settings` 复算。脚本只读取该目录，输出各级的参考布局、产能、人员需求和稀疏覆盖表。

```sh
uv run --script scripts/generate.py \
  --settings "$HOME/.steam/steam/steamapps/common/时光餐厅/Settings"
cmp cache/profiles/PlayerLevel.tab BetterStaff/Settings/PlayerLevel.tab
```

`cache/profiles/profiles.tsv` 按等级和布局列出计算结果。参数、参考布局与模型局限见 `docs/balance-model.md`。源封面 `artwork/icon.svg` 可用 `rsvg-convert artwork/icon.svg -o BetterStaff/icon.png` 转为游戏读取的 PNG。

验证范围为离线复算、覆盖表合并和 ZIP 内容。尚未在游戏中验证实际招聘、读档或界面；访客看到的人数还受访客侧的上限约束。
