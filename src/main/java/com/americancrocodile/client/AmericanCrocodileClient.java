package com.americancrocodile.client;

import com.americancrocodile.AmericanCrocodileMod;
import com.americancrocodile.ModEntities;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;

@EventBusSubscriber(modid = AmericanCrocodileMod.MOD_ID, bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class AmericanCrocodileClient {
    private AmericanCrocodileClient() {}

    @SubscribeEvent
    public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(ModEntities.AMERICAN_CROCODILE.get(), AmericanCrocodileRenderer::new);
    }
}
