package app.microseasons

/** One of the four seasons. */
enum class Season(val kanji: String, val english: String) {
    SPRING("春", "Spring"),
    SUMMER("夏", "Summer"),
    AUTUMN("秋", "Autumn"),
    WINTER("冬", "Winter"),
}

/** One of the 24 solar terms (sekki). Each lasts about 15 days and holds three kō. */
data class Sekki(
    val index: Int,          // 0..23, starting at Risshun
    val kanji: String,
    val romaji: String,
    val english: String,
) {
    val season: Season get() = Season.entries[index / 6]
}

/** One of the 72 microseasons (kō). Each lasts about 5 days. */
data class Ko(
    val index: Int,          // 0..71, starting at the first kō of Risshun
    val kanji: String,
    val romaji: String,
    val english: String,
) {
    val number: Int get() = index + 1
    val sekki: Sekki get() = Seasons.sekki[index / 3]
}

/**
 * The traditional names as revised by Shibukawa Shunkai (1685).
 * Readings vary between sources; these follow common modern usage.
 */
object Seasons {

    val sekki: List<Sekki> = listOf(
        Triple("立春", "Risshun", "Beginning of spring"),
        Triple("雨水", "Usui", "Rainwater"),
        Triple("啓蟄", "Keichitsu", "Insects awaken"),
        Triple("春分", "Shunbun", "Spring equinox"),
        Triple("清明", "Seimei", "Pure and clear"),
        Triple("穀雨", "Kokuu", "Grain rain"),
        Triple("立夏", "Rikka", "Beginning of summer"),
        Triple("小満", "Shōman", "Lesser ripening"),
        Triple("芒種", "Bōshu", "Grain in ear"),
        Triple("夏至", "Geshi", "Summer solstice"),
        Triple("小暑", "Shōsho", "Lesser heat"),
        Triple("大暑", "Taisho", "Greater heat"),
        Triple("立秋", "Risshū", "Beginning of autumn"),
        Triple("処暑", "Shosho", "Heat recedes"),
        Triple("白露", "Hakuro", "White dew"),
        Triple("秋分", "Shūbun", "Autumn equinox"),
        Triple("寒露", "Kanro", "Cold dew"),
        Triple("霜降", "Sōkō", "Frost descends"),
        Triple("立冬", "Rittō", "Beginning of winter"),
        Triple("小雪", "Shōsetsu", "Lesser snow"),
        Triple("大雪", "Taisetsu", "Greater snow"),
        Triple("冬至", "Tōji", "Winter solstice"),
        Triple("小寒", "Shōkan", "Lesser cold"),
        Triple("大寒", "Daikan", "Greater cold"),
    ).mapIndexed { i, (k, r, e) -> Sekki(i, k, r, e) }

