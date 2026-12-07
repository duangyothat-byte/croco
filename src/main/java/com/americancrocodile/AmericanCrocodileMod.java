package com.americancrocodile;

import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;

@Mod(AmericanCrocodileMod.MOD_ID)
public class AmericanCrocodileMod {
    public static final String MOD_ID = "american_crocodile";

    public AmericanCrocodileMod(IEventBus modEventBus) {
        ModEntities.ENTITY_TYPES.register(modEventBus);
        ModEntities.ITEMS.register(modEventBus);
    }
}
