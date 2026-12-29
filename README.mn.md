# Монгол Localization Toolkit

`mnloc` нь JSON болон locale баганатай CSV орчуулгын файлыг зөвхөн уншиж шалгах командын мөрийн хэрэгсэл юм. Мөрийн түлхүүр, дутуу орчуулга, placeholder, энгийн markup болон Unicode асуудлыг илрүүлнэ. Файлыг автоматаар өөрчлөхгүй.

Python 3.11+ шаардлагатай. Runtime нэмэлт сан ашиглахгүй.
PyPI-д хараахан нийтлээгүй тул GitHub release-ийн SHA-256 нь баталгаажсан v0.1.0 wheel-ийг ашиглана:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-index --no-deps "https://github.com/KaZu-2K/mongolian-localization-toolkit/releases/download/v0.1.0/mongolian_localization_toolkit-0.1.0-py3-none-any.whl#sha256=4d3bed8ebff96a36aed7989907d13d27ad5c4d2a9247b14e34f38d20cc04a537"
.\.venv\Scripts\mnloc.exe --help
.\.venv\Scripts\mnloc.exe validate examples/source.json examples/mn.json --locale mn
.\.venv\Scripts\mnloc.exe coverage examples/source.json examples/mn.json
```

Эвдэрсэн жишээг шалгах:

```powershell
.\.venv\Scripts\mnloc.exe validate examples/source.json examples/broken-mn.json --locale mn
```

Энэ жишээнд `welcome` түлхүүрийн `{name}` placeholder орхигдсон тул алдаа гарна. Орчуулгад `{name}`-ийг буцааж нэмээд командыг дахин ажиллуулбал шалгалт цэвэр гарна.

CSV жишээ нь Godot төслүүдэд түгээмэл `keys,en` эх сурвалж болон `keys,mn` орчуулгын баганы хэлбэрийг харуулна:

```powershell
.\.venv\Scripts\mnloc.exe validate examples/godot-source.csv examples/godot-mn.csv --locale mn --source-locale en
```

Нэг файлд locale багануудтай Godot-style хүснэгтийг ч шалгаж болно:

```powershell
.\.venv\Scripts\mnloc.exe validate examples/godot-table.csv examples/godot-table.csv --locale mn --source-locale en
```

Эдгээр нь CSV форматын синтетик жишээ; Godot engine import өөрөө шалгагдаагүй. Хэрэгсэл одоогоор Монгол, Казах, Украин, Орос, Кыргыз, Япон, Солонгос, хялбаршуулсан Хятад хэлний (`zh-Hans`) бүтэц/Unicode профайлтай. Хэлний утга, font glyph болон найруулгын зөв эсэхийг автоматаар дүгнэхгүй.

Дэлгэрэнгүй хэрэглээ, хязгаарлалт болон API-г англи [README.md](README.md) ба [docs](docs/)-оос үзнэ үү. [MIT лиценз](LICENSE).

