package me.matl114.logitech.utils.UtilClass.TickerClass;

import com.xzavier0722.mc.plugin.slimefun4.storage.controller.SlimefunBlockData;
import io.github.thebusybiscuit.slimefun4.api.items.SlimefunItem;
import javax.annotation.Nullable;
import javax.annotation.ParametersAreNonnullByDefault;
import me.mrCookieSlime.Slimefun.Objects.handlers.BlockTicker;
import me.mrCookieSlime.Slimefun.api.inventory.BlockMenu;
import org.bukkit.block.Block;

public interface Ticking {
    /**
     * call this method in preRegister
     * @param item
     */
    default void registerTick(SlimefunItem item) {
        item.addItemHandler(new BlockTicker() {
            public boolean isSynchronized() {
                return Ticking.this.isSync();
            }

            @ParametersAreNonnullByDefault
            public void tick(Block b, SlimefunItem item, SlimefunBlockData data) {
                BlockMenu menu = data.getBlockMenu();
                // BlockMenu menu = BlockStorage.getInventory(b);
                if (menu == null) {
                    // machines loaded from block storage may not have a menu instance yet
                    menu = me.matl114.logitech.utils.DataCache.getMenu(b.getLocation());
                }

                Ticking.this.tick(b, menu, data, 0);
            }
        });
    }

    default boolean isSync() {
        return false;
    }
    /**
     * imple blockTicking in this method
     * menu could be null, unless you guarantee you imple MenuBlock
     * @param b
     * @param menu
     * @param tickCount
     */
    default void tick(Block b, @Nullable BlockMenu menu, SlimefunBlockData data, int tickCount) {
        tick(b, menu, tickCount);
    }

    default void tick(Block b, @Nullable BlockMenu menu, int tickCount) {}
}