    val ko: List<Ko> = listOf(
        // 立春 Risshun
        Triple("東風解凍", "Harukaze kōri o toku", "East wind melts the ice"),
        Triple("黄鶯睍睆", "Kōō kenkan su", "Bush warblers sing in the mountains"),
        Triple("魚上氷", "Uo kōri o izuru", "Fish rise up through the ice"),
        // 雨水 Usui
        Triple("土脉潤起", "Tsuchi no shō uruoi okoru", "Rain moistens the soil"),
        Triple("霞始靆", "Kasumi hajimete tanabiku", "Mist begins to linger"),
        Triple("草木萌動", "Sōmoku mebae izuru", "Grass and trees sprout"),
        // 啓蟄 Keichitsu
        Triple("蟄虫啓戸", "Sugomori mushito o hiraku", "Hibernating insects open their doors"),
        Triple("桃始笑", "Momo hajimete saku", "First peach blossoms"),
        Triple("菜虫化蝶", "Namushi chō to naru", "Caterpillars become butterflies"),
        // 春分 Shunbun
        Triple("雀始巣", "Suzume hajimete sukū", "Sparrows begin to nest"),
        Triple("櫻始開", "Sakura hajimete saku", "First cherry blossoms"),
        Triple("雷乃発声", "Kaminari sunawachi koe o hassu", "Distant thunder sounds"),
        // 清明 Seimei
        Triple("玄鳥至", "Tsubame kitaru", "Swallows return"),
        Triple("鴻雁北", "Kōgan kaeru", "Wild geese fly north"),
        Triple("虹始見", "Niji hajimete arawaru", "First rainbows appear"),
        // 穀雨 Kokuu
        Triple("葭始生", "Ashi hajimete shōzu", "First reeds sprout"),
        Triple("霜止出苗", "Shimo yamite nae izuru", "Frost ends, rice seedlings grow"),
        Triple("牡丹華", "Botan hana saku", "Peonies bloom"),
        // 立夏 Rikka
        Triple("蛙始鳴", "Kawazu hajimete naku", "Frogs begin to sing"),
        Triple("蚯蚓出", "Mimizu izuru", "Earthworms surface"),
        Triple("竹笋生", "Takenoko shōzu", "Bamboo shoots sprout"),
        // 小満 Shōman
        Triple("蚕起食桑", "Kaiko okite kuwa o hamu", "Silkworms feast on mulberry"),
        Triple("紅花栄", "Benibana sakau", "Safflowers bloom"),
        Triple("麦秋至", "Mugi no toki itaru", "Wheat ripens for harvest"),
        // 芒種 Bōshu
        Triple("蟷螂生", "Kamakiri shōzu", "Praying mantises hatch"),
        Triple("腐草為螢", "Kusaretaru kusa hotaru to naru", "Rotting grass becomes fireflies"),
        Triple("梅子黄", "Ume no mi kibamu", "Plums turn yellow"),
        // 夏至 Geshi
        Triple("乃東枯", "Natsukarekusa karuru", "Self-heal withers"),
        Triple("菖蒲華", "Ayame hana saku", "Irises bloom"),
        Triple("半夏生", "Hange shōzu", "Crow-dipper sprouts"),
        // 小暑 Shōsho
        Triple("温風至", "Atsukaze itaru", "Warm winds blow"),
        Triple("蓮始開", "Hasu hajimete hiraku", "First lotus blossoms"),
        Triple("鷹乃学習", "Taka sunawachi waza o narau", "Young hawks learn to fly"),
        // 大暑 Taisho
        Triple("桐始結花", "Kiri hajimete hana o musubu", "Paulownia trees set seed"),
        Triple("土潤溽暑", "Tsuchi uruōte mushi atsushi", "Damp earth, humid heat"),
        Triple("大雨時行", "Taiu tokidoki furu", "Heavy rains fall now and then"),
        // 立秋 Risshū
        Triple("涼風至", "Suzukaze itaru", "Cool winds blow"),
        Triple("寒蝉鳴", "Higurashi naku", "Evening cicadas sing"),
        Triple("蒙霧升降", "Fukaki kiri matō", "Thick fog descends"),
        // 処暑 Shosho
        Triple("綿柎開", "Wata no hana shibe hiraku", "Cotton bolls open"),
        Triple("天地始粛", "Tenchi hajimete samushi", "Heaven and earth begin to cool"),
        Triple("禾乃登", "Kokumono sunawachi minoru", "Rice ripens"),
        // 白露 Hakuro
        Triple("草露白", "Kusa no tsuyu shiroshi", "Dew glistens white on grass"),
        Triple("鶺鴒鳴", "Sekirei naku", "Wagtails sing"),
        Triple("玄鳥去", "Tsubame saru", "Swallows leave"),
        // 秋分 Shūbun
        Triple("雷乃収声", "Kaminari sunawachi koe o osamu", "Thunder falls silent"),
        Triple("蟄虫坏戸", "Mushi kakurete to o fusagu", "Insects seal their burrows"),
        Triple("水始涸", "Mizu hajimete karuru", "Fields are drained"),
        // 寒露 Kanro
        Triple("鴻雁来", "Kōgan kitaru", "Wild geese return"),
        Triple("菊花開", "Kiku no hana hiraku", "Chrysanthemums bloom"),
        Triple("蟋蟀在戸", "Kirigirisu to ni ari", "Crickets chirp by the door"),
        // 霜降 Sōkō
        Triple("霜始降", "Shimo hajimete furu", "First frost"),
        Triple("霎時施", "Kosame tokidoki furu", "Light rains fall now and then"),
        Triple("楓蔦黄", "Momiji tsuta kibamu", "Maples and ivy turn yellow"),
        // 立冬 Rittō
        Triple("山茶始開", "Tsubaki hajimete hiraku", "Camellias begin to bloom"),
        Triple("地始凍", "Chi hajimete kōru", "The land begins to freeze"),
        Triple("金盞香", "Kinsenka saku", "Daffodils bloom"),
        // 小雪 Shōsetsu
        Triple("虹蔵不見", "Niji kakurete miezu", "Rainbows hide"),
        Triple("朔風払葉", "Kitakaze konoha o harau", "North wind strips the leaves"),
        Triple("橘始黄", "Tachibana hajimete kibamu", "Tachibana citrus turns yellow"),
        // 大雪 Taisetsu
        Triple("閉塞成冬", "Sora samuku fuyu to naru", "Cold sets in, winter begins"),
        Triple("熊蟄穴", "Kuma ana ni komoru", "Bears retreat to their dens"),
        Triple("鱖魚群", "Sake no uo muragaru", "Salmon gather and swim upstream"),
        // 冬至 Tōji
        Triple("乃東生", "Natsukarekusa shōzu", "Self-heal sprouts"),
        Triple("麋角解", "Sawashika no tsuno otsuru", "Deer shed their antlers"),
        Triple("雪下出麦", "Yuki watarite mugi nobiru", "Wheat sprouts under the snow"),
        // 小寒 Shōkan
        Triple("芹乃栄", "Seri sunawachi sakau", "Parsley flourishes"),
        Triple("水泉動", "Shimizu atataka o fukumu", "Springs thaw"),
        Triple("雉始雊", "Kiji hajimete naku", "Pheasants begin to call"),
        // 大寒 Daikan
        Triple("款冬華", "Fuki no hana saku", "Butterburs bud"),
        Triple("水沢腹堅", "Sawamizu kōri tsumeru", "Ice thickens on streams"),
        Triple("鶏始乳", "Niwatori hajimete toya ni tsuku", "Hens begin to lay"),
    ).mapIndexed { i, (k, r, e) -> Ko(i, k, r, e) }

    init {
        check(sekki.size == 24) { "Expected 24 sekki" }
        check(ko.size == 72) { "Expected 72 kō" }
    }
}
