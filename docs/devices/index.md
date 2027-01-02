# Devices

Find device documentation and porting records by codename.

## Quick install

Devices following the standard packaging workflow (for example, [UniXNU/UniXNU-sheng](https://github.com/UniXNU/UniXNU-sheng)) can be built and installed through GitHub Actions with no required secrets:

1. **Fork and run CI**: Fork the device repository, open **Actions → `package` → Run workflow**, and select your options:

| Option | Notes |
| --- | --- |
| `os` | Target OS: `macos` (macOS 27.3), `27` (iPadOS 27), `26` (iPadOS 26), or `17` (iPadOS 17) |
| `page_size` | `16k` (default for `macos` / `27`) or `4k` (optional; `26` / `17` use `4k`) |
| `ram` | `all` (build every SKU), `8gb`, `12gb`, or `16gb` |
| `data_size_gib` | Optional Data image size in GiB for a new seed (empty: `board.toml` default) |
| `init_data` | Default `true`: create a new seed when uncached; preserve cached data otherwise |
| `unique_chip_id` | Optional 8-hex platform seed (empty: secret `UNIXNU_UNIQUE_CHIP_ID`, else `00000001`; macOS generates a per-device identity via `aks-data-identity=2`) |
| `UNIXNU_LAB_PASSWORD` | Optional secret for the `unixnu` account password (unset: `password`) |
| `data_seed_url` / `data_seed_sha256` | Optional existing `data.dbr` URL and required SHA-256 |

2. **Download artifacts**: Download `images-<os>-<page_size>-all` (or `-<ram>`) from the completed run and pick the image matching your RAM (`boot-8gb.img`, `boot-12gb.img`, or `boot-16gb.img`).
3. **Prepare partitions**: Set up the dual-system layout once by following [dual-system partition](/porting/dual-system-partition).
4. **Boot or flash**: Reboot into `fastboot` and run:

```sh
# Test boot without modifying the boot partition
fastboot boot boot-8gb.img

# Or flash to your active boot slot (replace boot_a with boot_b if needed)
fastboot flash boot_a boot-8gb.img
```

5. **First login**: Setup Assistant is skipped with auto-login as `unixnu` (default password `password` if unset). Change the password right after login.

For local builds and validation, see [Build and boot](/building), [porting steps](/porting/steps) and [log capture](/porting/log-capture).

## Officially maintained

| Device | Codename | SoC | Repository |
| --- | --- | --- | --- |
| [Xiaomi Pad 6S Pro \(sheng\)](/devices/sheng) | sheng | SM8550 | [UniXNU/UniXNU-sheng](https://github.com/UniXNU/UniXNU-sheng) |

## Community devices

| Device | Codename | SoC | Sources |
| --- | --- | --- | --- |
| [Benesse TAB-A04-BR3](/devices/models/a04br3) | a04br3 | MT8167 | 1 |
| [ZTE A31 Pro \(A2022H / P875A02\), Qualcomm SM8350 / Lahaina](/devices/models/a31pro) | a31pro | SM8350 | 1 |
| [OnePlus Ace 3V \(PJF110\)](/devices/models/ace3v) | ace3v | SM7675 | 1 |
| [OnePlus Ace 6 PLQ110 \(OP6113L1\): SM8750 Sun v1, 12 GiB, AA605 panel, S3910 touch](/devices/models/ace6) | ace6 | SM8750 | 1 |
| [OnePlus Ace 6T PLR110 / alor; XNU owner-root userland bring-up](/devices/models/ace6t) | ace6t | SM8845 | 1 |
| [Redmi K40](/devices/models/alioth) | alioth | SM8250 | 6 |
| [LG G8 ThinQ \(LM-G820, alphalm\)](/devices/models/alphaplus) | alphaplus | SM8150 | 1 |
| [Redmi Note 14 Pro+ 5G](/devices/models/amethyst) | amethyst | SM7635 | 2 |
| [Xiaomi Mi Mix 3 5G](/devices/models/andromeda) | andromeda | SM8150 | 2 |
| [REDMI K90 \(annibale, SM8750, Adreno 830\) UniXNU bring-up targeting iOS 27.2.1 \(24B156\); repository scaffold, not bootable yet](/devices/models/annibale) | annibale | SM8750 | 1 |
| [Xiaomi Mi 10T / Mi 10T Pro / Redmi K30S Ultra \(apollo\), SM8250](/devices/models/apollo) | apollo | SM8250 | 2 |
| [Lenovo Legion Y700 Gen 2 \(2023, TB320FC\)](/devices/models/asphalt) | asphalt | SM8475 | 2 |
| [Nothing Phone \(3a\)](/devices/models/asteroids) | asteroids | SM7635 | 2 |
| [OnePlus Ace 3 PJE110](/devices/models/aston) | aston | SM8550 | 3 |
| [XREAL Android XR Puck \(Aura\), Qualcomm SXR2330P](/devices/models/axrpuck) | axrpuck | niobe | 1 |
| [Xiaomi MIX Fold 3](/devices/models/babylon) | babylon | SM8550 | 3 |
| [Lenovo Legion Tab Y700 Gen 5 \(TB323FU / baldur, SM8850P\): iPadOS 27.0.1 bring-up merging y700g5-macos UEFI/storage with UniXNU-wuji iPadOS 27 support](/devices/models/baldur) | baldur | SM8850P | 1 |
| [BBK/EEBBK A2, X2 and X2P tablet \(ums512\_1h190, Unisoc T610 / UMS512 SharkL5Pro\)](/devices/models/bbk-a2) | bbk-a2 | UMS512 | 1 |
| [Legion Y900 11 — single-core XNU early boot](/devices/models/beryl) | beryl | MT6991 | 2 |
| [realme GT Neo2 \(bitra, RMX3370, SM8250-AC / Snapdragon 870\)](/devices/models/bitra) | bitra | SM8250 | 1 |
| [Google Pixel 6a \(Tensor G1\)](/devices/models/bluejay) | bluejay | GS101 | 1 |
| [Google Pixel 3](/devices/models/blueline) | blueline | SDM845 | 1 |
| [Brave Ark tablet](/devices/models/braveark) | braveark | SM8635 | 1 |
| [OnePlus Pad Pro](/devices/models/caihong) | caihong | SM8650 | 3 |
| [Redmi Note 10 5G](/devices/models/camellia) | camellia | MT6833 | 1 |
| [Xiaomi 10 Ultra](/devices/models/cas) | cas | SM8250 | 2 |
| [Xiaomi Mi 9](/devices/models/cepheus) | cepheus | SM8150 | 4 |
| [OnePlus 5](/devices/models/cheeseburger) | cheeseburger | MSM8998 | 3 |
| [Xiaomi MIX 2](/devices/models/chiron) | chiron | MSM8998 | 2 |
| [Xiaomi Mi Pad 4 LTE](/devices/models/clover) | clover | SDM660 | 2 |
| [Xiaomi Mi 10 Pro \(cmi\) / SM8250](/devices/models/cmi) | cmi | SM8250 | 2 |
| [Xiaomi 12](/devices/models/cupid) | cupid | SM8450 | 2 |
| [Samsung Galaxy Note10 5G \(SM-N971N, d1x, Exynos 9825\), 12 GB / 256 GB](/devices/models/d1x) | d1x | exynos9825 | 1 |
| [Samsung Galaxy Note10+ 5G \(SM-N9760\)](/devices/models/d2xq) | d2xq | SM8150 | 1 |
| [Xiaomi 15](/devices/models/dada) | dada | SM8750 | 1 |
| [Xiaomi 15 \(dada, SM8750\) iOS 27.0.1 arm64e bring-up](/devices/models/dada-ios27) | dada-ios27 | SM8750 | 1 |
| [Redmi K80 Pro](/devices/models/dada2) | dada2 | SM8750 | 2 |
| [Xiaomi Pad 5 Pro 12.4 \(dagu\), China-region Wi-Fi model 22081281AC, SM8250-AC, iPadOS 17.7.11 / arm64 target](/devices/models/dagu) | dagu | SM8250-AC | 3 |
| [Redmi K80 Ultra](/devices/models/dali) | dali | MT6991 | 2 |
| [Redmi 9A](/devices/models/dandelion) | dandelion | MT6765 | 1 |
| [Huawei MatePad 11](/devices/models/dby-w09) | dby-w09 | SM8250 | 2 |
| [Xiaomi 15S Pro \(O2S, XRING O1\)](/devices/models/dijun) | dijun | XRING O1 | 2 |
| [Xiaomi Mi 8](/devices/models/dipper) | dipper | SDM845 | 1 |
| [Redmi K50 Ultra \(diting/SM8475\): UniXNU bring-up from the Pong baseline](/devices/models/diting) | diting | SM8475 | 5 |
| [realme GT6 RMX3800](/devices/models/divo) | divo | SM8650 | 1 |
| [Xiaomi Redmi Pad Pro \(dizi\); ruan unverified](/devices/models/dizi) | dizi | SM7435 | 2 |
| [OnePlus 13 CPH2653: iPhone iOS 16 source preparation](/devices/models/dodge) | dodge | SM8750 | 2 |
| [DroidVM guest \(crosvm on Gunyah\)](/devices/models/droidvm) | droidvm | crosvm-gunyah | 3 |
| [OnePlus 5T](/devices/models/dumpling) | dumpling | MSM8998 | 1 |
| [Rongyue E5](/devices/models/e5) | e5 | UMS9621 | 1 |
| [Lenovo Legion Y700 Gen 4](/devices/models/elden) | elden | SM8750P | 3 |
| [Xiaomi Pad 5 Pro Wi-Fi](/devices/models/elish) | elish | SM8250-AC | 4 |
| [OnePlus 6](/devices/models/enchilada) | enchilada | SDM845 | 5 |
| [Xiaomi Pad 5 Pro 5G](/devices/models/enuma) | enuma | SM8250, SM8250-AC | 3 |
| [OnePlus Pad 2 Pro](/devices/models/erhai) | erhai | SM8750 | 6 |
| [Rockchip RK3588 EVB10 V10](/devices/models/evb10) | evb10 | RK3588 | 1 |
| [OnePlus 15T](/devices/models/fairlady) | fairlady | SM8850 | 1 |
| [OnePlus 6T](/devices/models/fajita) | fajita | SDM845 | 2 |
| [LG V50 ThinQ \(LM-V500, flashlm\)](/devices/models/flashlm) | flashlm | SM8150 | 1 |
| [Xiaomi 13](/devices/models/fuxi) | fuxi | SM8550 | 25 |
| [Gree G0245D \(格力手机 / 色界\)](/devices/models/g0245d) | g0245d | msm8996 | 2 |
| [Gree G0345D \(格力手机 G3\)](/devices/models/g0345d) | g0345d | msm8996 | 1 |
| [Huawei MateBook E Go](/devices/models/gaokun3) | gaokun3 | SC8280XP | 2 |
| [Preliminary garnet bring-up; not bootable](/devices/models/garnet) | garnet | SM7435 | 1 |
| [Motorola Moto G 5G](/devices/models/gauguin) | gauguin | SM7225 | 1 |
| [Lenovo ThinkBook Plus Gen 5 Hybrid Tab \(TB610FU\)](/devices/models/gem) | gem | SM8475 | 1 |
| [Xiaomi Redmi Note 8 \(ginkgo, SM6125, Tianma NT36672A, 4GB/64GB eMMC\)](/devices/models/ginkgo) | ginkgo | SM6125 | 1 |
| [OnePlus Ace 5](/devices/models/giulia) | giulia | SM8650 | 2 |
| [Xiaomi Mi 9 SE](/devices/models/grus) | grus | SDM710 | 1 |
| [Samsung Galaxy Tab A7 10.4](/devices/models/gta4l) | gta4l | SM6115 | 3 |
| [Samsung Galaxy Tab A 10.1 \(2016\) LTE \(SM-T585\)](/devices/models/gtaxllte) | gtaxllte | Exynos 7870 | 1 |
| [Samsung Galaxy Tab S7 FE Wi-Fi \(SM-T733\)](/devices/models/gts7fewifi) | gts7fewifi | SM7325 | 1 |
| [Samsung Galaxy Tab S7+ Wi-Fi \(SM-T970, gts7xlwifi\): iPadOS desktop, 8 cores, GPU, touch, USB console, battery](/devices/models/gts7xlwifi) | gts7xlwifi | SM8250 | 2 |
| [Samsung Galaxy Tab S8 Wi-Fi \(SM-X700, gts8wifi\)](/devices/models/gts8wifi) | gts8wifi | SM8450 | 1 |
| [Samsung Galaxy Tab S9 Ultra 5G](/devices/models/gts9u) | gts9u | SM8550 | 1 |
| [Samsung Galaxy Tab S9 Ultra Wi-Fi](/devices/models/gts9uwifi) | gts9uwifi | SM8550 | 1 |
| [OnePlus 7 Pro](/devices/models/guacamole) | guacamole | SM8150 | 1 |
| [Motorola Moto G9 Play](/devices/models/guamp) | guamp | SM6115 | 1 |
| [BBK S5](/devices/models/h7000) | h7000 | SDM660 | 1 |
| [Motorola Moto E32 \(XT2227-1\), Unisoc UMS9230 / Tiger T606](/devices/models/hawaii) | hawaii | UMS9230 | 1 |
| [Redmi K40 Pro](/devices/models/haydn) | haydn | SM8350 | 3 |
| [Samsung Galaxy S7 Edge](/devices/models/hero2lte) | hero2lte | Exynos 8890 | 1 |
| [OnePlus 7T Pro \(HD1910/HD1911/HD1913\)](/devices/models/hotdog) | hotdog | SM8150 | 1 |
| [Xiaomi 14](/devices/models/houji) | houji | SM8650 | 5 |
| [OnePlus Ace 5 Pro](/devices/models/hummer) | hummer | SM8750 | 2 |
| [OnePlus Pad 3 Pro \(OPD2513 / OP6547L1, SM8850P, 12 GB RAM, 256 GB SAMSUNG UFS, 3392x2400\) \[12GB+256GB adaptation\]](/devices/models/iceland) | iceland | SM8850P | 3 |
| [OnePlus 15 \(Infiniti, SM8850 / Canoe\) — hardware source preview](/devices/models/infiniti) | infiniti | SM8850 | 1 |
| [OnePlus 8 \(instantnoodle / IN2010, SM8250 kona, Adreno 650, QCA6390 Wi-Fi/BT, 1080x2400 panel, A/B slots\): UniXNU with the self-built Kebab kernel patch stack o](/devices/models/instantnoodle) | instantnoodle | SM8250 | 1 |
| [OnePlus 8 Pro](/devices/models/instantnoodlep) | instantnoodlep | SM8250 | 3 |
| [Xiaomi 13 Ultra](/devices/models/ishtar) | ishtar | SM8550 | 3 |
| [Lenovo Tab P11 \(TB-J606F\)](/devices/models/j606f) | j606f | SM6115 | 1 |
| [Lenovo Xiaoxin Pad Pro 2021](/devices/models/j716f) | j716f | SM8250 | 2 |
| [Xiaomi Pad 7 Ultra O80 12 GiB - host validation only](/devices/models/jinghu) | jinghu | XRING O1 | 2 |
| [Huawei nova 9 SE \(JLN-AL00, SM6225\)](/devices/models/jln) | jln | SM6225 | 1 |
| [LG V35 ThinQ](/devices/models/judyp) | judyp | SDM845 | 1 |
| [OnePlus 8T](/devices/models/kebab) | kebab | SM8250 | 3 |
| [Xiaomi Redmi Note 3 \(Kenzo\) Snapdragon 650](/devices/models/kenzo) | kenzo | MSM8956 | 1 |
| [Google Pixel 9 Pro XL](/devices/models/komodo) | komodo | zumapro | 1 |
| [OnePlus Ace 6](/devices/models/ktm) | ktm | SM8750 | 1 |
| [realme GT8 Pro \(lafa\) RMX5200: UniXNU bring-up](/devices/models/lafa) | lafa | SM8850 | 1 |
| [Dell Latitude 7455 \(Snapdragon X Elite X1E-80-100, Adreno X1-85\): native EL1 4 KiB macOS 27.3 bring-up via stock ARM64 UEFI](/devices/models/latitude-7455) | latitude-7455 | X1E-80-100 | 1 |
| [Xiaomi Redmi Note 7 \(eMMC, 4 GB DRAM, 1080x2340 panel\)](/devices/models/lavender) | lavender | SDM660 | 1 |
| [OnePlus 9R](/devices/models/lemonades) | lemonades | SM8250 | 1 |
| [Xiaomi Pad 6 Pro](/devices/models/liuqin) | liuqin | SM8475 | 10 |
| [Redmi K30 Pro Zoom Edition](/devices/models/lmipro) | lmipro | SM8250 | 2 |
| [Microsoft Lumia 950](/devices/models/lumia950) | lumia950 | MSM8992 | 4 |
| [Xiaomi Civi 5 Pro](/devices/models/luming) | luming | SM8735 | 2 |
| [Meizu 20 Classic](/devices/models/m2381) | m2381 | SM8550 | 2 |
| [Meizu 21 Note \(M468Q\): macOS 27.3 through UniXNU on a Mu-Silicium UEFI; Flyme stays on slot a](/devices/models/m2468) | m2468 | SM8550 | 1 |
| [Meizu 22 \(M2582, SM8735 Tuna, Adreno 825\)](/devices/models/m2582) | m2582 | SM8735 | 1 |
| [Xiaomi 18 Pro Max, offline hardware survey](/devices/models/madrid) | madrid | SM8975 | 2 |
| [POCO X7 / Redmi Note 14 Pro 5G](/devices/models/malachite) | malachite | MT6878 | 1 |
| [Redmi Note 12 Turbo / POCO F5](/devices/models/marble) | marble | SM7475 | 5 |
| [Meizu 15 \(M8810, eMMC, 4 GB DRAM, 1080x1920 AMOLED panel\)](/devices/models/meizu15) | meizu15 | SDM660 | 1 |
| [Meizu 21 \(M461Q\)](/devices/models/meizu21) | meizu21 | SM8650 | 3 |
| [Xiaomi Redmi Note 9](/devices/models/merlinx) | merlinx | MT6768 | 2 |
| [LG G8X ThinQ \(LM-G850, mh2lm\)](/devices/models/mh2lm) | mh2lm | SM8150 | 1 |
| [Xiaomi Redmi Note 9S / 9 Pro / Note 10 Lite / POCO M2 Pro](/devices/models/miatoll) | miatoll | SM7125 | 1 |
| [Xiaomi Book S 12.4 \(Snapdragon 8cx Gen 2 / SC8180XP, ARMv8.2-A\) native ARM64 UEFI USB-only macOS 27.3 bring-up](/devices/models/mibooks124) | mibooks124 | SC8180X | 1 |
| [Redmi K80 Pro](/devices/models/miro) | miro | SM8750 | 2 |
| [Redmi K60 \(mondrian/SM8475\): UniXNU UEFI bring-up](/devices/models/mondrian) | mondrian | SM8475 | 7 |
| [Xiaomi Redmi K40S \(munch, 22021211RC\)](/devices/models/munch) | munch | SM8250 | 4 |
| [Xiaomi Pad 7 Pro](/devices/models/muyu) | muyu | SM8635 | 6 |
| [Redmi K90 Pro Max / Poco F8 Ultra](/devices/models/myron) | myron | SM8850 | 2 |
| [Xiaomi Pad 5](/devices/models/nabu) | nabu | SM8150 | 10 |
| [Motorola Moto Z2 Force](/devices/models/nash) | nash | MSM8998 | 1 |
| [OnePlus 10 Pro 5G](/devices/models/negroni) | negroni | SM8450 | 1 |
| [Xiaomi 17 Ultra](/devices/models/nezha) | nezha | SM8850 | 1 |
| [MOTO Edge S \(XT2125-4\) / SM8250-AC UniXNU bring-up](/devices/models/nio) | nio | SM8250 | 1 |
| [nubia Pad Pro \(NT01 / PQ83P02 / qvanise, SM8650\)](/devices/models/nt01) | nt01 | SM8650 | 1 |
| [Xiaomi 13 Pro](/devices/models/nuwa) | nuwa | SM8550 | 6 |
| [ZTE Nubia Z60 Ultra](/devices/models/nx721j) | nx721j | Pineapple | 1 |
| [Nubia RedMagic 8 Pro / 8 Pro+](/devices/models/nx729j) | nx729j | SM8550 | 2 |
| [nubia RedMagic 9 Pro / 9 Pro+ / 9S Pro / 9S Pro+ \(NX769J\)](/devices/models/nx769j) | nx769j | SM8650 | 3 |
| [Xiaomi Mi MIX 4 \(odin, Snapdragon 888+ / SM8350\)](/devices/models/odin) | odin | SM8350 | 3 |
| [AYN Odin 3 \(Dragonwing Q8, SM8750\), 16 GiB](/devices/models/odin3) | odin3 | SM8750 | 1 |
| [Xiaomi Redmi 7 / Redmi Y3 \(onclite\), Qualcomm MSM8953 Snapdragon 632, 3 GiB RAM](/devices/models/onclite) | onclite | MSM8953 | 1 |
| [OnePlus 13T](/devices/models/oneplus13t) | oneplus13t | SM8750 | 2 |
| [Redmi Turbo 4 Pro](/devices/models/onyx) | onyx | SM8735 | 2 |
| [OnePlus Pad Pro OPD2404 / OP5D77L1, native 16 KiB macOS port](/devices/models/opd2404) | opd2404 | SM8650 | 3 |
| [OPPO Pad 5 Pro \(OPD2511, OP6546L1, canoe\): UniXNU bring-up](/devices/models/opd2511) | opd2511 | SM8850P | 2 |
| [OPPO Pad mini 5G \(OPD2515, SM8845P / Alor\)](/devices/models/opd2515) | opd2515 | SM8845 | 3 |
| [Orange Pi 5 Plus \(RK3588, 8 GB, SD only, HDMI only\)](/devices/models/opi5plus) | opi5plus | RK3588 | 1 |
| [Orange Pi 5 \(Rockchip RK3588S\)](/devices/models/orangepi5) | orangepi5 | RK3588 | 1 |
| [Xiaomi 17 Pro](/devices/models/pandora) | pandora | SM8850 | 2 |
| [Google Pixel 7 \(Tensor G2\)](/devices/models/panther) | panther | gs201 | 1 |
| [OPPO A5 \(PBAM00 / Qualcomm SDM450, 8x Cortex-A53, 4 GiB RAM\)](/devices/models/pbam00) | pbam00 | SDM450 | 1 |
| [OPPO Reno Ace \(PCLM10 / Project 19081, Snapdragon 855+ SM8150-AC\)](/devices/models/pclm10) | pclm10 | SM8150 | 1 |
| [vivo iQOO Neo 855 \(V1936A, PD1936\), SM8150 v2, 1080x2340 AMOLED @62Hz, UFS 3.x](/devices/models/pd1936) | pd1936 | SM8150 | 1 |
| [vivo iQOO 7 V2049A early XNU bring-up](/devices/models/pd2049) | pd2049 | SM8350 | 1 |
| [iQOO Neo8 \(PD2301, SM8475\): UniXNU bring-up derived from Pong/zizhan](/devices/models/pd2301) | pd2301 | SM8475 | 1 |
| [Sony Xperia 1 II](/devices/models/pdx203) | pdx203 | SM8250 | 2 |
| [Sony XQ-DQ72 / PDX-234: Android-preserving UEFI candidate, menu/root deployment not yet qualified](/devices/models/pdx234) | pdx234 | SM8550 | 1 |
| [Motorola moto g53 5G \(XT2335, SM4350 holi\): iOS 26 without PAC](/devices/models/penang) | penang | SM4350 | 1 |
| [Redmi Turbo 3 / Poco F6](/devices/models/peridot) | peridot | SM8635 | 6 |
| [Xiaomi Mi MIX 3 Palace Museum Edition \(perseus\), SDM845, 10 GB RAM, 1080x2340](/devices/models/perseus) | perseus | SDM845 | 1 |
| [OnePlus Ace Pro \(PGP110/SM8475\): UniXNU bring-up](/devices/models/pgp110) | pgp110 | SM8475 | 1 |
| [OPPO Find X7 Ultra \(PHY120\)](/devices/models/phy120) | phy120 | SM8650 | 1 |
| [Xiaomi Pad 8 Pro](/devices/models/piano) | piano | SM8750 | 5 |
| [Redmi K30 5G](/devices/models/picasso) | picasso | SM7250 | 9 |
| [Xiaomi Pad 6](/devices/models/pipa) | pipa | SM8250 | 8 |
| [OnePlus Ace 3 \(PJE110\)](/devices/models/pje110) | pje110 |  | 1 |
| [OPPO Reno11 5G \(PJH110, MediaTek MT6896 / Dimensity 8200\) UniXNU bring-up](/devices/models/pjh110) | pjh110 | MT6896 | 1 |
| [HUAWEI MateBook E 2019 \(SDM850\)](/devices/models/planck) | planck | SDM845 | 1 |
| [OPPO Find X9 Ultra](/devices/models/pma120) | pma120 | SM8850 | 1 |
| [Microsoft Surface Pro X \(poipu, SQ1/SQ2 SC8180X ARMv8.2-A, Adreno 680.1\) native UEFI bare-metal macOS 27.3](/devices/models/poipu) | poipu | SC8180X | 1 |
| [Xiaomi Mi MIX 2S](/devices/models/polaris) | polaris | SDM845 | 4 |
| [Nothing Phone \(2\)](/devices/models/pong) | pong | SM8250, SM8475 | 6 |
| [Xiaomi 12X \(psyche, 2112123AC / 2112123AG\)](/devices/models/psyche) | psyche | SM8250 | 1 |
| [Xiaomi 17 \(pudding, qcom,canoe, SM8850\)](/devices/models/pudding) | pudding | SM8850 | 1 |
| [Xiaomi Mi 9 Lite](/devices/models/pyxis) | pyxis | SDM710 | 1 |
| [Galaxy Z Fold3](/devices/models/q2q) | q2q | SM8350 | 1 |
| [QEMU virt](/devices/models/qemu) | qemu | QEMU virt | 2 |
| [OPPO R11](/devices/models/r11) | r11 | SDM660 | 2 |
| [Samsung Galaxy S20 FE](/devices/models/r8q) | r8q | SM8250 | 1 |
| [Redmi K20 Pro / Mi 9T Pro](/devices/models/raphael) | raphael | SM8150 | 7 |
| [realme X \(RMX1901\), Snapdragon 710, 2x Cortex-A75 + 6x Cortex-A55](/devices/models/rmx1901) | rmx1901 | SDM710 | 1 |
| [Realme 5 Pro](/devices/models/rmx1971) | rmx1971 | SDM710 | 1 |
| [realme GT2 Master Explorer \(RMX3551\): UniXNU UEFI bring-up](/devices/models/rmx3551) | rmx3551 | SM8475 | 1 |
| [realme GT5 240W \(RMX3823\), kalama, 24 GiB, 1240x2772 AMOLED](/devices/models/rmx3823) | rmx3823 | SM8550 | 1 |
| [Redmi Turbo 4 / POCO X7 Pro \(rodin\): Dimensity 8400-Ultra, 8/12/16 GiB LPDDR5X, 6.67" AMOLED 1220x2712, UFS](/devices/models/rodin) | rodin | MT6899, mt6899 | 2 |
| [Xiaomi Redmi K70 Ultra \(rothko, MediaTek Dimensity 9300\)](/devices/models/rothko) | rothko | MT6989 | 2 |
| [Xiaomi Redmi Note 12 Pro 5G \(ruby, MediaTek Dimensity 1080 / MT6877\)](/devices/models/ruby) | ruby | MT6877 | 1 |
| [Xiaomi MIX Flip](/devices/models/ruyi) | ruyi | SM8650 | 4 |
| [Xiaomi Mi 6](/devices/models/sagit) | sagit | MSM8998 | 3 |
| [OnePlus 11 5G CPH2451](/devices/models/salami) | salami | SM8550 | 1 |
| [Xiaomi Pad 6S Pro](/devices/models/sheng) | sheng (community) | SM8550 | 64 |
| [Xiaomi Pad 6S Pro \(macOS\)](/devices/models/sheng-macos) | sheng-macos | SM8550 | 1 |
| [Xiaomi 14 Pro 23116PN5BC](/devices/models/shennong) | shennong | SM8650 | 4 |
| [Xiaomi Mi 8 SE](/devices/models/sirius) | sirius | SDM710 | 4 |
| [Samsung Galaxy Tab S7+ Wi-Fi \(SM-T970, gts7xlwifi\), single-core platform bootstrap](/devices/models/sm-t970) | sm-t970 | SM8250 | 1 |
| [Redmi K60 Pro \(socrates\) SM8550 bring-up](/devices/models/socrates) | socrates | SM8550 | 2 |
| [REDMI K100 Pro Max \(songyuan, SM8850 Canoe\)](/devices/models/songyuan) | songyuan | SM8850 | 4 |
| [Xiaomi 11 Ultra \(M2102K1C, SM8350/Lahaina, 12 GB RAM, 1440x3200\)](/devices/models/star) | star | SM8350 | 1 |
| [Samsung Galaxy S9 \(starlte, SM-G960F, Exynos 9810\): HakiOS, iOS 16.5 on XNU; not built on the UniXNU tree](/devices/models/starlte) | starlte | Exynos 9810 | 1 |
| [Redmi Note 10 Pro](/devices/models/sweet) | sweet | SM7150 | 2 |
| [Unisoc UMS512 / T610YP](/devices/models/t610yp) | t610yp | unisoc-ums512-sharkl5pro-t610yp | 1 |
| [Lenovo Xiaoxin Pad 2022](/devices/models/tb128fu) | tb128fu | SM6225 | 2 |
| [Lenovo Legion Y700 Gen 3 \(2025 / TB321FU / kirby\), SM8650P \(PineappleP v2\), Adreno 750v2 \(0x43051401\), 16GB RAM, 512GB UFS 4.0](/devices/models/tb321fu) | tb321fu | SM8650 | 6 |
| [Lenovo Legion Tab Y700 Gen 4 \(TB322FC / elden, SM8750P\): clean-room macOS 27.3 bring-up](/devices/models/tb322fc) | tb322fc | SM8750P | 2 |
| [Lenovo Xiaoxin Pad 12.1 \(2025\), Lenovo TB365FC \(board cava\_prc\_consumer\_wifi\)](/devices/models/tb365fc) | tb365fc | MT6835 | 1 |
| [Lenovo Xiaoxin Pad Pro 12.7 \(2023\) / TB371FC](/devices/models/tb371fc) | tb371fc | SM8250 | 1 |
| [Lenovo TB375FC \(MT6897 / MT8792\)](/devices/models/tb375fc) | tb375fc | MT6897, mt6897 | 3 |
| [Lenovo Xiaoxin Pad Pro 13 \(TB376FC\)](/devices/models/tb376fc) | tb376fc | SM8735P | 1 |
| [Lenovo TB520FU \(lapis, SM8650\): clean Format 2 macOS 27.3 bring-up](/devices/models/tb520fu) | tb520fu | SM8650 | 1 |
| [Lenovo Xiaoxin Pad Pro GT \(TB710FU\)](/devices/models/tb710fu) | tb710fu | SM8650, SM8650Q-AB | 3 |
| [Lenovo Legion Y700 \(TB-9707F\), SM8250-AB, 8.8in 2560x1600 LCD](/devices/models/tb9707f) | tb9707f | SM8250 | 1 |
| [Xiaomi 12S Ultra \(thor\): UniXNU UEFI bring-up](/devices/models/thor) | thor | SM8475 | 1 |
| [Xiaomi Mi 10S](/devices/models/thyme) | thyme | SM8250 | 2 |
| [Motorola moto s30 pro](/devices/models/tundra) | tundra | SM8350 | 1 |
| [REDMI K Pad — single-core XNU early boot](/devices/models/turner) | turner | MT6991 | 1 |
| [OnePlus Ace 2 / 11R](/devices/models/udon) | udon | SM8475 | 1 |
| [Xiaomi Pad 7 / POCO Pad X1](/devices/models/uke) | uke | SM7675, SM8635 | 9 |
| [Xiaomi Mi 10](/devices/models/umi) | umi | SM8250 | 5 |
| [Xiaomi 12S Pro \(unicorn, SM8475\): UniXNU UEFI bring-up](/devices/models/unicorn) | unicorn | SM8475 | 2 |
| [Unisoc devices](/devices/models/unisoc) | unisoc | Unisoc | 1 |
| [Build configuration \(device unspecified\)](/devices/models/unixnu-build) | unixnu-build | build tree | 1 |
| [Xiaomi Mi 11 M2011K2C: single-CPU platform bring-up](/devices/models/venus) | venus | SM8350 | 1 |
| [Redmi K70](/devices/models/vermeer) | vermeer | SM8550 | 8 |
| [Xiaomi 11T Pro \(vili, 2107113SG\), SM8350 / Snapdragon 888](/devices/models/vili) | vili | SM8350 | 1 |
| [Xiaomi Redmi 5 Plus \(vince, Snapdragon 625, 8x Cortex-A53\)](/devices/models/vince) | vince | MSM8953 | 1 |
| [Xiaomi Pad 7S Pro \(O81A, XRING O1\)](/devices/models/violin) | violin | XRING O1 | 2 |
| [Xiaomi Mi 6X \(2018\)](/devices/models/wayne) | wayne | SDM660 | 2 |
| [Xiaomi Redmi Note 5](/devices/models/whyred) | whyred | SDM636 | 1 |
| [Lenovo Legion Y700 Wuji \(TB324ZC, qcom,canoe, SM8850, 12 GiB\)](/devices/models/wuji) | wuji | SM8850 | 2 |
| [Samsung Galaxy S20 5G \(SM-G981B\): experimental iOS 27 port \(iPhone 14 Pro identity\)](/devices/models/x1s) | x1s | Exynos990 | 1 |
| [OPPO Find X9](/devices/models/x9) | x9 | MT6993 | 1 |
| [Xiaomi 15 Ultra native arm64e kernel bring-up](/devices/models/xuanyuan) | xuanyuan | SM8750 | 1 |
| [Xiaomi Redmi Pad SE 11"](/devices/models/xun) | xun | SM6225 | 1 |
| [Samsung Galaxy S20+ 5G \(SM-G9860, y2q\) / SM8250 UniXNU bring-up](/devices/models/y2q) | y2q | SM8250 | 1 |
| [Lenovo Yoga Slim 7x \(Snapdragon X Elite X1E-78-100, Adreno X1-85\): native EL1 4 KiB macOS 27.3 bring-up via stock ARM64 UEFI](/devices/models/yoga-slim7x) | yoga-slim7x | X1E-78-100 | 1 |
| [Xiaomi Pad 6 Max 14](/devices/models/yudi) | yudi | SM8475 | 1 |
| [Redmi Pad format-2 qualification candidate; boot Mu and cust UniXNU must remain separate](/devices/models/yunluo) | yunluo | MT6789 | 1 |
| [ASUS Zenbook A14 UX3407QA \(Snapdragon X Plus X1P42100, Adreno X1-45\)](/devices/models/zenbook-a14) | zenbook-a14 | X1P42100 | 1 |
| [Microsoft Surface Duo 2](/devices/models/zeta) | zeta | SM8350 | 1 |
| [Xiaomi 12 Pro](/devices/models/zeus) | zeus | SM8450 | 1 |
| [Xiaomi MIX Fold 2 \(zizhan, SM8475\): UniXNU bring-up derived from Pong](/devices/models/zizhan) | zizhan | SM8475 | 1 |
| [Redmi K80](/devices/models/zorn) | zorn | SM8650 | 1 |

## Maintain device records {#adding-a-device}

Publish device configuration and records using the [record guide](/porting/records#publishing-and-reuse).
