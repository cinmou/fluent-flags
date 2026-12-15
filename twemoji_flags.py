"""Adapt the pinned Twemoji paths to the Fluent flag face."""
from xml.etree import ElementTree as ET

NAMES = {
    "AC": ("阿森松岛", "Ascension"),
    "AD": ("安道尔", "Andorra"),
    "AE": ("阿联酋", "UAE"),
    "AF": ("阿富汗", "Afghanistan"),
    "AG": ("安提瓜和巴布达", "Antigua & Barbuda"),
    "AI": ("安圭拉", "Anguilla"),
    "AL": ("阿尔巴尼亚", "Albania"),
    "AM": ("亚美尼亚", "Armenia"),
    "AO": ("安哥拉", "Angola"),
    "AQ": ("南极洲", "Antarctica"),
    "AR": ("阿根廷", "Argentina"),
    "AS": ("美属萨摩亚", "American Samoa"),
    "AT": ("奥地利", "Austria"),
    "AU": ("澳大利亚", "Australia"),
    "AW": ("阿鲁巴", "Aruba"),
    "AX": ("奥兰群岛", "Åland"),
    "AZ": ("阿塞拜疆", "Azerbaijan"),
    "BA": ("波斯尼亚和黑塞哥维那", "Bosnia & Herzegovina"),
    "BB": ("巴巴多斯", "Barbados"),
    "BD": ("孟加拉国", "Bangladesh"),
    "BE": ("比利时", "Belgium"),
    "BF": ("布基纳法索", "Burkina Faso"),
    "BG": ("保加利亚", "Bulgaria"),
    "BH": ("巴林", "Bahrain"),
    "BI": ("布隆迪", "Burundi"),
    "BJ": ("贝宁", "Benin"),
    "BL": ("圣巴泰勒米", "Saint Barthélemy"),
    "BM": ("百慕大", "Bermuda"),
    "BN": ("文莱", "Brunei"),
    "BO": ("玻利维亚", "Bolivia"),
    "BQ": ("荷属加勒比区", "Caribbean Netherlands"),
    "BR": ("巴西", "Brazil"),
    "BS": ("巴哈马", "Bahamas"),
    "BT": ("不丹", "Bhutan"),
    "BV": ("布韦岛", "Bouvet Island"),
    "BW": ("博茨瓦纳", "Botswana"),
    "BY": ("白俄罗斯", "Belarus"),
    "BZ": ("伯利兹", "Belize"),
    "CA": ("加拿大", "Canada"),
    "CC": ("科科斯群岛", "Cocos Islands"),
    "CD": ("刚果（金）", "DR Congo"),
    "CF": ("中非共和国", "Central African Republic"),
    "CG": ("刚果（布）", "Republic of the Congo"),
    "CH": ("瑞士", "Switzerland"),
    "CI": ("科特迪瓦", "Côte d’Ivoire"),
    "CK": ("库克群岛", "Cook Islands"),
    "CL": ("智利", "Chile"),
    "CM": ("喀麦隆", "Cameroon"),
    "CN": ("中国", "China"),
    "CO": ("哥伦比亚", "Colombia"),
    "CP": ("克利珀顿岛", "Clipperton Island"),
    "CQ": ("萨克岛", "Sark"),
    "CR": ("哥斯达黎加", "Costa Rica"),
    "CU": ("古巴", "Cuba"),
    "CV": ("佛得角", "Cabo Verde"),
    "CW": ("库拉索", "Curaçao"),
    "CX": ("圣诞岛", "Christmas Island"),
    "CY": ("塞浦路斯", "Cyprus"),
    "CZ": ("捷克", "Czechia"),
    "DE": ("德国", "Germany"),
    "DG": ("迪戈加西亚岛", "Diego Garcia"),
    "DJ": ("吉布提", "Djibouti"),
    "DK": ("丹麦", "Denmark"),
    "DM": ("多米尼克", "Dominica"),
    "DO": ("多米尼加共和国", "Dominican Republic"),
    "DZ": ("阿尔及利亚", "Algeria"),
    "EA": ("休达和梅利利亚", "Ceuta & Melilla"),
    "EC": ("厄瓜多尔", "Ecuador"),
    "EE": ("爱沙尼亚", "Estonia"),
    "EG": ("埃及", "Egypt"),
    "EH": ("西撒哈拉", "Western Sahara"),
    "ER": ("厄立特里亚", "Eritrea"),
    "ES": ("西班牙", "Spain"),
    "ET": ("埃塞俄比亚", "Ethiopia"),
    "EU": ("欧盟", "European Union"),
    "FI": ("芬兰", "Finland"),
    "FJ": ("斐济", "Fiji"),
    "FK": ("福克兰群岛", "Falkland Islands"),
    "FM": ("密克罗尼西亚", "Micronesia"),
    "FO": ("法罗群岛", "Faroe Islands"),
    "FR": ("法国", "France"),
    "GA": ("加蓬", "Gabon"),
    "GB": ("英国", "United Kingdom"),
    "GD": ("格林纳达", "Grenada"),
    "GE": ("格鲁吉亚", "Georgia"),
    "GF": ("法属圭亚那", "French Guiana"),
    "GG": ("根西岛", "Guernsey"),
    "GH": ("加纳", "Ghana"),
    "GI": ("直布罗陀", "Gibraltar"),
    "GL": ("格陵兰", "Greenland"),
    "GM": ("冈比亚", "Gambia"),
    "GN": ("几内亚", "Guinea"),
    "GP": ("瓜德罗普", "Guadeloupe"),
    "GQ": ("赤道几内亚", "Equatorial Guinea"),
    "GR": ("希腊", "Greece"),
    "GS": ("南乔治亚和南桑威奇群岛", "South Georgia & South Sandwich Is."),
    "GT": ("危地马拉", "Guatemala"),
    "GU": ("关岛", "Guam"),
    "GW": ("几内亚比绍", "Guinea-Bissau"),
    "GY": ("圭亚那", "Guyana"),
    "HK": ("中国香港", "Hong Kong, China"),
    "HM": ("赫德岛和麦克唐纳群岛", "Heard & McDonald Islands"),
    "HN": ("洪都拉斯", "Honduras"),
    "HR": ("克罗地亚", "Croatia"),
    "HT": ("海地", "Haiti"),
    "HU": ("匈牙利", "Hungary"),
    "IC": ("加那利群岛", "Canary Islands"),
    "ID": ("印度尼西亚", "Indonesia"),
    "IE": ("爱尔兰", "Ireland"),
    "IL": ("以色列", "Israel"),
    "IM": ("马恩岛", "Isle of Man"),
    "IN": ("印度", "India"),
    "IO": ("英属印度洋领地", "British Indian Ocean Territory"),
    "IQ": ("伊拉克", "Iraq"),
    "IR": ("伊朗", "Iran"),
    "IS": ("冰岛", "Iceland"),
    "IT": ("意大利", "Italy"),
    "JE": ("泽西岛", "Jersey"),
    "JM": ("牙买加", "Jamaica"),
    "JO": ("约旦", "Jordan"),
    "JP": ("日本", "Japan"),
    "KE": ("肯尼亚", "Kenya"),
    "KG": ("吉尔吉斯斯坦", "Kyrgyzstan"),
    "KH": ("柬埔寨", "Cambodia"),
    "KI": ("基里巴斯", "Kiribati"),
    "KM": ("科摩罗", "Comoros"),
    "KN": ("圣基茨和尼维斯", "Saint Kitts & Nevis"),
    "KP": ("朝鲜", "North Korea"),
    "KR": ("韩国", "South Korea"),
    "KW": ("科威特", "Kuwait"),
    "KY": ("开曼群岛", "Cayman Islands"),
    "KZ": ("哈萨克斯坦", "Kazakhstan"),
    "LA": ("老挝", "Laos"),
    "LB": ("黎巴嫩", "Lebanon"),
    "LC": ("圣卢西亚", "Saint Lucia"),
    "LI": ("列支敦士登", "Liechtenstein"),
    "LK": ("斯里兰卡", "Sri Lanka"),
    "LR": ("利比里亚", "Liberia"),
    "LS": ("莱索托", "Lesotho"),
    "LT": ("立陶宛", "Lithuania"),
    "LU": ("卢森堡", "Luxembourg"),
    "LV": ("拉脱维亚", "Latvia"),
    "LY": ("利比亚", "Libya"),
    "MA": ("摩洛哥", "Morocco"),
    "MC": ("摩纳哥", "Monaco"),
    "MD": ("摩尔多瓦", "Moldova"),
    "ME": ("黑山", "Montenegro"),
    "MF": ("法属圣马丁", "Saint Martin"),
    "MG": ("马达加斯加", "Madagascar"),
    "MH": ("马绍尔群岛", "Marshall Islands"),
    "MK": ("北马其顿", "North Macedonia"),
    "ML": ("马里", "Mali"),
    "MM": ("缅甸", "Myanmar"),
    "MN": ("蒙古", "Mongolia"),
    "MO": ("中国澳门", "Macao, China"),
    "MP": ("北马里亚纳群岛", "Northern Mariana Islands"),
    "MQ": ("马提尼克", "Martinique"),
    "MR": ("毛里塔尼亚", "Mauritania"),
    "MS": ("蒙特塞拉特", "Montserrat"),
    "MT": ("马耳他", "Malta"),
    "MU": ("毛里求斯", "Mauritius"),
    "MV": ("马尔代夫", "Maldives"),
    "MW": ("马拉维", "Malawi"),
    "MX": ("墨西哥", "Mexico"),
    "MY": ("马来西亚", "Malaysia"),
    "MZ": ("莫桑比克", "Mozambique"),
    "NA": ("纳米比亚", "Namibia"),
    "NC": ("新喀里多尼亚", "New Caledonia"),
    "NE": ("尼日尔", "Niger"),
    "NF": ("诺福克岛", "Norfolk Island"),
    "NG": ("尼日利亚", "Nigeria"),
    "NI": ("尼加拉瓜", "Nicaragua"),
    "NL": ("荷兰", "Netherlands"),
    "NO": ("挪威", "Norway"),
    "NP": ("尼泊尔", "Nepal"),
    "NR": ("瑙鲁", "Nauru"),
    "NU": ("纽埃", "Niue"),
    "NZ": ("新西兰", "New Zealand"),
    "OM": ("阿曼", "Oman"),
    "PA": ("巴拿马", "Panama"),
    "PE": ("秘鲁", "Peru"),
    "PF": ("法属波利尼西亚", "French Polynesia"),
    "PG": ("巴布亚新几内亚", "Papua New Guinea"),
    "PH": ("菲律宾", "Philippines"),
    "PK": ("巴基斯坦", "Pakistan"),
    "PL": ("波兰", "Poland"),
    "PM": ("圣皮埃尔和密克隆", "Saint Pierre & Miquelon"),
    "PN": ("皮特凯恩群岛", "Pitcairn Islands"),
    "PR": ("波多黎各", "Puerto Rico"),
    "PS": ("巴勒斯坦", "Palestine"),
    "PT": ("葡萄牙", "Portugal"),
    "PW": ("帕劳", "Palau"),
    "PY": ("巴拉圭", "Paraguay"),
    "QA": ("卡塔尔", "Qatar"),
    "RE": ("留尼汪", "Réunion"),
    "RO": ("罗马尼亚", "Romania"),
    "RS": ("塞尔维亚", "Serbia"),
    "RU": ("俄罗斯", "Russia"),
    "RW": ("卢旺达", "Rwanda"),
    "SA": ("沙特阿拉伯", "Saudi Arabia"),
    "SB": ("所罗门群岛", "Solomon Islands"),
    "SC": ("塞舌尔", "Seychelles"),
    "SD": ("苏丹", "Sudan"),
    "SE": ("瑞典", "Sweden"),
    "SG": ("新加坡", "Singapore"),
    "SH": ("圣赫勒拿", "Saint Helena"),
    "SI": ("斯洛文尼亚", "Slovenia"),
    "SJ": ("斯瓦尔巴和扬马延", "Svalbard & Jan Mayen"),
    "SK": ("斯洛伐克", "Slovakia"),
    "SL": ("塞拉利昂", "Sierra Leone"),
    "SM": ("圣马力诺", "San Marino"),
    "SN": ("塞内加尔", "Senegal"),
    "SO": ("索马里", "Somalia"),
    "SR": ("苏里南", "Suriname"),
    "SS": ("南苏丹", "South Sudan"),
    "ST": ("圣多美和普林西比", "São Tomé & Príncipe"),
    "SV": ("萨尔瓦多", "El Salvador"),
    "SX": ("荷属圣马丁", "Sint Maarten"),
    "SY": ("叙利亚", "Syria"),
    "SZ": ("斯威士兰", "Eswatini"),
    "TA": ("特里斯坦-达库尼亚", "Tristan da Cunha"),
    "TC": ("特克斯和凯科斯群岛", "Turks & Caicos Islands"),
    "TD": ("乍得", "Chad"),
    "TF": ("法属南部领地", "French Southern Territories"),
    "TG": ("多哥", "Togo"),
    "TH": ("泰国", "Thailand"),
    "TJ": ("塔吉克斯坦", "Tajikistan"),
    "TK": ("托克劳", "Tokelau"),
    "TL": ("东帝汶", "Timor-Leste"),
    "TM": ("土库曼斯坦", "Turkmenistan"),
    "TN": ("突尼斯", "Tunisia"),
    "TO": ("汤加", "Tonga"),
    "TR": ("土耳其", "Türkiye"),
    "TT": ("特立尼达和多巴哥", "Trinidad & Tobago"),
    "TV": ("图瓦卢", "Tuvalu"),
    "TW": ("中国台湾", "Taiwan, China"),
    "TZ": ("坦桑尼亚", "Tanzania"),
    "UA": ("乌克兰", "Ukraine"),
    "UG": ("乌干达", "Uganda"),
    "UM": ("美国本土外小岛屿", "U.S. Outlying Islands"),
    "UN": ("联合国", "United Nations"),
    "US": ("美国", "United States"),
    "UY": ("乌拉圭", "Uruguay"),
    "UZ": ("乌兹别克斯坦", "Uzbekistan"),
    "VA": ("梵蒂冈", "Vatican City"),
    "VC": ("圣文森特和格林纳丁斯", "St. Vincent & the Grenadines"),
    "VE": ("委内瑞拉", "Venezuela"),
    "VG": ("英属维尔京群岛", "British Virgin Islands"),
    "VI": ("美属维尔京群岛", "U.S. Virgin Islands"),
    "VN": ("越南", "Vietnam"),
    "VU": ("瓦努阿图", "Vanuatu"),
    "WF": ("瓦利斯和富图纳", "Wallis & Futuna"),
    "WS": ("萨摩亚", "Samoa"),
    "XK": ("科索沃", "Kosovo"),
    "YE": ("也门", "Yemen"),
    "YT": ("马约特", "Mayotte"),
    "ZA": ("南非", "South Africa"),
    "ZM": ("赞比亚", "Zambia"),
    "ZW": ("津巴布韦", "Zimbabwe"),
}

