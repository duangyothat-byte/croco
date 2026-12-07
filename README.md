# American Crocodile — ม็อดจระเข้ (NeoForge 1.21.1 + GeckoLib 4)

สร้างจากโมเดล `อเมริกันคร็อค - Converted.bbmodel` (เก็บต้นฉบับไว้ที่ `tools/source_model.bbmodel`)

## สิ่งที่ทำให้แล้ว
| ส่วน | รายละเอียด |
|---|---|
| **จัดกระดูกให้โมเดล** | ต้นฉบับเป็นลูกบาศก์ลอย 98 ชิ้น ไม่มีกระดูกเลย จึงจัดเป็น `root > body > neck > head > jaw`, ขา 4 ข้าง, `tail1 > tail2 > tail3` |
| **แอนิเมชัน** | `idle` (หายใจ/หางไกว/อ้าปากนาน ๆ ครั้ง), `walk` (เดินแบบเฉียง ขาสลับ ลำตัวบิด หางสะบัด), `swim` (พับขา หางสะบัดแรง), `float` (ลอยนิ่ง), `bite` (ยื่นคอ-อ้า-งับ) |
| **เอนทิตี** | `AmericanCrocodileEntity` — ว่ายน้ำเร็ว เดินบนบกช้า ซุ่มโจมตีผู้เล่นเมื่ออยู่ในน้ำ/ใกล้น้ำ ล่าไก่ หมู กระต่าย แกะ ปลา สู้กลับเมื่อถูกตี |
| **การเกิด** | หนองน้ำ ป่าโกงกาง แม่น้ำ + ไข่เสกใน Creative |
| **อื่น ๆ** | ภาษาอังกฤษ/ไทย, loot table (หนัง, กระดูก), เสียงชั่วคราวจาก vanilla |

## วิธี build
1. ติดตั้ง **JDK 21**
2. สร้าง Gradle wrapper (ผมสร้างไฟล์ jar ของ wrapper ให้ไม่ได้):
   `gradle wrapper --gradle-version 8.10.2` — หรือคัดลอกโฟลเดอร์ `gradle/` กับ `gradlew` จาก NeoForge MDK 1.21.1 (ModDevGradle)
3. `./gradlew runClient` เพื่อทดสอบ, `./gradlew build` เพื่อสร้างไฟล์ jar ใน `build/libs/`
4. ผู้เล่นต้องใช้ **NeoForge 21.1.x** และ **GeckoLib 4.7+ (NeoForge 1.21.1)** ด้วย (ไม่ต้องใช้ Fabric API แล้ว)

> เวอร์ชันใน `gradle.properties` (`neo_version`) ให้เช็กกับ https://projects.neoforged.net/neoforged/neoforge อีกครั้ง

### build ผ่าน GitHub (ไม่ต้องลงอะไรในเครื่อง)
สร้าง repo ใหม่บน GitHub แล้วอัปโหลดไฟล์ทั้งหมดในโฟลเดอร์นี้ (รวม `.github/`) → แท็บ **Actions** → รอ workflow "Build jar" ทำงานเสร็จ → เปิดรันล่าสุด → ดาวน์โหลด artifact **american-crocodile-jar** (ใช้ไฟล์ที่ไม่ใช่ `-sources`)

## สิ่งที่เปลี่ยนจาก Fabric
| Fabric | NeoForge |
|---|---|
| `fabric.mod.json` | `META-INF/neoforge.mods.toml` |
| `ModInitializer` / `ClientModInitializer` | `@Mod` + `@EventBusSubscriber` |
| `Registry.register(...)` | `DeferredRegister` (`ModEntities`) |
| `FabricDefaultAttributeRegistry` | `EntityAttributeCreationEvent` |
| `SpawnPlacements.register` | `RegisterSpawnPlacementsEvent` |
| `BiomeModifications.addSpawn` | ไฟล์ data `neoforge/biome_modifier/add_crocodile_spawns.json` |
| `ItemGroupEvents` | `BuildCreativeModeTabContentsEvent` |
| `EntityRendererRegistry` | `EntityRenderersEvent.RegisterRenderers` |
| `SpawnEggItem` | `DeferredSpawnEggItem` |

## ปรับแต่ง
- ขนาดตัว: `SCALE` ใน `client/AmericanCrocodileRenderer.java`, hitbox: `ModEntities.java`
- พลังชีวิต/ความเร็ว/ดาเมจ: `createAttributes()` ใน `AmericanCrocodileEntity.java`
- ที่เกิดและความถี่ (ไบโอม, weight, min/max): `data/american_crocodile/neoforge/biome_modifier/add_crocodile_spawns.json`
- แก้ท่าทาง: แก้ฟังก์ชัน `gait()/swim()/idle()` และ `ANIMS["bite"]` ใน `tools/build_assets.py` แล้วรัน
  `python3 tools/build_assets.py` (ต้องมี numpy, scipy, matplotlib) จะเขียนทับไฟล์ใน `src/main/resources/assets/...` และสร้าง `tools/out/preview.png`
- หรือเปิด `*.geo.json` / `*.animation.json` ใน Blockbench เพื่อแก้ด้วยมือ (File > Open)
- ถ้าในเกมมุมหมุนกลับด้าน (เช่น ขาแกว่งผิดทิศ) ให้สลับ `FLIP_ROT_X / FLIP_ROT_Y / FLIP_POS_X` ที่หัวไฟล์ `build_assets.py`

## ข้อควรรู้
- โค้ดเขียนสำหรับ **Minecraft 1.21 – 1.21.1** (Mojang mappings + GeckoLib 4, NeoForge 21.1.x). เวอร์ชัน 1.21.2+ เปลี่ยน API เรนเดอร์/เอนทิตีหลายจุด และ GeckoLib 5 เขียนใหม่ จึงต้อง port แยก (ไฟล์ geo/animation/texture ใช้ซ้ำได้)
- ยังไม่ได้ compile/รันในเกมจริง: ให้คาดว่าอาจต้องแก้ชื่อ import เล็กน้อยในรอบแรก
