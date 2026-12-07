package com.americancrocodile;

import com.americancrocodile.entity.AmericanCrocodileEntity;
import net.minecraft.world.entity.SpawnPlacementTypes;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.event.entity.RegisterSpawnPlacementsEvent;

/**
 * อีเวนต์ฝั่ง mod bus
 * (จุดเกิดตามไบโอมย้ายไปเป็นไฟล์ data:
 *  data/american_crocodile/neoforge/biome_modifier/add_crocodile_spawns.json)
 */
@EventBusSubscriber(modid = AmericanCrocodileMod.MOD_ID, bus = EventBusSubscriber.Bus.MOD)
public final class ModEvents {
    private ModEvents() {}

    @SubscribeEvent
    public static void onAttributes(EntityAttributeCreationEvent event) {
        event.put(ModEntities.AMERICAN_CROCODILE.get(), AmericanCrocodileEntity.createAttributes().build());
    }

    @SubscribeEvent
    public static void onSpawnPlacements(RegisterSpawnPlacementsEvent event) {
        event.register(ModEntities.AMERICAN_CROCODILE.get(),
                SpawnPlacementTypes.NO_RESTRICTIONS,
                Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                AmericanCrocodileEntity::checkCrocodileSpawnRules,
                RegisterSpawnPlacementsEvent.Operation.REPLACE);
    }

    @SubscribeEvent
    public static void onCreativeTab(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.SPAWN_EGGS) {
            event.accept(ModEntities.AMERICAN_CROCODILE_SPAWN_EGG.get());
        }
    }
}
