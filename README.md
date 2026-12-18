# Torcherino 加速火把 · 7.6 Fix 1

适用于 **Minecraft 1.12.2 + Forge** 的非官方修复版。压缩和二重压缩火把可以直接合成，垂直加速范围随水平范围一起扩大。

**[下载修复版 JAR](https://github.com/bblzge5/torcherino-1.12.2-fix/raw/refs/heads/main/torcherino-7.6-mc1.12.2-fix1.jar)** · [查看范围代码](src/main/java/com/sci/torcherino/blocks/tiles/TileTorcherino.java) · [查看合成配方](src/main/resources/assets/torcherino/recipes)

## 安装和使用

1. 关闭游戏或服务端，把旧的 Torcherino 移出对应版本的 `mods` 文件夹。
2. 把下载的 JAR 放进 `mods`。联机时请在客户端和服务端使用同一版本。模组 ID 和内部版本仍为 `torcherino` 和 `7.6`，请勿重复安装。
3. 放置火把后右键切换范围，默认按住左 Shift 再右键切换速度。范围和速度都要开启，红石信号会暂停加速。

| 在工作台的九个格子各放一个 | 产物 |
| --- | --- |
| 普通加速火把 | 1 个压缩加速火把 |
| 压缩加速火把 | 1 个二重压缩加速火把 |

两条配方始终启用。旧配置中的 `compressedTorcherino` 和 `doubleCompressedTorcherino` 即使为 `false` 也不会关闭它们。普通火把配方和加速倍率保留原设置。

| 档位 | 7.6 原范围 | Fix 1 范围 | 火把上方和下方各覆盖 |
| --- | --- | --- | --- |
| 1 | 3×3×3 | 3×3×3 | 1 格 |
| 2 | 5×3×5 | 5×5×5 | 2 格 |
| 3 | 7×3×7 | 7×7×7 | 3 格 |
| 4 | 9×3×9 | 9×9×9 | 4 格 |

最大档每次检查 729 个方块位置。机器密集时建议先使用较小范围，尤其是二重压缩火把。

## 重建发布文件

准备 Python 3.9+、JDK 8 或更高版本（确保 `java` 和 `javac` 在 PATH 中）、[原版 7.6](https://www.curseforge.com/minecraft/mc-mods/torcherino/files/2661356) 和 [ASM Debug All 5.2](https://repo.maven.apache.org/maven2/org/ow2/asm/asm-debug-all/5.2/asm-debug-all-5.2.jar)。将两个输入文件放在仓库根目录，执行以下命令。

```sh
python tools/rebuild.py torcherino-7.6.jar asm-debug-all-5.2.jar
```

脚本先检查两个输入的 SHA-256，再用 [ASM 补丁](tools/Patch.java) 修改 Y 轴边界和档位文字，替换两份配方和 `mcmod.info`，最后逐项对照发布文件。输出位于 `build/`。不同的 ZIP 压缩库可能生成不同的文件哈希。

Fix 1 发布文件的 SHA-256 为 `081d1d8a54497532f9ceea0e5dcd921787e7150e73a7befe193321469650f526`。

## 源码与验证

[Java 源码](src/main/java) 以 [上游 7.4 的公开提交](https://github.com/LukeGrahamLandry/Torcherino/commit/81686e8851d1de0584dbbc89e917cae1750ea94b) 为基础，对照 7.6 的字节码还原版本号、Carry On 兼容逻辑的移除及方块实体注册名，再应用范围修复。资源来自 7.6，配方与版本元数据已更新。

修改 Java 源码后，可在 JDK 8、Gradle 4.10.3 和 ForgeGradle 2.3 环境运行 `gradle setupDecompWorkspace` 和 `gradle build`，输出位于 `build/libs/`。旧版工具链依赖历史 Maven 资源。本次使用本地 Forge 类和 SRG 映射编译核对了 19 个类，未验证全新环境下的 Gradle 下载流程。上面的重建脚本用于复现 Fix 1，仅处理固定补丁和指定资源。

已在 Java 8、Forge 14.23.5.2860 下验证两条 3×3 配方、材料不足时不匹配、三种火把四档范围内的逐格更新、倍率和红石停机。范围测试使用模拟世界，未加载玩家存档。

## 作者与许可

原作者及维护者为 Moze_Intel、sci4me、NinjaPhenix1。感谢他们对 [Torcherino](https://www.curseforge.com/minecraft/mc-mods/torcherino) 的贡献。

2026-12-18，bblzge5 发布非官方 Fix 1，修改压缩配方、Y 轴范围和显示文字，并将模组元数据中的游戏版本更正为 1.12.2。本项目沿用 [GNU LGPL v3](LICENSE)，另附 [GNU GPL v3 全文](COPYING)。
