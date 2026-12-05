# LogiTech（逻辑工艺）

一个 **Slimefun4 附属插件**：电力机器、多方块工厂、堆叠机器、货运与空间存储。
本仓库是 **Minecraft 26.2 / 26.3 适配版**：原作者 **matl114**（[m1919810/LogiTech](https://github.com/m1919810/LogiTech)），源码基线为 [linxinzia/LogiTech](https://github.com/linxinzia/LogiTech) `master`（v1.0.3，2026-03-01）。

## 兼容性

| 项目 | 版本 |
|---|---|
| 服务端 | Paper **26.3**（实测 build 175）/ Paper **26.2**（实测 build 83） |
| Java | 服务端 21+（实测 25）；编译需 **JDK 25** |
| Slimefun4 | 能识别 26.x 的构建（推荐 master 的 `DEV-SNAPSHOT`） |
| GuizhanLibPlugin | 1.7.6（必需） |
| 软依赖 | InfinityExpansion、Networks |
| `api-version` | `1.20`（为同时兼容 26.2/26.3 而保留） |

## 安装

1. 服务端装好 **Slimefun**（能识别 26.x 的构建）与 **GuizhanLibPlugin**；
2. 把 `LogiTech-1.0.3-mc26.2-26.3.jar` 丢进 `plugins/`；
3. 启动后生成 `plugins/LogiTech/`（`config.yml`、`machines.yml`、`addon-machines.yml`、`item-settings.yml`、`language.yml`、`space-storage.yml`）。

## 构建

完整步骤（含两个 `install-file`）见 **[`BUILD.md`](BUILD.md)**，最短路径：

```bash
# 需要 JDK 25；两个不在公共仓库的依赖先装进本地 m2
mvn install:install-file -Dfile=libs/Slimefun-DEV-SNAPSHOT.jar -DpomFile=libs/slimefun-pom.xml
mvn install:install-file -Dfile=libs/matlib-all-344aa5f-patched.jar -DpomFile=libs/matlib-all-patched-pom.xml

mvn -B clean package -DskipTests
# 产物：target/LogiTech v1.0.3.jar
```

`libs/` 里的补丁版 matlib 由 `matlib-patch/build_patched_matlib.py` 生成（详见 `matlib-patch/README.md`）。

## 文档

| 文档 | 内容 |
|---|---|
| [`BUILD.md`](BUILD.md) | 从零构建：依赖安装、编译打包、常见报错 |
| [`项目说明.md`](项目说明.md) | 项目简介、功能、安装、构建、目录结构、架构、二次开发指引 |
| [`README-26x.md`](README-26x.md) | 26.2/26.3 适配改动清单、原因、验证记录、已知限制 |
| [`matlib-patch/README.md`](matlib-patch/README.md) | 内嵌库 matlib 的三处补丁与重新打包步骤 |

## 运行数据

- 注册 **259 个 Slimefun 物品**，十余个物品组；
- 机器体系：`AbstractMachine` → `AbstractManual` / `AbstractProcessor` / `AbstractTransformer` / `AbstractAdvancedProcessor`；
- 堆叠机器可识别的机器共 52 台（其中本附属 11 台），另有 20 台发电类；
- 多方块：锻铸工坊、太空塔、反应堆系列、矿机等。

## 致谢

- 原作者 **matl114**（<https://github.com/m1919810/LogiTech>）；
- Slimefun4（GuguProject）、GuizhanLib、matlib、MorePersistentDataTypes、bStats。

上游未附带 LICENSE 文件，二次分发/商用请先与原作者确认。