# Preserve separate navy, royal, sky and cyan fields and the emblem colours.
SUBDIVISIONS = {
    "GB-ENG": ("英格兰", "England"),
    "GB-SCT": ("苏格兰", "Scotland"),
    "GB-WLS": ("威尔士", "Wales"),
}

SQUARE_FLAGS = {"CH", "VA"}

YZ_PALETTE = {
    "#D42E11": "#EF4632", "#269": "#327DB4", "#231F20": "#30283B",
    "#DE3830": "#FB4A43", "#FFB611": "#FFCB3D", "#007A4D": "#12A36A",
    "#1A8A00": "#34AB34", "#EF7D00": "#FF942E", "#DE200F": "#FA3B30",
    "#319209": "#45AE36", "#FFD200": "#FFDC43",
}

VWX_PALETTE = {
    "#FDDF00": "#FFE046", "#DA251D": "#FA3B35", "#FDCE12": "#FFD943",
    "#244AA5": "#3862C5", "#D0A650": "#E6B95E", "#EDEDED": "#F9F5FF",
}

STU_PALETTE = {
    "#006C35": "#108B50", "#0051BA": "#296BD6", "#215B33": "#27814D",
    "#D62828": "#F63D43", "#FCD856": "#FFE067", "#003F87": "#2A57A6",
    "#006AA7": "#2283C5", "#FECC00": "#FFD842", "#005DA4": "#2479C6",
    "#EE2024": "#FF3944", "#0A4EA2": "#3269BE", "#5EB6E4": "#70C8F6",
    "#00853F": "#13A65D", "#FDEF42": "#FFEC54", "#E31B23": "#FA3641",
    "#377E3F": "#439D59", "#B40A2D": "#D92948", "#032A87": "#304DA7",
    "#DC181E": "#F8363C", "#007a3d": "#15A463", "#ce1126": "#F43249",
    "#3E5EB9": "#526FCC", "#FFD900": "#FFDF43", "#B10D0D": "#DC3033",
    "#002664": "#2C4181", "#FECB00": "#FFD441", "#002395": "#3350B9",
    "#006A4E": "#0E906D", "#A7122D": "#CE2C49", "#292648": "#393658",
    "#C00": "#F32E33", "#FED100": "#FFDA40", "#29AE66": "#35BF80",
    "#CA3745": "#E74A55", "#C10000": "#ED3032", "#E30917": "#FA303C",
    "#5B97B1": "#6EB3D3", "#FE0000": "#FF343C", "#000095": "#303DA7",
    "#00A3DD": "#28B5EF", "#FBD035": "#FFDA4D", "#005BBB": "#2778DA",
    "#D90001": "#F73239", "#FCDC02": "#FFE044", "#B22334": "#DE374E",
    "#3C3B6E": "#414886", "#4B92DB": "#5CA7F0", "#0099B5": "#1FAFCC",
}

