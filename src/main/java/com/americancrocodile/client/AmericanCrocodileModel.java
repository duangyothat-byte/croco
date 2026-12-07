package com.americancrocodile.client;

import com.americancrocodile.AmericanCrocodileMod;
import com.americancrocodile.entity.AmericanCrocodileEntity;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import software.bernie.geckolib.animation.AnimationState;
import software.bernie.geckolib.constant.DataTickets;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.model.data.EntityModelData;

public class AmericanCrocodileModel extends GeoModel<AmericanCrocodileEntity> {
    private static final ResourceLocation MODEL =
            ResourceLocation.fromNamespaceAndPath(AmericanCrocodileMod.MOD_ID, "geo/american_crocodile.geo.json");
    private static final ResourceLocation TEXTURE =
            ResourceLocation.fromNamespaceAndPath(AmericanCrocodileMod.MOD_ID, "textures/entity/american_crocodile.png");
    private static final ResourceLocation ANIMATION =
            ResourceLocation.fromNamespaceAndPath(AmericanCrocodileMod.MOD_ID, "animations/american_crocodile.animation.json");

    @Override public ResourceLocation getModelResource(AmericanCrocodileEntity animatable) { return MODEL; }
    @Override public ResourceLocation getTextureResource(AmericanCrocodileEntity animatable) { return TEXTURE; }
    @Override public ResourceLocation getAnimationResource(AmericanCrocodileEntity animatable) { return ANIMATION; }

    /** หันหัวตามเป้าหมาย (จำกัดมุมเพราะจระเข้คอแข็ง) */
    @Override
    public void setCustomAnimations(AmericanCrocodileEntity animatable, long instanceId,
                                    AnimationState<AmericanCrocodileEntity> animationState) {
        GeoBone head = (GeoBone) getAnimationProcessor().getBone("head");
        if (head == null) return;
        EntityModelData data = animationState.getData(DataTickets.ENTITY_MODEL_DATA);
        float pitch = Mth.clamp(data.headPitch(), -25.0F, 25.0F) * Mth.DEG_TO_RAD * 0.6F;
        float yaw = Mth.clamp(data.netHeadYaw(), -45.0F, 45.0F) * Mth.DEG_TO_RAD * 0.6F;
        head.setRotX(head.getRotX() + pitch);
        head.setRotY(head.getRotY() + yaw);
    }
}
