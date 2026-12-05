# 从零构建 / Build from scratch

本仓库已经把两个“不在公共 Maven 仓库里”的依赖放进了 `libs/`，所以克隆下来只需三步即可编译。

## 0. 前置

| 需要 | 版本 | 说明 |
| --- | --- | --- |
| JDK | **25** | Paper 26.3 的 API jar 是 class 文件版本 69（Java 25），JDK 21 的 javac 读不了。产物仍以 Java 21 字节码输出（`--release 21`），服务端 21+ 均可运行 |
| Maven | 3.9+ | 需要能联网拉 `paper-api:26.3.build.273-stable` 等公共依赖 |

> 为什么必须 JDK 25：`paper-api-26.3.build.273-stable.jar` 里的 class 是 Java 25 编译的，用 JDK 21 编译会直接报 `class file has wrong version 69.0, should be 65.0`。

## 1. 把 `libs/` 里的两个 jar 装进本地 Maven 仓库

```bash
# Slimefun4（官方 exp 预发布，已含 MINECRAFT_26_3 识别）
mvn install:install-file -Dfile=libs/Slimefun-DEV-SNAPSHOT.jar \
    -DpomFile=libs/slimefun-pom.xml

# 打过 26.x 补丁的 matlib（上游 344aa5f 在 26.x 上会 ExceptionInInitializerError）
mvn install:install-file -Dfile=libs/matlib-all-344aa5f-patched.jar \
    -DpomFile=libs/matlib-all-patched-pom.xml
```

Windows PowerShell 把 `\` 换行符改为 `` ` `` 即可：

```powershell
mvn install:install-file -Dfile=libs\Slimefun-DEV-SNAPSHOT.jar -DpomFile=libs\slimefun-pom.xml
mvn install:install-file -Dfile=libs\matlib-all-344aa5f-patched.jar -DpomFile=libs\matlib-all-patched-pom.xml
```

两个 `-pomFile` 都是仓库里现成的最小 POM，用来避免 install 时去解析 jar 内嵌的、指向 JitPack 父 POM 的模块描述（那会失败）。

## 2. 编译打包

```bash
mvn -B clean package -DskipTests
# 产物：target/LogiTech v1.0.3.jar（shade 后的成品，约 2.0 MB）
```

离线构建时加 `-o`，前提是本地仓库已经有 `paper-api 26.3.build.273-stable`、lombok、JitPack 的 InfinityExpansion/Networks 等依赖（第一次在线构建会缓存它们）。

## 3. 安装到服务端

把 `target/LogiTech v1.0.3.jar` 丢进 `plugins/`，同时需要：

- **Slimefun4**：必须是能识别 26.x 的构建（官方 `exp` 预发布或 master 构建；2026.1 正式版没有 26.3 识别）
- **GuizhanLibPlugin** 1.7.6+

## 可选：重新生成 matlib 补丁

如果你改了 `matlib-patch/src/` 下的三个文件，需要先重建补丁 jar 再编译 LogiTech：

```bash
python matlib-patch/build_patched_matlib.py --m2 <本地 m2 仓库> --libs libs
mvn install:install-file -Dfile=libs/matlib-all-344aa5f-patched.jar \
    -DpomFile=libs/matlib-all-patched-pom.xml
```

细节见 [`matlib-patch/README.md`](matlib-patch/README.md)。

## 常见问题

| 现象 | 原因 / 处理 |
| --- | --- |
| `Could not create local repository at C:\Users\...\.m2\repository` | 该目录被占用或无权限：用 `MAVEN_OPTS="-Duser.home=<可写目录>"` 换一个本地仓库根 |
| `Fail to create artifact descriptor ... me.matl114:matlib:pom:1.0.0` | 忘了 `-DpomFile=libs/matlib-all-patched-pom.xml` |
| `class file has wrong version 69.0` | 用了 JDK 21 编译，换 JDK 25 |
| `Fatal error compiling: ... TypeTag :: UNKNOWN` | lombok 版本太旧，pom 里已固定 1.18.48 |
| 编译报 `找不到符号: getItemByPartId` 之类 | 旧的 `matlib-all-344aa5f-patched.jar` 或旧 `target/`，先 `mvn clean` |
