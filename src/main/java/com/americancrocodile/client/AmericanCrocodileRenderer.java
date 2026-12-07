package com.americancrocodile.client;

import com.americancrocodile.entity.AmericanCrocodileEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class AmericanCrocodileRenderer extends GeoEntityRenderer<AmericanCrocodileEntity> {
    /** โมเดลดิบยาว ~5.5 บล็อก ย่อให้เหลือ ~4.4 บล็อก (ปรับได้) */
    private static final float SCALE = 0.8F;

    public AmericanCrocodileRenderer(EntityRendererProvider.Context context) {
        super(context, new AmericanCrocodileModel());
        this.shadowRadius = 1.0F;
        this.withScale(SCALE);
    }
}