PQR_PALETTE = {
    "#005293": "#2869B1", "#D91023": "#F73344", "#083E9D": "#305DBD",
    "#0038A8": "#3059C7", "#004600": "#0D7541", "#DC143C": "#F73156",
    "#0092C8": "#23ABE0", "#CA0000": "#F12D35", "#EA0B19": "#FC3340",
    "#0F55EC": "#336DF5", "#007229": "#149B4F", "#4AADD6": "#62C1EB",
    "#FFDE00": "#FFE047", "#8D1B3D": "#A42A51", "#36F": "#477CFF",
    "red": "#FF393E", "#FF0": "#FFE64A", "#0C4076": "#285796",
    "#C6363C": "#EB4651", "#20603D": "#218554", "#FAD201": "#FFDA40",
}

MNO_PALETTE = {
    "#FC3D32": "#FF5042", "#007E3A": "#13A85E", "#F4900C": "#FFA332",
    "#D20000": "#F63037", "#FFE600": "#FFE844", "#14B53A": "#29C858",
    "#EA2839": "#FA4051", "#34B232": "#4BC858", "#FECB01": "#FFD441",
    "#C4272F": "#F23D49", "#005197": "#246DC2", "#F9CF01": "#FFD842",
    "#00785E": "#109A7D", "#21428E": "#3558AE", "#CE2540": "#F43B55",
    "#0F6433": "#148850", "#FFC514": "#FFD446", "#1A206D": "#333E93",
    "#FFD500": "#FFDC42", "#00A551": "#1FBD73", "#77B255": "#65BB59",
    "#006847": "#108E67", "#010066": "#2B328A", "#FCE100": "#FFE546",
    "#007168": "#11948C", "#ED4135": "#FF5045", "#0035AD": "#355ACE",
    "#E05206": "#FC762A", "#0DB02B": "#2EC755", "#009A49": "#16B46A",
    "#AE1F28": "#D93847", "#20478B": "#355DA8", "#22408B": "#334EAB",
    "#DD2F45": "#F63851", "#FFE150": "#FFE56B", "#DB161B": "#F9353D",
}

