# Монгол Localization Toolkit

`mnloc` нь JSON болон locale баганатай CSV орчуулгын файлыг зөвхөн уншиж шалгах командын мөрийн хэрэгсэл юм. Мөрийн түлхүүр, дутуу орчуулга, placeholder, энгийн markup болон Unicode асуудлыг илрүүлнэ. Файлыг автоматаар өөрчлөхгүй.

Python 3.11+ шаардлагатай. Runtime нэмэлт сан ашиглахгүй.

```powershell
py -m pip install mongolian-localization-toolkit
mnloc --help
mnloc validate examples/source.json examples/mn.json --locale mn
mnloc coverage examples/source.json examples/mn.json
```

Эвдэрсэн жишээг шалгах:

```powershell
mnloc validate examples/source.json examples/broken-mn.json --locale mn
```

Энэ жишээнд `welcome` түлхүүрийн `{name}` placeholder орхигдсон тул алдаа гарна. Орчуулгад `{name}`-ийг буцааж нэмээд командыг дахин ажиллуулбал шалгалт цэвэр гарна.

CSV жишээ нь Godot төслүүдэд түгээмэл `keys,en` эх сурвалж болон `keys,mn` орчуулгын баганы хэлбэрийг харуулна:

```powershell
mnloc validate examples/godot-source.csv examples/godot-mn.csv --locale mn --source-locale en
```

Нэг файлд locale багануудтай Godot-style хүснэгтийг ч шалгаж болно:

```powershell
mnloc validate examples/godot-table.csv examples/godot-table.csv --locale mn --source-locale en
```

Эдгээр нь CSV форматын синтетик жишээ; Godot engine import өөрөө шалгагдаагүй. Хэрэгсэл одоогоор Монгол, Казах, Украин, Орос, Кыргыз, Япон, Солонгос, хялбаршуулсан Хятад хэлний (`zh-Hans`) бүтэц/Unicode профайлтай. Хэлний утга, font glyph болон найруулгын зөв эсэхийг автоматаар дүгнэхгүй.

Дэлгэрэнгүй хэрэглээ, хязгаарлалт болон API-г англи [README.md](README.md) ба [docs](docs/)-оос үзнэ үү. [MIT лиценз](LICENSE).

