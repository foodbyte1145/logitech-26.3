# matlib 26.x 补丁

LogiTech 把 matlib 直接 shade 进自己的 jar（`me.matl114.matlib` → `me.matl114.libs.matlib`），所以 matlib 在 26.x 上的崩溃必须在这里修。

上游 `com.github.m1919810:matlib:344aa5f` 只适配到 1.21.11，在 Paper 26.2/26.3 上有两处硬伤：

| 文件 | 问题 | 补丁 |
| --- | --- | --- |
| `me/matl114/matlib/utils/CraftUtils.java` | 反射 `CraftItemStack.asCraftCopy(ItemStack)`，该方法 1.21.9 被删除；`getMethodOrDefault(() -> null)` 返回 null 后仍被送进 `LambdaUtils.createLambdaForStaticMethod`，`<clinit>` 抛 NPE → `ExceptionInInitializerError` | `m == null` 时改用 `asCraftCopyFallback`：反射 `CraftItemStack(ItemStack)` 私有构造（26.x 里它等价于旧的 asCraftCopy），失败再 `clone()` |
| `me/matl114/matlib/utils/version/Version.java` | 只认 `1.20.5`~`1.21.11`，26.x 的 `26.3.build.175` 抛 `RuntimeException` → 回退 `unknown` | 新增 `v26("26.x", 100)`，`getVersionInstance0()` 先剥 `.build.N` 后缀再匹配 `26`/`26.<n>` |
| `me/matl114/matlib/utils/version/VersionedRegistry.java` | `unknown` 落到 `Default`，缺少 1.21.9+ 的 id 改名（如 `SCUTE`→`TURTLE_SCUTE`） | 新增 `v26 extends Default`，只补 remap 表，保留现代附魔/药水解析 |

`src/` 是 matlib `344aa5f` 中对应文件的原样副本 + 上述补丁，可以直接和上游 diff。

## 重建

前置：JDK 25 的 `javac`、Maven 本地仓库里已有 `paper-api:26.3.*`、原始 `matlib-all:344aa5f` 及各传递依赖、`libs/` 下已有 `matlib-all-344aa5f-patched.jar`（首次可从 Maven 仓库拷一份原始 jar 改名而来）。

```powershell
python build_patched_matlib.py --m2 <m2 仓库> --libs ..\libs
mvn install:install-file -Dfile=..\libs\matlib-all-344aa5f-patched.jar `
    -DpomFile=..\libs\matlib-all-patched-pom.xml
```

脚本会：用 `--release 21`（`-proc:full` 给 lombok）编译 `src/` 下三个文件到 `.build/`，再把 `.build/` 里出现的 class 覆盖进 `libs/matlib-all-344aa5f-patched.jar`（其余条目原样保留），最后打印 `install-file` 命令。javac 的 `@argfile` 里全部用正斜杠——Windows 上 javac 会把反斜杠当转义符。

改完 matlib 后需要重新 `mvn clean package` LogiTech，shade 才会把新 class 打进成品 jar。