IJKL_PALETTE = {
    "#DC1F26": "#FA3944", "#169B62": "#22B77B", "#FF883E": "#FF9851",
    "#0038B8": "#345FD6", "#F8DC15": "#FFE04B", "#138808": "#24A841",
    "#F93": "#FFA74C", "#F7F7F7": "#FCF9FF", "navy": "#30469A",
    "#007A3C": "#149D5B", "#DA0001": "#FA3038", "#239F40": "#33B75C",
    "#003897": "#3057B7", "#D72828": "#F63B46", "#CE2B37": "#F33F51",
    "#009246": "#16AD62", "#D52048": "#F23D5A", "#FFD202": "#FFDB40",
    "#ED1B2F": "#F73350", "#060": "#148B47", "#BB1600": "#E53327",
    "#032EA1": "#3153BA", "#E01E24": "#FC3940", "#FFF100": "#FFEB45",
    "#FFC61E": "#FFD147", "#3D8E33": "#45AB52", "#024FA2": "#306DC6",
    "#ED1C27": "#FF3947", "#003478": "#2D54A2", "#292F33": "#30283B",
    "#00AFCA": "#22C0D9", "#6CF": "#74CFFF", "#FFB700": "#FFC53A",
    "#8D2129": "#AA3141", "#005641": "#0F7A5E", "#FF5B00": "#FF802F",
    "#BF0A30": "#EC2F4D", "#006A44": "#108E63", "#FDB913": "#FFCA3B",
    "#C1272D": "#E73C47", "#00A1DE": "#25B5ED", "#9E3039": "#B83D50",
    "#E70013": "#FA303D", "#239E46": "#36B866",
}

FGH_PALETTE = {
    "#003580": "#2854A2", "#68BFE5": "#73CEFA", "#75B2DD": "#83C5F4",
    "#0065BD": "#247DDF", "#3A75C4": "#498DE5", "#078930": "#16AA53",
    "#FCDD09": "#FFE044", "#DA121A": "#F7343B", "#F9DD16": "#FFE04B",
    "#DA1C0B": "#FA3C30", "#D00C33": "#F32D50", "#CC162B": "#EF334E",
    "#3C762C": "#4B9951", "#0D218A": "#334AAF", "#009460": "#15B47B",
    "#002488": "#304CAC", "#E32118": "#FF3E37", "#0173CE": "#328CF2",
    "#0D5EB0": "#287BD6", "#4997D0": "#5CB2F2", "#00297B": "#314D9C",
    "#0156A3": "#2886CF", "#2657A7": "#2669BB", "#171796": "#3A43BD",
    "#D21C33": "#F43850", "#00209F": "#324FC2", "#CD2A3E": "#F24159",
    "#436F4D": "#428C69",
}

DE_PALETTE = {
    "#FFCD05": "#FFD441", "#ED1F24": "#FF3944", "#6AB2E7": "#74C2FA",
    "#12AD2B": "#31C65E", "#C60C30": "#EC2E4F", "#006B3F": "#0D965D",
    "#002D62": "#2E4684", "#DD2E44": "#F83C56", "#006233": "#108D55",
    "#D20F34": "#F63050", "#C60A1D": "#EC2E40", "#FFC400": "#FFCE3B",
    "#ED1C23": "#FF3944", "#034EA2": "#2969C9", "#FD0": "#FFE044",
    "#4891D9": "#51A4F0", "#007A3D": "#15A463", "#C4111B": "#EA313D",
    "#3E9A00": "#52B929", "#4289DE": "#469CF2", "#EB0438": "#FB3258",
    "#FFC827": "#FFD147", "#FCDD0A": "#FFE047", "#088930": "#19A653",
    "#DA1219": "#F7343B", "#0F47AF": "#3364D2", "#039": "#3452BE",
    "#FC0": "#FFD342",
}

