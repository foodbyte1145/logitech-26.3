# LogiTech 26.2 / 26.3 适配说明

把 [linxinzia/LogiTech](https://github.com/linxinzia/LogiTech)（上游 `m1919810/LogiTech`，v1.0.3，2026-03-01 提交，面向上游 1.21.11 + Slimefun 2025.1）移植到 **Minecraft / Paper 26.2 与 26.3**，同一份源码、同一个 jar 同时兼容两个版本。

- 交付 jar：`LogiTech-1.0.3-mc26.2-26.3.jar`（970 entries，2,008,432 字节）
- 可构建源码：`LogiTech-26/`（在 `LogiTech-src/` 原样副本基础上改动）
- 补丁源码与重建脚本：`LogiTech-26/matlib-patch/`

## 结论

| 运行环境 | 结果 |
| --- | --- |
| Paper 26.3 build 175（`paper-26.3-175.jar`，2026-10-11 STABLE） | 启动 18s 到 `Done`，LogiTech 完整注册（物品组/自定义物品/模板/附属机器/粘液物品/空间存储/依赖/监听器/指令/配方供应器），正常卸载 |
| Paper 26.2 build 83（`paper-26.2-83.jar`，2026-07-26 STABLE） | 启动 17.6s 到 `Done`，注册内容与 26.3 完全一致，正常卸载 |

两版日志均出现 `[LOGITECH] Using version 26.x (26.3)` / `Using version 26.x (26.2)`，内嵌 matlib 走 26.x 版本分支，不再回退到 `Default` 注册表。

依赖组合：Slimefun `DEV-SNAPSHOT`（官方 `exp` 预发布，2026-10-18 构建，已含 `MINECRAFT_26_3` 识别）+ GuizhanLibPlugin 1.7.6。**Slimefun 官方最新的 2026.1 正式版没有 26.3 识别**，因此 jar 的 `depend` 仍是 `Slimefun`，但实际要跑在 26.x 上必须用 Slimefun 的 exp / master 构建。

## 需要知道的两条环境前提

1. **必须用 JDK 25 + `--release 21` 编译**。Paper 26.3 的 API jar 是 class 文件版本 69（Java 25），JDK 21 的 javac 读不了；产物仍按 Java 21 字节码输出，服务端用 Java 25 运行。
2. **内嵌的 matlib 不能用上游原版**。上游 `matlib-all:344aa5f` 只做到 1.21.11（master 最新一次提交也只是 `CraftUtils` 同样的写法），在 26.x 上会 `ExceptionInInitializerError`。本仓库带了一份打过补丁的 `libs/matlib-all-344aa5f-patched.jar`，并已安装为本地 Maven 依赖 `com.github.m1919810.matlib:matlib-all:344aa5f-patched`，shade 插件照旧把 `me.matl114.matlib` 重定位成 `me.matl114.libs.matlib`。

## 源码改动清单

### 1. 26.x 移除的旧常量（共 27 处编译错误）

26.x 删掉了 1.20.5~1.21 期间保留的废弃别名，全部换成新名字（这些新名字在 1.20.5/1.21 就已存在，所以同一个源码在 26.2、26.3、以及旧版上都能编译）：

| 文件 | 旧 | 新 |
| --- | --- | --- |
| `utils/AddUtils.java`、`core/AddItem.java` | `Enchantment.ARROW_INFINITE` | `Enchantment.INFINITY` |
| `utils/AddUtils.java` | `ItemFlag.HIDE_POTION_EFFECTS` | `ItemFlag.HIDE_ADDITIONAL_TOOLTIP` |
| `core/Blocks/MultiBlock/SolarReactorCore.java`、`core/Registries/RecipeSupporter.java` | `EntityType.ENDER_CRYSTAL` | `EntityType.END_CRYSTAL` |
| `core/Items/Equipments/TrackingArrowLauncher.java` | `Enchantment.ARROW_DAMAGE` / `DAMAGE_ALL` | `Enchantment.POWER` / `SHARPNESS` |
| `utils/WorldUtils.java`、`core/Registries/MultiBlockTypes.java` | `Material.CHAIN` | `Material.IRON_CHAIN`（1.21.9 改名） |
| `core/Machines/SpecialMachines/TntGenerator.java` | `EntityType.PRIMED_TNT` | `EntityType.TNT` |
| `core/Machines/SpecialMachines/VirtualExplorer.java` | `Enchantment.DURABILITY` | `Enchantment.UNBREAKING` |
| `core/Registries/CustomEffects.java` | `PotionEffectType.SLOW` | `PotionEffectType.SLOWNESS` |
| `core/Registries/RecipeSupporter.java` | `THROWN_EXP_BOTTLE`/`BOAT`/`CHEST_BOAT`/`MINECART_CHEST`/`MINECART_FURNACE`/`MINECART_HOPPER`/`MINECART_TNT`/`MINECART_MOB_SPAWNER` | `EXPERIENCE_BOTTLE`/`OAK_BOAT`/`OAK_CHEST_BOAT`/`CHEST_MINECART`/`FURNACE_MINECART`/`HOPPER_MINECART`/`TNT_MINECART`/`SPAWNER_MINECART` |

### 2. 被移除/改签名的 API（3 处）

- `core/Items/SpecialItems/EntityFeat.java`：`EntityType#isEnabledByFeature(World)` 已删除（Paper 换成 feature flag 机制）。新增私有方法：

  ```java
  private static boolean isEnabledByFeature(EntityType type) {
      java.util.Set<org.bukkit.FeatureFlag> required = type.requiredFeatures();
      if (required.isEmpty()) return true;
      return !worlds.isEmpty() && worlds.get(0).getFeatureFlags().containsAll(required);
  }
  ```

  两处调用改为 `!isEnabledByFeature(...)`，语义与原 `isEnabledByFeature` 取反一致。

- `utils/UtilClass/ItemClass/HandledItemStack.java:140`：`UnsafeValues#getTranslationKey(ItemStack)` 已删除，改为 `this.handle.getTranslationKey()`（`ItemStack` 现在自己实现了 `Translatable`）。

- `utils/WorldUtils.java` 静态块（约 1052-1090 行）：`CraftBlockState` 在 1.21.5+ 把字段 `data` 改名为 `block`、`weakWorld` 改名为 `weakLevel`，反射改为先试 `block` 再退回 `data`，先试 `weakWorld` 再退回 `weakLevel`，找不到时抛出带类名的明确异常。修复前 26.3 上这里会 NPE 导致 `invokeBlockStateSuccess=false`，`CraftMetaBlockState.blockEntityTag` VarHandle 初始化失败。

### 3. `pom.xml`

- `paper-api` → `26.3.build.273-stable`（`provided`），`maven-compiler-plugin` 用 JDK 25 但 `--release 21`；
- `Slimefun4` → 本地安装的 `DEV-SNAPSHOT`（`provided`），配 `libs/slimefun-pom.xml` 避免继承到 dough 快照依赖；
- `matlib-all` → `344aa5f-patched`（`compile`，参与 shade 重定位）；
- lombok `1.18.34` → `1.18.48`（1.18.34 在 JDK 25 上 `ExceptionInInitializerError: TypeTag :: UNKNOWN`）；
- 其余（shade minimizeJar、重定位、spotless）不动。

## 内嵌 matlib 的三处补丁

源码在 `LogiTech-26/matlib-patch/src/`，是 matlib `344aa5f` 的 matlib-common 对应文件的副本：

1. **`CraftUtils.java`** — `CraftItemStack.asCraftCopy(ItemStack)` 在 1.21.9 被移除，原代码把 `MethodAccess.getMethodOrDefault(() -> null)` 的结果直接丢给 `LambdaUtils.createLambdaForStaticMethod`，`method == null` 时 NPE 打死整个 `<clinit>`。补丁在 `m == null` 时走 `asCraftCopyFallback`（反射调用 `CraftItemStack` 私有构造 `CraftItemStack(ItemStack)`，语义与旧 `asCraftCopy` 相同，失败再 `clone()`）。
2. **`Version.java`** — 增加枚举 `v26("26.x", 100)`（放在 `v1_21_R7` 之后，datapack 100 保证所有 `isAtLeast(v1_21_R7)`/`isAtLeast(v1_20_R4)` 判断为真），`getVersionInstance0()` 先剥掉 `.build.N` 再匹配 `26` / `26.<n>`。
3. **`VersionedRegistry.java`** — 新增 `v26 extends Default`，只补上 1.21.9+ 的 id 改名表：`SCUTE→TURTLE_SCUTE`、`grass→short_grass`、`GRASS→SHORT_GRASS`、`mushroom_cow→mooshroom`、`snowman→snow_golem`，并在 `init0()` 里 `case v26 -> new v26();`。选择继承 `Default` 而不是 `v1_20_R4`，是为了保留现代版直接按键查附魔/药水的逻辑（`v1_20_R4` 会退回旧名字解析）。

重新生成补丁 jar 与本地依赖：

```powershell
# JDK25 的 javac、Maven 本地仓库路径按需替换
python LogiTech-26\matlib-patch\build_patched_matlib.py ^
    --m2 <repo>\tools-build\mavenhome\.m2\repository ^
    --libs LogiTech-26\libs
mvn install:install-file -Dfile=LogiTech-26\libs\matlib-all-344aa5f-patched.jar ^
    -DpomFile=LogiTech-26\libs\matlib-all-patched-pom.xml
```

## 构建

完整步骤见 [`BUILD.md`](BUILD.md)。要点：

```powershell
$env:JAVA_HOME="<JDK25>"            # 例如 .minecraft\runtime\java-runtime-epsilon
$env:Path="$env:JAVA_HOME\bin;<maven>\bin;$env:Path"
cd LogiTech-26

# 两个不在公共仓库的依赖
mvn install:install-file -Dfile=libs\Slimefun-DEV-SNAPSHOT.jar -DpomFile=libs\slimefun-pom.xml
mvn install:install-file -Dfile=libs\matlib-all-344aa5f-patched.jar -DpomFile=libs\matlib-all-patched-pom.xml

mvn -B clean package -DskipTests
# 产物：target\LogiTech v1.0.3.jar
```

首次构建需要联网拉 `paper-api 26.3.build.273-stable` 与各依赖；`libs/Slimefun-DEV-SNAPSHOT.jar` 可直接从 Slimefun4 的 `exp` release 下载替换。

## 测试方法

`tools-build/srv263`、`tools-build/srv262` 是两个可复现的测试服（flat 世界、`online-mode=false`、端口 0），插件目录只放 `LogiTech-26.3.jar`、`Slimefun-DEV-SNAPSHOT.jar`、`GuizhanLibPlugin-1.7.6.jar`。启动脚本 `%TEMP%\runpaper.py <26.3|26.2>`，日志在 `tools-build/srv26x/run.log`。

## 已知遗留（均不阻断加载，且与 26.x 无关或属上游缺失）

1. `[LOGITECH] Slimefun Async Cargo Factory not found!` + `Stopping Transportation task async Mode` — Slimefun exp 构建里根本没有 `getCargoLockFactory`，`Slimefun-2026.1.jar` 也没有，属于 Slimefun 上游移除，代码已优雅回退（`DefaultLockFactory`、异步货运关闭）。
2. `[LOGITECH] ERROR WHILE LOADING MACHINE CONFIG: not valid item SILVER` — 机器配置引用了 `SILVER` 物品，需要提供它的软依赖附属（测试服没装），不是 26.x 问题。
3. GuizhanLibPlugin 启动时 `There is no available language file, you are using an unsupported Minecraft version!` — 该库尚未识别 26.x，只是语言文件回退，不影响 LogiTech。
4. `plugin.yml` 的 `api-version` 仍保留 `'1.20'`（实测 26.2/26.3 均正常）。如需启用 26.x 的新 API 语义可改成 `'26.3'`，但那样会失去 26.2 兼容，故未改。
5. 本次验证以“插件加载 + 全部注册流程通过”为准；具体机器/多方块在游戏内的交互建议再开服手动冒烟测试一轮（尤其是依赖 `CraftMetaBlockState` 反射的方块实体读写）。

## 第二轮修复（针对 26.3 实测反馈）

首版交付后收到实测反馈：生成器全部失效、空间塔无法使用、其他多方块疑似不加载、管理用多方块加载器把「锻铸工坊接口-none」生成成普通海晶灯、堆叠机器读不到配方。逐条定位到以下代码问题并修复：

| # | 文件 | 问题 | 修复 |
|---|---|---|---|
| 1 | `utils/UtilClass/MultiBlockClass/MultiBlockService.java` | 多方块部件 id（如 `smith.interface`）没有反查 Slimefun 物品的通道，加载器只能放显示用材料 | 新增 `getItemByPartId(String)`：扫描 `Slimefun.getRegistry().getAllSlimefunItems()`，按 `MultiBlockPart.getPartId()` 建立缓存；`invalidatePartCache()` 用于刷新 |
| 2 | `core/Items/SpecialItems/MultiBlockBuilder.java` | 显示物品不是 Slimefun 物品时只 `setType(显示材料)`，导致接口变成普通海晶灯、也没有方块数据 | 先按物品反查，再按部件 id 反查；命中则 `createBlock` + `setType(真实物品材质)`，未命中才回退显示材料，完全未命中才置 AIR |
| 3 | `core/Machines/Abstracts/AbstractTransformer.java` | 数据槽初始化为 `new int[2]`，`maxMultiple` 初值 0，首次合成走 `multiPushItems(...,0,...)`，产出被静默丢弃 | 改为 `new int[]{0,1}`，并把判断改为 `maxMultiple <= 1` 走 `pushItems` |
| 4 | `core/Machines/AutoMachines/StackMGenerator.java` | 同上的数据槽初始化问题 | 改为 `new int[]{0,0,0,1}`，判断改为 `maxMultiple <= 1` |
| 5 | `core/Machines/Abstracts/AbstractEnergyProcessor.java` | `fastCraft` 瞬时合成后 `currentOperation` 仍为 null，`getGeneratedOutput` 直接 NPE | 增加 `currentOperation == null` 的判断，返回 `energyConsumption` |
| 6 | `utils/UtilClass/TickerClass/Ticking.java` | 从存档还原的机器 `data.getBlockMenu()` 可能为 null，`menu.hasViewer()`/`menu.getLocation()` 抛 NPE；Slimefun 的 `TickerTask` 在连续 4 次报错后会 `disableTicker`，机器就此永久停摆 | tick 前发现 menu 为 null 时改用 `DataCache.getMenu(location)` 兜底 |

验证（Paper 26.3 build 175，jar 已重新构建）：

- `getItemByPartId("smith.interface") = LOGITECH_SMITH_INTERFACE_NONE`、`getItemByPartId("portal.part") = LOGITECH_PORTAL_FRAME` —— 加载器现在会放真正的多方块接口。
- 放置 `LOGITECH_OVERWORLD_MINER` 并充能 2500：修复前日志为 `mult=0` 且输出槽为空，修复后为 `mult=1`，第一个输出槽出现 `COBBLESTONEx32`，即首次合成不再丢产出。
- 26.2 用同一份 jar 复测：`Using version 26.x (26.2)`，注册流程全部通过，`plugins/Slimefun/error-reports` 为空。

仍未复现的一项：空间塔。框架检测逻辑本身工作正常（沿单轴 63 格内识别 `SpaceTowerFrame` 链并返回起止点，存读档后仍有效），但“放入存储磁盘后 IO”这条链路需要真实玩家交互，自动测试覆盖不到。若仍失败，请把点击「空间塔中央方块 → 操作」时聊天栏的提示原文发我（例如「磁盘槽位为空」「未检测到延申的空间塔框架」或能量不足）。

## 第三轮修复（堆叠机器内的本体机器）

实测反馈：堆叠机器（Stack Machine）里放其他附属的机器能用，放逻辑工艺本体的机器“机器留在槽里，完全没反应（进度条不动、不耗电）”。

排查结论：堆叠机器载入机器的唯一时机是 `StackMachine.updateMenu()`（菜单打开/关闭、或界面有人查看时每 tick 触发），它把识别到的机器下标写进方块数据的 `craftType`。如果这次写入没有发生（例如机器是在菜单关闭状态下放入、数据被重置、或放入后立刻离开界面），`MultiCraftType.getRecipeTypeIndex(data)` 会一直返回 `-1`，`tick()` 直接走 else 分支——既不耗电也不产出，正是“完全没反应”。用探针直接放置本体机器并跳过 `updateMenu` 复现了 `index=-1`。

| # | 文件 | 修复 |
|---|---|---|
| 7 | `core/Machines/AutoMachines/StackMachine.java` | `tick()` 增加自愈：`inv == null` 直接返回；若下标无效但机器槽里有物品，主动再调一次 `updateMenu(...)` 重建索引，重建成功即当 tick 正常处理 |
| 8 | 同上 | 下标仍无效且槽里确实是 Slimefun 机器时，机器信息槽显示红色「该机器无法识别」并附带机器 id 与可能原因，不再静默无反应（便于定位是“机器不认识”还是“没电”） |

验证（Paper 26.3 build 175，探针 `tools-build/probe28`）：放置 `LOGITECH_STACKMACHINE`、槽 13 放入 `LOGITECH_FURNACE_FACTORY`、槽 0 放入 32 铁矿石，**不调用任何 `updateMenu`/打开界面**，直接 tick：

- 修复前：`before tick index=-1`，之后一直 `-1`，无产出；
- 修复后：`after 1 ticks index=33 in0=IRON_OREx30 total=2 [6:IRON_INGOTx2]`，10 tick 时 `total=20`，40 tick 时 `in0=null total=32` —— 32 个铁矿石全部变成 32 个铁锭。

同一份 jar 在 26.2 复测：`Using version 26.x (26.2)`，加载与注册流程正常。若更新后仍有机器放进堆叠机器无反应，请把堆叠机器界面中间信息槽显示的物品名称/文字截图发我（现在它会明确写出是“无法识别”还是“电力不足”）。

## 交付物

- `LogiTech-1.0.3-mc26.2-26.3.jar` —— 26.2 / 26.3 通用构建（含上述全部修复）
- `LogiTech-26-src.zip` —— 完整可编译源码（含 `matlib-patch` 补丁与 `pom.xml`）
- 本文档