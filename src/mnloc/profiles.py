"""Structural locale profiles and original Unicode probes used by tests."""

PROFILES = {
    "mn": {
        "name": "Mongolian",
        "script": "Mongolian Cyrillic",
        "sample": "Тавтай морил, {name}!",
        "probe": "ӨөҮү",
    },
    "kk": {
        "name": "Kazakh",
        "script": "Kazakh Cyrillic",
        "sample": "Қош келдіңіз, {name}!",
        "probe": "ӘәҚқҢңӨөҰұҮүҺһІі",
    },
    "uk": {
        "name": "Ukrainian",
        "script": "Ukrainian Cyrillic",
        "sample": "Вітаємо, {name}!",
        "probe": "ЄєІіЇїҐґ",
    },
    "ru": {
        "name": "Russian",
        "script": "Russian Cyrillic",
        "sample": "Привет, {name}!",
        "probe": "Ёё",
    },
    "ky": {
        "name": "Kyrgyz",
        "script": "Kyrgyz Cyrillic",
        "sample": "Кош келиңиз, {name}!",
        "probe": "ҢңӨөҮү",
    },
    "ja": {
        "name": "Japanese",
        "script": "Japanese kana and kanji",
        "sample": "ようこそ、{name}さん！",
        "probe": "かな漢字",
    },
    "ko": {
        "name": "Korean",
        "script": "Hangul",
        "sample": "{name}님, 환영합니다!",
        "probe": "한글",
    },
    "zh": {
        "name": "Chinese (Simplified, zh-Hans)",
        "script": "Simplified Chinese",
        "sample": "欢迎，{name}！",
        "probe": "中文，！",
    },
}