PALETTE = {
    "#2D3189": "#414DA7", "#00267F": "#304AA3", "#002776": "#29469D",
    "#002868": "#2E4389", "#003E87": "#2855AB", "#012A87": "#304DA7",
    "#003082": "#344FA4", "#007FFF": "#419BFF", "#0021AD": "#3655D8",
    "#1F429B": "#3A5FC0", "#22408C": "#3D58AA", "#002495": "#3452BE",
    "#002B7F": "#304DA0", "#002A8F": "#314FAA", "#003893": "#305BBD",
    "#11457E": "#315C9E", "#00ABC9": "#23BCD9", "#006A4D": "#118B68",
    "#009E49": "#19BA6B", "#00966E": "#19B58C", "#008751": "#13A66A",
    "#007934": "#139C54", "#009B3A": "#12B65B", "#1EB53A": "#37C961",
    "#4AA657": "#53B869", "green": "#18A44D", "#289728": "#35B74B",
    "#009543": "#13B261", "#009E60": "#18B77C", "#288541": "#25A85B",
    "#1B8A42": "#22A75B", "#EEEDED": "#F8F4FE",
    "#EDECEC": "#F8F4FE", "#E1E8ED": "#F3F3FF", "#eee": "#F8F4FE",
    "#FFC726": "#FFD147", "#FDDA24": "#FFE04B", "#FBD116": "#FFD942",
    "#FFE000": "#FFE14B", "#FEDF01": "#FFE148", "#F7E017": "#FFE34A",
    "#F9D90F": "#FFDE45", "#FAE042": "#FFE763", "#FFD521": "#FFDB47",
    "#F7D618": "#FFDA45", "#FBDE4A": "#FFE65A", "#FEE833": "#FFEA50",
    "#F7D116": "#FFD845", "#F9E814": "#FFEA42", "#FFDE02": "#FFDF40",
    "#F77F00": "#FF9533", "#FF4E11": "#FF6C32", "#F42A41": "#FF425A",
    "#EF3340": "#FF4656", "#EF2B2D": "#FF4046", "#D62612": "#F94035",
    "#E8112D": "#FC3450", "#D52B1E": "#F83F39", "#C8313E": "#EB4656",
    "#DC171D": "#FC333F", "#CE1021": "#F33246", "#DC241F": "#FB3E37",
    "#D32D27": "#F84341", "#D42D27": "#F84140", "#CC212D": "#F03948",
    "#DE2910": "#FF392D", "#CE2028": "#F33742", "#ce1124": "#F33346",
    "#CE1225": "#F33249", "#CF142B": "#F33449", "#CF2027": "#F33C44",
    "#D7141A": "#F7343B",
    "#00247D": "#334999", "#0020A8": "#395ADB", "#0033A0": "#3259C9",
    "#0053A5": "#286DC9", "#0072C6": "#3489EE", "#0098C3": "#20AEDB",
    "#265FB5": "#3984E6", "#4189DD": "#469CF2", "#75AADB": "#75BFF7",
    "#068241": "#12AC70", "#007A36": "#159E61", "#00AE65": "#21BE84",
    "#D01C3A": "#F43958", "#EC2028": "#FF4148", "#D32011": "#F83E36",
    "#CE1126": "#F43249", "#E41E20": "#FF353F", "#D90012": "#F42D42",
    "#CE1B26": "#F33547", "#ED2939": "#FF4051", "#BD1721": "#EB3044",
    "#D21034": "#F63050", "#E00034": "#F52B55", "#CF1B2B": "#F73750",
    "#FCD116": "#FFDA46", "#FEDF00": "#FFE14B", "#F9D616": "#FFDB43",
    "#FFCE00": "#FFD342", "#F2A800": "#FFAE3F", "#FCBF49": "#FFBE39",
    "#141414": "#30283B", "#000": "#30283B", "#EEE": "#F8F4FE", "#FFF": "#FFFAFF",
}



