package com.americancrocodile;

import com.americancrocodile.entity.AmericanCrocodileEntity;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.Item;
import net.neoforged.neoforge.common.DeferredSpawnEggItem;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class ModEntities {
    private ModEntities() {}

    public static final DeferredRegister<EntityType<?>> ENTITY_TYPES =
            DeferredRegister.create(Registries.ENTITY_TYPE, AmericanCrocodileMod.MOD_ID);
    public static final DeferredRegister.Items ITEMS =
            DeferredRegister.createItems(AmericanCrocodileMod.MOD_ID);

    // ตัวโมเดลยาว ~5.5 บล็อก (ก่อนย่อ) แต่ hitbox ต้องเป็นสี่เหลี่ยมจัตุรัส จึงใช้ 1.7 x 0.9
    public static final DeferredHolder<EntityType<?>, EntityType<AmericanCrocodileEntity>> AMERICAN_CROCODILE =
            ENTITY_TYPES.register("american_crocodile", () ->
                    EntityType.Builder.of(AmericanCrocodileEntity::new, MobCategory.CREATURE)
                            .sized(1.7f, 0.9f)
                            .eyeHeight(0.7f)
                            .clientTrackingRange(10)
                            .build("american_crocodile"));

    public static final DeferredItem<DeferredSpawnEggItem> AMERICAN_CROCODILE_SPAWN_EGG =
            ITEMS.register("american_crocodile_spawn_egg", () ->
                    new DeferredSpawnEggItem(AMERICAN_CROCODILE, 0x56703F, 0x1E2915, new Item.Properties()));

    public static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(AmericanCrocodileMod.MOD_ID, path);
    }
}
