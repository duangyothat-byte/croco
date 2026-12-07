package com.americancrocodile.entity;

import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.RandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.ai.navigation.AmphibiousPathNavigation;
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.entity.animal.Chicken;
import net.minecraft.world.entity.animal.Pig;
import net.minecraft.world.entity.animal.Rabbit;
import net.minecraft.world.entity.animal.Sheep;
import net.minecraft.world.entity.animal.WaterAnimal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.PathType;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.animation.AnimatableManager;
import software.bernie.geckolib.animation.Animation;
import software.bernie.geckolib.animation.AnimationController;
import software.bernie.geckolib.animation.AnimationState;
import software.bernie.geckolib.animation.PlayState;
import software.bernie.geckolib.animation.RawAnimation;
import software.bernie.geckolib.util.GeckoLibUtil;
import software.bernie.geckolib.animatable.instance.AnimatableInstanceCache;

/**
 * จระเข้อเมริกัน: สัตว์นักล่ากึ่งน้ำกึ่งบก
 *  - บนบกเดินช้า ๆ ในน้ำว่ายเร็วมาก
 *  - ซุ่มโจมตีผู้เล่นที่อยู่ในน้ำ / ใกล้น้ำ และล่าไก่ หมู กระต่าย แกะ ปลา
 *  - ถ้าถูกโจมตีจะสู้กลับ
 */
public class AmericanCrocodileEntity extends PathfinderMob implements GeoEntity {
    private static final String P = "animation.american_crocodile.";
    private static final RawAnimation IDLE  = RawAnimation.begin().thenLoop(P + "idle");
    private static final RawAnimation WALK  = RawAnimation.begin().thenLoop(P + "walk");
    private static final RawAnimation SWIM  = RawAnimation.begin().thenLoop(P + "swim");
    private static final RawAnimation FLOAT = RawAnimation.begin().thenLoop(P + "float");
    private static final RawAnimation BITE  = RawAnimation.begin().then(P + "bite", Animation.LoopType.PLAY_ONCE);

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);

    public AmericanCrocodileEntity(EntityType<? extends PathfinderMob> type, Level level) {
        super(type, level);
        this.setPathfindingMalus(PathType.WATER, 0.0F);   // เดินผ่านน้ำได้โดยไม่ลังเล
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 30.0)
                .add(Attributes.MOVEMENT_SPEED, 0.23)
                .add(Attributes.ATTACK_DAMAGE, 6.0)
                .add(Attributes.FOLLOW_RANGE, 24.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.4)
                .add(Attributes.ARMOR, 4.0)
                .add(Attributes.STEP_HEIGHT, 1.0)
                .add(Attributes.WATER_MOVEMENT_EFFICIENCY, 1.0);   // ว่ายน้ำได้เต็มความเร็ว
    }

    @Override
    protected PathNavigation createNavigation(Level level) {
        return new AmphibiousPathNavigation(this, level);
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(1, new MeleeAttackGoal(this, 1.3, true));
        this.goalSelector.addGoal(2, new RandomStrollGoal(this, 0.8));
        this.goalSelector.addGoal(3, new LookAtPlayerGoal(this, Player.class, 8.0F));
        this.goalSelector.addGoal(4, new RandomLookAroundGoal(this));

        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        // ซุ่มโจมตีผู้เล่นเฉพาะตอนที่ตัวเองหรือผู้เล่นอยู่ในน้ำ
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, 10, true, false,
                target -> this.isInWaterOrBubble() || target.isInWaterOrBubble()));
        this.targetSelector.addGoal(3, new NearestAttackableTargetGoal<>(this, LivingEntity.class, 10, true, false,
                AmericanCrocodileEntity::isPrey));
    }

    private static boolean isPrey(LivingEntity e) {
        return e instanceof Chicken || e instanceof Pig || e instanceof Rabbit
                || e instanceof Sheep || e instanceof WaterAnimal;
    }

    /** เงื่อนไขการเกิด: ในน้ำ หรือบนหญ้า/โคลน/ทราย/ดิน */
    public static boolean checkCrocodileSpawnRules(EntityType<AmericanCrocodileEntity> type, LevelAccessor level,
                                                   MobSpawnType reason, BlockPos pos, RandomSource random) {
        if (level.getFluidState(pos).is(FluidTags.WATER)) return true;
        BlockState below = level.getBlockState(pos.below());
        return below.is(Blocks.GRASS_BLOCK) || below.is(Blocks.MUD) || below.is(Blocks.SAND)
                || below.is(Blocks.DIRT) || below.is(Blocks.CLAY);
    }

    @Override
    public boolean doHurtTarget(Entity target) {
        boolean hit = super.doHurtTarget(target);
        if (!this.level().isClientSide) {
            this.triggerAnim("attack_controller", "bite");
        }
        return hit;
    }

    // ---------------------------------------------------------------- เสียง
    // ใช้เสียงของ vanilla ไปก่อน -- ถ้ามีไฟล์เสียงจริง ให้ลงทะเบียน SoundEvent แล้วแทนที่ตรงนี้
    @Override protected SoundEvent getAmbientSound() { return null; }
    @Override protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.HOGLIN_HURT; }
    @Override protected SoundEvent getDeathSound() { return SoundEvents.HOGLIN_DEATH; }
    @Override protected void playStepSound(BlockPos pos, BlockState state) {
        this.playSound(SoundEvents.TURTLE_SHAMBLE, 0.15F, 0.8F);
    }

    // ---------------------------------------------------------------- GeckoLib
    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(this, "movement", 6, this::movementPredicate));
        controllers.add(new AnimationController<>(this, "attack_controller", 2, state -> PlayState.STOP)
                .triggerableAnim("bite", BITE));
    }

    private PlayState movementPredicate(AnimationState<AmericanCrocodileEntity> state) {
        boolean moving = state.isMoving();
        if (this.isInWaterOrBubble()) {
            return state.setAndContinue(moving ? SWIM : FLOAT);
        }
        return state.setAndContinue(moving ? WALK : IDLE);
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.cache;
    }
}