# Replace rounded outer fields only. Indices refer to the pinned SVG layers.
FIELDS = {
    "GB-SCT": {1: "M0 8.5L13.15 18L0 27.5ZM36 8.5L22.85 18L36 27.5ZM4.85 5H31.15L18 14.5ZM4.85 31H31.15L18 21.5Z"},
    "GB-WLS": {1: "M0 18H36V31H0Z"},
    "YE": {1: "M0 13.6667H36V22.3333H0Z", 2: "M0 5H36V13.6667H0Z"},
    "ZA": {1: "M0 18H36V31H0Z",
           4: "M0 5H3.5L18.5 15.5H36V20.5H18.5L3.5 31H0V27L13.5 18L0 9Z",
           5: "M3.5 5H6.5L19 13.5H36V15.5H18.5ZM3.5 31H6.5L19 22.5H36V20.5H18.5Z"},
    "ZM": {1: "M31 15H36V31H31Z"},
    "VA": {1: "M18 5H31V31H18Z"},
    "VC": {1: "M0 5H9V31H0Z"},
    "VE": {1: "M0 13.6667H36V22.3333H0Z", 2: "M0 5H36V13.6667H0Z"},
    "VU": {1: "M0 18H36V31H0Z", 2: "M0 5L17 15H36V21H17L0 31Z",
           3: "M0 6.6L17 17H36V19H17L0 29.4V27L15 18L0 9Z"},
    "WF": {2: "M0 5H6V17H0Z"},
    "WS": {1: "M0 5H19V18H0Z"},
    "SB": {1: "M0 31L36 5V31Z", 2: "M0 28.7L33.5 5H36V7.3L2.5 31H0Z"},
    "SC": {1: "M0 31V5H24Z", 2: "M0 31V5H12Z", 3: "M0 31L36 13.667V31Z", 4: "M0 31L36 22.333V31Z"},
    "SD": {1: "M0 22.5H36V31H0Z", 3: "M0 5L17.5 18L0 31Z"},
    "SG": {1: "M0 5H36V18H0Z"},
    "SI": {1: "M0 5H36V18H0Z", 2: "M0 13.6667H36V22.3333H0Z"},
    "SK": {1: "M0 5H36V18H0Z", 2: "M0 13.6667H36V22.3333H0Z"},
    "SL": {1: "M0 5H36V13.6667H0Z", 2: "M0 22.3333H36V31H0Z"},
    "SM": {1: "M0 5H36V18H0Z"},
    "SN": {2: "M24 5H36V31H24Z"},
    "SS": {1: "M0 24H36V31H0Z", 4: "M0 5L17.5 18L0 31Z"},
    "ST": {1: "M0 13.5H36V22.5H0Z", 2: "M0 5L12.5 18L0 31Z"},
    "SX": {1: "M0 5H36V18H0Z", 2: "M0 5L17 18L0 31Z"},
    "SY": {1: "M0 5H36V13.6667H0Z", 2: "M0 22.3333H36V31H0Z"},
    "TD": {2: "M24 5H36V31H24Z"},
    "TG": {1: "M0 10.2H36V15.4H0ZM0 20.6H36V25.8H0Z", 2: "M0 5H15.526V20.6H0Z"},
    "TJ": {1: "M0 22.5H36V31H0Z"},
    "TL": {1: "M0 5L23.667 18L0 31Z", 2: "M0 5L16 18L0 31Z"},
    "TO": {1: "M0 5H15V18H0Z"},
    "TT": {1: "M0 5H11.01L36 31H24.99Z", 2: "M1.835 5H9.175L34.165 31H26.825Z"},
    "TW": {1: "M0 5H17V18H0Z"},
    "TZ": {1: "M0 31L36 5V31Z", 2: "M0 26.638L29.468 5H36V9.318L6.467 31H0Z"},
    "UA": {1: "M0 18H36V31H0Z"},
    "UZ": {1: "M0 23H36V31H0Z"},
    "PA": {1: "M0 18H18V31H0Z", 2: "M18 5H36V18H18Z"},
    "PG": {1: "M0 5H36V31Z"},
    "PH": {1: "M0 5H36V18H0Z", 2: "M0 5L19.031 18L0 31Z"},
    "PK": {1: "M0 5H9V31H0Z"},
    "PL": {1: "M0 18H36V31H0Z"},
    "PM": {4: "M0 22H10V31H0Z", 13: "M0 5H10V14H0Z",
           14: "M0 5H1.65L10 12.5V14H8.35L0 6.5ZM10 5H8.35L0 12.5V14H1.65L10 6.5Z"},
    "PR": {1: "M0 10.2H36V15.4H0Z", 2: "M0 15.4H36V20.6H0Z",
           3: "M0 20.6H36V25.8H0Z", 4: "M0 25.8H36V31H0Z", 5: "M0 5L18 18L0 31Z"},
    "PS": {1: "M0 22.5H36V31H0Z", 3: "M0 5L17.5 18L0 31Z"},
    "PT": {1: "M15 5H36V31H15Z"},
    "PY": {2: "M0 5H36V13H0Z"},
    "RE": {1: "M0 31L18 18L36 31Z",
           2: "M0 5H2.4L18 18L0 7.2ZM0 16.5V19.5L18 18ZM16.5 5H19.5L18 18ZM36 5H33.6L18 18L36 7.2ZM36 16.5V19.5L18 18Z"},
    "RO": {2: "M24 5H36V31H24Z"},
    "RS": {1: "M0 23H36V31H0Z"},
    "RU": {1: "M0 13.6667H36V22.3333H0Z", 2: "M0 5H36V13.6667H0Z"},
    "RW": {1: "M0 18H36V24.5H0Z", 2: "M0 5H36V18H0Z"},
    "MC": {1: "M0 5H36V18H0Z"},
    "MD": {1: "M0 5H12V31H0Z"},
    "ME": {1: "M1 6H35V30H1Z"},
    "MF": {1: "M0 5H12V31H0Z"},
    "MG": {1: "M13 18H36V31H13Z", 2: "M0 5H13V31H0Z"},
    "MH": {1: "M0 30L36 5V11Z", 2: "M0 30L36 11V17Z"},
    "ML": {2: "M24 5H36V31H24Z"},
    "MM": {2: "M0 5H36V13H0Z"},
    "MT": {1: "M0 5H18V31H0Z"},
    "MU": {3: "M0 24.5H36V31H0Z"},
    "MW": {2: "M0 5H36V13H0Z"},
    "MX": {1: "M24 5H36V31H24Z", 2: "M12 5H24V31H12Z"},
    "MZ": {2: "M0 5H36V13H0Z", 4: "M0 5L17.032 18.064L0 31Z"},
    "NA": {1: "M0 5H36L0 31Z", 2: "M0 26.94L31.34 5H36V9.06L4.66 31H0Z",
           3: "M0 28.23L33.18 5H36V7.77L2.82 31H0Z"},
    "NC": {2: "M0 5H36V13H0Z"},
    "NE": {1: "M0 5H36V13H0Z", 3: "M0 23H36V31H0Z"},
    "NL": {1: "M0 5H36V13.6667H0Z", 2: "M0 22.3333H36V31H0Z"},
    "OM": {1: "M9 5H36V13.6667H9Z", 2: "M0 5H9V13.6667H36V22.3333H9V31H0Z"},
    "ID": {1: "M0 18H36V31H0Z"},
    "IE": {2: "M24 5H36V31H24Z"},
    "IL": {3: "M0 7.5H36V11H0ZM0 25H36V28.5H0Z"},
    "IN": {1: "M0 5H36V13.667H0Z"},
    "IQ": {2: "M0 5H36V13H0Z"},
    "IR": {2: "M0 5H36V13H0Z"},
    "IT": {1: "M0 5H12V31H0Z"},
    "JE": {1: "M0 5H3.2L18 15.7L32.8 5H36V7.3L21.2 18L36 28.7V31H32.8L18 20.3L3.2 31H0V28.7L14.8 18L0 7.3Z"},
    "JM": {1: "M0 5L18 18L0 31ZM36 5L18 18L36 31Z",
           2: "M0 5H3.4L18 15.55L32.6 5H36V7.45L21.4 18L36 28.55V31H32.6L18 20.45L3.4 31H0V28.55L14.6 18L0 7.45Z"},
    "JO": {1: "M0 22.5H36V31H0Z", 3: "M0 5L17.5 18L0 31Z"},
    "KE": {2: "M0 5H36V13H0Z"},
    "KI": {1: "M0 5H36V18H0Z"},
    "KM": {1: "M0 5H36V11.5H0Z", 4: "M0 5L17.5 18L0 31Z"},
    "KN": {1: "M0 31L36 5V31Z", 2: "M0 24.323L26.496 5H36V11.186L8.767 31H0Z",
           3: "M0 26.197L29.066 5H36V9.312L6.197 31H0Z"},
    "KW": {1: "M0 22.5H36V31H0Z", 3: "M0 5L9 13.5V22.5L0 31Z"},
    "LI": {1: "M0 5H36V18H0Z"},
    "LK": {1: "M10 6H35V30H10Z", 2: "M1 6H5V30H1Z"},
    "LS": {2: "M0 5H36V13H0Z"},
    "LT": {1: "M0 5H36V13.6667H0Z", 2: "M0 22.3333H36V31H0Z"},
    "LU": {1: "M0 5H36V13.6667H0Z", 2: "M0 22.3333H36V31H0Z"},
    "LY": {1: "M0 5H36V11.5H0Z", 2: "M0 24.5H36V31H0Z"},
    "FR": {1: "M0 5H12V31H0Z"},
    "GA": {1: "M0 22.3333H36V31H0Z", 2: "M0 13.6667H36V22.3333H0Z"},
    "GF": {1: "M0 5L36 31H0Z"},
    "GH": {1: "M0 14H36V22H0Z", 2: "M0 22H36V31H0Z"},
    "GI": {1: "M0 5H36V23H0Z"},
    "GL": {1: "M0 5H36V18H0Z"},
    "GM": {1: "M0 23H36V31H0Z"},
    "GN": {2: "M24 5H36V31H24Z"},
    "GP": {1: "M0 14H36V31H0Z"},
    "GQ": {2: "M0 5H36V13H0Z", 3: "M0 5L11 18L0 31Z"},
    "GU": {1: "M1 6H35V30H1Z"},
    "GW": {1: "M15 18H36V31H15Z", 2: "M0 5H15V31H0Z"},
    "GY": {1: "M0 5L36 18L0 31Z", 2: "M0 6.13L32.5 18L0 29.87Z",
           3: "M0 5L18 18L0 31Z", 4: "M0 6.51L16 18L0 29.49Z"},
    "HN": {1: "M0 5H36V13.6667H0ZM0 22.3333H36V31H0Z"},
    "HR": {1: "M0 23H36V31H0Z", 2: "M0 5H36V13H0Z"},
    "HT": {1: "M0 5H36V18H0Z"},
    "HU": {1: "M0 5H36V13.6667H0Z", 2: "M0 22.3333H36V31H0Z"},
    "BE": {0: "M0 5H12V31H0Z", 1: "M12 5H24V31H12Z", 2: "M24 5H36V31H24Z"},
    "BF": {1: "M0 5H36V18H0Z"},
    "BG": {1: "M0 22H36V31H0Z"},
    "BJ": {1: "M14 18H36V31H14Z", 2: "M0 5H14V31H0Z"},
    "BO": {2: "M0 5H36V13H0Z"},
    "BQ": {1: "M0 31L36 5V31Z", 2: "M0 5H13.25L0 15.833Z"},
    "BS": {3: "M0 5L17.5 18L0 31Z"},
    "BT": {1: "M0 5H36L0 31Z"},
    "BY": {1: "M6 5H36V23H6Z", 2: "M0 5H6V31H0Z"},
    "BZ": {1: "M0 7H36V29H0Z"},
    "CF": {3: "M0 24.5H36V31H0Z"},
    "CG": {1: "M0 31L26 5H36L10 31Z", 2: "M10 31L36 5V31Z"},
    "CI": {2: "M24 5H36V31H24Z"},
    "CL": {1: "M13 5H36V18H13Z", 2: "M0 18H36V31H0Z"},
    "CM": {1: "M0 5H12V31H0Z"},
    "CO": {2: "M0 24.5H36V31H0Z"},
    "CP": {1: "M0 5H12V31H0Z"},
    "CQ": {1: "M0 5H21V15H36V21H21V31H15V21H0Z"},
    "CU": {2: "M0 5L18 18L0 31Z"},
    "CX": {1: "M0 5H36V31Z"},
    "CZ": {1: "M0 5H36V18H0Z", 2: "M0 5L17.5 18L0 31Z"},
    "DE": {1: "M0 13.6667H36V22.3333H0Z", 2: "M0 5H36V13.6667H0Z"},
    "DJ": {1: "M0 18H36V31H0Z", 2: "M0 5L17.5 18L0 31Z"},
    "DO": {1: "M20 5H36V16H20Z", 2: "M0 20H16V31H0Z"},
    "DZ": {1: "M18 5H36V31H18Z"},
    "EA": {1: "M0 11.5H36V24.5H0Z"},
    "EC": {1: "M0 18H36V24.5H0Z", 2: "M0 5H36V18H0Z"},
    "EE": {1: "M0 5H36V13.6667H0Z", 2: "M0 22.3333H36V31H0Z"},
    "EG": {2: "M0 5H36V13H0Z"},
    "EH": {1: "M0 22.5H36V31H0Z", 3: "M0 5L12 18L0 31Z"},
    "ER": {1: "M0 18H36V31H0Z", 2: "M0 5L36 18L0 31Z"},
    "ES": {1: "M0 11.5H36V24.5H0Z"},
    "ET": {1: "M0 5H36V13.6667H0Z", 2: "M0 22.3333H36V31H0Z"},
}


def artwork(code, source):
    flag = ET.parse(source).getroot()
    flag.attrib.update(viewBox="0 5 36 26", x="2", y="6", width="28", height="20",
                       preserveAspectRatio="none", overflow="hidden", fill="#30283B")
    if code in SQUARE_FLAGS:
        flag.attrib.update(viewBox="5 5 26 26", x="6", width="20")
    # Paint through the original radius-4 corners without zooming the emblem.
    base = flag[0].get("fill")
    for index, path in FIELDS.get(code, {}).items():
        flag[index].set("d", path)
    if code == "ZW":
        # Stack the seven equal stripes behind the outlined triangle and bird.
        triangle, star, bird, detail, border, green, yellow, red, black = flag
        base = green.get("fill")
        step = 26 / 7
        for band, indices in ((yellow, (1, 5)), (red, (2, 4)), (black, (3,))):
            band.set("d", " ".join(f"M0 {5 + i * step}h36v{step}H0Z" for i in indices))
        outline = ET.Element("path", fill="#141414", d="M0 5H1.4L18.4 18L1.4 31H0Z")
        triangle.set("d", "M0 5L17 18L0 31Z")
        flag[:] = [yellow, red, black, outline, triangle, star, bird, detail, border]
    elif code == "IC":
        base = "#FFD342"
        flag[0].set("fill", base)
        flag[1].set("d", "M0 5H12V31H0Z")
        flag[2].set("fill", "#2885CC")
    elif code in ("AC", "AI", "AU", "BM", "CK", "DG", "FJ", "FK", "GS", "HM", "IO", "KY", "MS", "NU", "NZ", "PN", "SH", "TA", "TC", "TV", "VG"):
        # Continue the clipped Union Jack diagonal to the square corner.
        ET.SubElement(flag, "path", fill="#EEE", d="M0 5h3.34L7 7.57V9H3.81L0 6.33Z")
        ET.SubElement(flag, "path", fill="#CF1B2B", d="M0 5.72V5h.72l5.71 4H4.69Z")
    elif code in ("US", "UM"):
        # Retain the compact Twemoji star field and seven stripes under the canton.
        flag[1].set("d", " ".join(f"M0 {y}h36v2H0Z" for y in range(7, 30, 4)))
        flag[2].set("d", "M0 5H18V19H0Z")
    elif code == "UG":
        for i, band in enumerate(reversed(flag[:6])):
            band.set("d", f"M0 {5+i*26/6}h36v{26/6}H0Z")
    elif code == "UY":
        base = "#EEE"
        stripe = 26 / 9
        flag[0].set("d", " ".join(f"M0 {5+i*stripe}h36v{stripe}H0Z" for i in (1, 3, 5, 7)))
        flag[1].set("d", f"M0 5H16v{5*stripe}H0Z")
        del flag[2:4]
    elif code == "RW":
        # Fit the original 16-unit sun inside the 13-unit blue band.
        for element in flag[3:]:
            element.set("transform", "translate(28 11.5) scale(.6923 .7) translate(-26 -13)")
    elif code == "QA":
        # Nine evenly spaced white points along the full height of the hoist.
        teeth = " ".join(
            f"L16.295 {5 + (i + .5) * 26 / 9}L11 {5 + (i + 1) * 26 / 9}"
            for i in range(9)
        )
        flag[1].set("d", f"M0 5H11{teeth}H0Z")
    elif code == "RS":
        # The source combines the top stripe and shield in one path.
        shield = flag[2].get("d").split("z", 1)[1]
        flag[2].set("d", "M0 5H36V13H0Z" + shield)
    elif code == "PW":
        flag[1].set("transform", "translate(14.8 0) scale(.989010989 1) translate(-14.8 0)")
    elif code == "MX":
        # Keep a margin around the wreath inside the equal-width centre band.
        emblem = ET.Element("g", transform="translate(18 18) scale(.86) translate(-18 -18)")
        emblem.extend(flag[3:])
        flag[3:] = [emblem]
    elif code == "MY":
        stripe = 26 / 14
        flag[1].set("d", " ".join(f"M0 {5 + i * stripe}h36v{stripe}H0Z" for i in range(0, 14, 2)))
        flag[2].set("d", f"M0 5H18v{8 * stripe}H0Z")
    elif code == "MK":
        # Continue the four yellow diagonal rays to the new corners.
        for x, dx in ((0, 5.5), (36, -5.5)):
            for y in (5, 31):
                flag.insert(1, ET.Element("path", fill="#FFE600", d=f"M{x} {y}h{dx}L18 18Z"))
    elif code == "LR":
        stripe = 26 / 11
        flag[1].set("d", " ".join(f"M0 {5 + i * stripe}h36v{stripe}H0Z" for i in range(1, 11, 2)))
        flag[2].set("d", f"M0 5H12v{5 * stripe}H0Z")
    elif code in ("JP", "KR", "IN", "LA"):
        # Cancel the slight horizontal stretch of the 36:26 source in a 28:20 face.
        emblem = ET.Element("g", transform="translate(18 18) scale(.989010989 1) translate(-18 -18)")
        start = {"JP": 1, "KR": 1, "IN": 3, "LA": 2}[code]
        emblem.extend(flag[start:])
        flag[start:] = [emblem]
    elif code == "GB":
        # Extend the four offset red diagonals to the rectangular corners.
        base = "#EEE"
        flag[1].set("d", "M0 5.4L10.86 13H7.372L0 7.84Z M36 5.4L25.14 13H23V12.057L33.08 5H36Z "
                         "M0 30.6L10.86 23H13V23.943L2.92 31H0Z M36 30.6L25.14 23H28.627L36 28.16Z")
        del flag[2]
    elif code == "GR":
        # Equal ninths. The square canton spans the first five stripes.
        stripe = 26 / 9
        side = 5 * stripe
        white = flag[1]
        white.set("d", " ".join(
            f"M{side if i < 5 else 0} {5 + stripe * i}H36v{stripe}H{side if i < 5 else 0}Z"
            for i in (1, 3, 5, 7)
        ))
        cross = flag[3]
        cross.set("d", f"M{2*stripe} 5h{stripe}v{side}h{-stripe}Z M0 {5+2*stripe}h{side}v{stripe}H0Z")
        flag[:] = [white, cross]
    elif code == "BH":
        base = flag[1].get("fill")
        flag[0].set("d", "M0 5H8L14.081 7.6L8 10.2L14.081 12.8L8 15.4L14.081 18L8 20.6L14.081 23.2L8 25.8L14.081 28.4L8 31H0Z")
    elif code == "BW":
        base = flag[1].get("fill")
    elif code == "CM":
        base = flag[2].get("fill")
    elif code == "CD":
        star = flag[1].get("d").split("z", 1)[0]
        flag[1].set("d", star + "zM0 24.75L33 5H36V11.25L3 31H0Z")
        flag[2].set("d", "M0 26.1L35.167 5H36V9.9L.833 31H0Z")
    elif code in ("AD", "AF"):
        left, right = (1, 0) if code == "AD" else (0, 1)
        flag[left].set("d", "M0 5H12V31H0Z")
        flag[right].set("d", "M24 5H36V31H24Z")
        base = flag[2].get("fill")
    elif code == "AE":
        flag[0].set("d", "M9 5H36V14H9Z")
        flag[2].set("d", "M9 22H36V31H9Z")
        flag[3].set("d", "M0 5H9V31H0Z")
        base = "#EEE"
    elif code == "AG":
        base = "#CE1126"
    elif code == "AM":
        flag[0].set("d", "M0 5H36V13.6667H0Z")
        flag[1].set("d", "M0 22.3333H36V31H0Z")
        flag[2].set("d", "M0 13.6667H36V22.3333H0Z")
    elif code == "AO":
        flag[1].set("d", "M0 5H36V18H0Z")
    elif code == "AS":
        flag[1].set("d", "M0 18L36 5V31Z")
        flag[2].set("d", "M3.944 18L36 6.45V29.55Z")
    elif code == "AT":
        base = "#ED2939"
        flag[0].set("d", "M0 13.6667H36V22.3333H0Z")
        del flag[1]
    elif code == "AW":
        flag[3].set("d", "M0 22.055H36V24.027H0ZM0 26H36V27.972H0Z")
    elif code == "AX":
        base = "#0053A5"
    elif code == "AZ":
        flag[1].set("d", "M0 5H36V13.6667H0Z")
        flag[3].set("d", "M0 22.3333H36V31H0Z")
    if code != "NP":
        flag.insert(0, ET.Element("rect", x="0", y="5", width="36", height="26", fill=base))
    palette = PALETTE
    for first_group, colours in (("D", DE_PALETTE), ("F", FGH_PALETTE),
                                 ("I", IJKL_PALETTE), ("M", MNO_PALETTE),
                                 ("P", PQR_PALETTE), ("S", STU_PALETTE),
                                 ("V", VWX_PALETTE), ("Y", YZ_PALETTE)):
        if code[0] >= first_group:
            palette = palette | colours
    if code in SUBDIVISIONS:
        palette = palette | {"#CE1124": "#F33346", "#3E9A00": "#1AAA65"}
    for element in flag.iter():
        for attribute in ("fill", "stroke"):
            colour = element.get(attribute)
            if colour in palette:
                element.set(attribute, palette[colour])
    return ET.tostring(flag, encoding="unicode")
