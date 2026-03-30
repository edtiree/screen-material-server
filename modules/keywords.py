"""Keyword extraction and emoji mapping module."""


# Keyword -> emoji mapping dictionary
KEYWORD_EMOJI_MAP = {
    # Technology
    "컴퓨터": "💻", "코딩": "💻", "프로그래밍": "💻", "소프트웨어": "💻", "개발": "💻",
    "computer": "💻", "code": "💻", "programming": "💻", "software": "💻", "developer": "💻",
    "폰": "📱", "스마트폰": "📱", "모바일": "📱", "앱": "📱", "어플": "📱",
    "phone": "📱", "mobile": "📱", "app": "📱", "smartphone": "📱",
    "인터넷": "🌐", "웹": "🌐", "온라인": "🌐", "사이트": "🌐",
    "internet": "🌐", "web": "🌐", "online": "🌐", "website": "🌐",
    "데이터": "📊", "통계": "📊", "분석": "📊", "차트": "📊", "그래프": "📊",
    "data": "📊", "chart": "📊", "graph": "📊", "analytics": "📊", "statistics": "📊",
    "인공지능": "🤖", "ai": "🤖", "머신러닝": "🤖", "딥러닝": "🤖", "로봇": "🤖",
    "artificial": "🤖", "intelligence": "🤖", "machine": "🤖", "robot": "🤖",
    "카메라": "📷", "사진": "📷", "촬영": "📷",
    "camera": "📷", "photo": "📷",
    "영상": "🎬", "비디오": "🎬", "유튜브": "🎬", "동영상": "🎬",
    "video": "🎬", "youtube": "🎬", "film": "🎬",
    "게임": "🎮", "플레이": "🎮",
    "game": "🎮", "gaming": "🎮", "play": "🎮",
    "보안": "🔒", "해킹": "🔒", "암호": "🔒", "비밀번호": "🔒",
    "security": "🔒", "password": "🔒", "hack": "🔒", "encrypt": "🔒",
    "클라우드": "☁️", "서버": "☁️",
    "cloud": "☁️", "server": "☁️",
    # Finance/Business
    "돈": "💰", "비용": "💰", "가격": "💰", "금액": "💰", "수익": "💰", "매출": "💰",
    "money": "💰", "finance": "💰", "cost": "💰", "price": "💰", "revenue": "💰", "profit": "💰",
    "투자": "💹", "주식": "💹", "펀드": "💹", "자산": "💹",
    "investment": "💹", "stock": "💹", "fund": "💹", "asset": "💹",
    "성장": "📈", "상승": "📈", "증가": "📈", "올라": "📈",
    "growth": "📈", "increase": "📈", "rise": "📈", "up": "📈",
    "하락": "📉", "감소": "📉", "떨어": "📉", "줄어": "📉",
    "decline": "📉", "decrease": "📉", "drop": "📉", "down": "📉",
    "회사": "🏢", "기업": "🏢", "비즈니스": "🏢", "사업": "🏢",
    "company": "🏢", "business": "🏢", "corporate": "🏢",
    "마케팅": "📣", "홍보": "📣", "광고": "📣", "브랜드": "📣",
    "marketing": "📣", "advertising": "📣", "brand": "📣",
    # People
    "사람": "👥", "팀": "👥", "그룹": "👥", "사회": "👥",
    "people": "👥", "team": "👥", "group": "👥", "society": "👥",
    "리더": "👤", "대표": "👤", "사장": "👤", "대통령": "👤",
    "leader": "👤", "president": "👤", "ceo": "👤",
    "가족": "👨‍👩‍👧‍👦", "부모": "👨‍👩‍👧‍👦", "자녀": "👨‍👩‍👧‍👦",
    "family": "👨‍👩‍👧‍👦", "parent": "👨‍👩‍👧‍👦", "children": "👨‍👩‍👧‍👦",
    # Education
    "공부": "📚", "학습": "📚", "교육": "📚", "책": "📚", "독서": "📚",
    "learn": "📚", "study": "📚", "education": "📚", "book": "📚", "read": "📚",
    "학교": "🏫", "대학": "🏫", "수업": "🏫",
    "school": "🏫", "university": "🏫", "class": "🏫",
    "아이디어": "💡", "생각": "💡", "창의": "💡", "혁신": "💡", "발명": "💡",
    "idea": "💡", "think": "💡", "creative": "💡", "innovation": "💡", "invent": "💡",
    "연구": "🔬", "과학": "🔬", "실험": "🔬",
    "research": "🔬", "science": "🔬", "experiment": "🔬",
    # Emotions
    "행복": "😊", "기쁨": "😊", "즐거": "😊",
    "happy": "😊", "joy": "😊", "glad": "😊",
    "슬픔": "😢", "울": "😢", "눈물": "😢",
    "sad": "😢", "cry": "😢", "tear": "😢",
    "화": "😠", "분노": "😠", "짜증": "😠",
    "angry": "😠", "rage": "😠", "fury": "😠",
    "걱정": "😟", "불안": "😟", "두려": "😟", "공포": "😟",
    "worry": "😟", "anxiety": "😟", "fear": "😟",
    "놀라": "😲", "충격": "😲", "깜짝": "😲",
    "surprise": "😲", "shock": "😲", "amazing": "😲",
    # Nature
    "세계": "🌍", "글로벌": "🌍", "국제": "🌍", "지구": "🌍",
    "world": "🌍", "global": "🌍", "earth": "🌍", "international": "🌍",
    "환경": "🌱", "친환경": "🌱", "자연": "🌱", "생태": "🌱",
    "environment": "🌱", "nature": "🌱", "eco": "🌱", "green": "🌱",
    "날씨": "🌤️", "기후": "🌤️", "온도": "🌤️",
    "weather": "🌤️", "climate": "🌤️", "temperature": "🌤️",
    "바다": "🌊", "해양": "🌊", "물": "🌊",
    "ocean": "🌊", "sea": "🌊", "water": "🌊",
    # Time
    "시간": "⏰", "일정": "⏰", "스케줄": "⏰", "기한": "⏰",
    "time": "⏰", "schedule": "⏰", "deadline": "⏰", "clock": "⏰",
    "미래": "🔮", "앞으로": "🔮", "전망": "🔮", "예측": "🔮",
    "future": "🔮", "forecast": "🔮", "predict": "🔮",
    "역사": "🏛️", "과거": "🏛️", "전통": "🏛️",
    "history": "🏛️", "past": "🏛️", "tradition": "🏛️",
    # Status
    "위험": "⚠️", "주의": "⚠️", "경고": "⚠️", "조심": "⚠️",
    "warning": "⚠️", "danger": "⚠️", "caution": "⚠️", "risk": "⚠️",
    "확인": "✅", "맞": "✅", "정확": "✅", "올바": "✅", "성공": "✅",
    "check": "✅", "correct": "✅", "right": "✅", "success": "✅",
    "틀리": "❌", "잘못": "❌", "오류": "❌", "실패": "❌", "에러": "❌",
    "wrong": "❌", "error": "❌", "mistake": "❌", "fail": "❌",
    "중요": "⭐", "핵심": "⭐", "포인트": "⭐", "비결": "⭐",
    "important": "⭐", "key": "⭐", "point": "⭐", "essential": "⭐",
    "문제": "❓", "질문": "❓", "왜": "❓",
    "question": "❓", "problem": "❓", "why": "❓",
    "답": "💬", "해결": "💬", "방법": "💬", "솔루션": "💬",
    "answer": "💬", "solution": "💬", "method": "💬",
    # Health
    "건강": "💪", "운동": "💪", "체력": "💪", "피트니스": "💪",
    "health": "💪", "exercise": "💪", "fitness": "💪", "workout": "💪",
    "음식": "🍽️", "요리": "🍽️", "식사": "🍽️", "먹": "🍽️", "맛": "🍽️",
    "food": "🍽️", "cook": "🍽️", "meal": "🍽️", "eat": "🍽️", "taste": "🍽️",
    "병원": "🏥", "의사": "🏥", "치료": "🏥", "질병": "🏥",
    "hospital": "🏥", "doctor": "🏥", "treatment": "🏥", "disease": "🏥",
    "잠": "😴", "수면": "😴", "피곤": "😴", "휴식": "😴",
    "sleep": "😴", "rest": "😴", "tired": "😴",
    # Travel
    "여행": "✈️", "비행기": "✈️", "해외": "✈️",
    "travel": "✈️", "flight": "✈️", "abroad": "✈️",
    "자동차": "🚗", "차": "🚗", "운전": "🚗", "드라이브": "🚗",
    "car": "🚗", "drive": "🚗", "vehicle": "🚗",
    "집": "🏠", "부동산": "🏠", "아파트": "🏠", "주택": "🏠",
    "home": "🏠", "house": "🏠", "real estate": "🏠", "apartment": "🏠",
    # Numbers
    "첫번째": "1️⃣", "첫째": "1️⃣", "먼저": "1️⃣", "첫": "1️⃣",
    "first": "1️⃣", "one": "1️⃣",
    "두번째": "2️⃣", "둘째": "2️⃣",
    "second": "2️⃣", "two": "2️⃣",
    "세번째": "3️⃣", "셋째": "3️⃣",
    "third": "3️⃣", "three": "3️⃣",
    "비교": "⚖️", "차이": "⚖️", "대": "⚖️",
    "compare": "⚖️", "versus": "⚖️", "difference": "⚖️",
    "목록": "📋", "리스트": "📋", "정리": "📋",
    "list": "📋", "organize": "📋", "summary": "📋",
    # Media
    "음악": "🎵", "노래": "🎵",
    "music": "🎵", "song": "🎵",
    "뉴스": "📰", "기사": "📰", "언론": "📰",
    "news": "📰", "article": "📰", "media": "📰",
    "디자인": "🎨", "예술": "🎨", "미술": "🎨", "그림": "🎨",
    "design": "🎨", "art": "🎨", "draw": "🎨",
    # Law
    "법": "⚖️", "규칙": "⚖️", "정책": "⚖️", "규정": "⚖️",
    "law": "⚖️", "rule": "⚖️", "policy": "⚖️", "regulation": "⚖️",
}

# Korean particles
KOREAN_PARTICLES = [
    "은", "는", "이", "가", "을", "를", "에", "에서", "의", "도",
    "로", "으로", "와", "과", "에게", "한테", "께", "처럼", "만큼",
    "보다", "부터", "까지", "마다", "라고", "이라고", "만", "든지",
    "이나", "나", "이란", "란", "이야", "야",
]

# Korean stopwords
KOREAN_STOPWORDS = {
    "그", "이", "저", "것", "수", "등", "때", "좀", "더", "덜",
    "안", "못", "잘", "또", "다", "매우", "너무", "아주", "정말",
    "진짜", "바로", "그냥", "약간", "거의", "하는", "있는", "되는",
    "하고", "있고", "되고", "해서", "있어서", "이런", "그런", "저런",
    "하면", "되면", "있으면", "그래서", "그런데", "하지만", "그리고",
    "그러면", "따라서", "때문에",
}


def extract_keywords_korean(text: str, top_n: int = 3) -> list[str]:
    """Extract keywords from Korean text (particle removal)."""
    words = text.split()
    keywords = []
    for word in words:
        clean = word.strip(".,!?;:'\"()[]{}~\u2026\u00b7")
        for particle in sorted(KOREAN_PARTICLES, key=len, reverse=True):
            if clean.endswith(particle) and len(clean) > len(particle) + 1:
                clean = clean[: -len(particle)]
                break
        if len(clean) >= 2 and clean not in KOREAN_STOPWORDS:
            keywords.append(clean)
    return keywords[:top_n]


def extract_keywords_english(text: str, top_n: int = 3) -> list[str]:
    """Extract keywords from English text (RAKE or fallback)."""
    try:
        from rake_nltk import Rake
        r = Rake()
        r.extract_keywords_from_text(text)
        phrases = r.get_ranked_phrases()[:top_n]
        keywords = []
        for phrase in phrases:
            for word in phrase.split():
                if len(word) > 2:
                    keywords.append(word)
                    if len(keywords) >= top_n:
                        break
            if len(keywords) >= top_n:
                break
        return keywords[:top_n]
    except ImportError:
        stopwords = {
            "the", "a", "an", "is", "are", "was", "were", "be", "been",
            "being", "have", "has", "had", "do", "does", "did", "will",
            "would", "could", "should", "may", "might", "can", "shall",
            "to", "of", "in", "for", "on", "with", "at", "by", "from",
            "as", "into", "through", "during", "before", "after", "and",
            "but", "or", "nor", "not", "so", "yet", "both", "either",
            "this", "that", "these", "those", "it", "its", "i", "you",
            "he", "she", "we", "they", "me", "him", "her", "us", "them",
            "my", "your", "his", "our", "their", "what", "which", "who",
        }
        words = text.lower().split()
        keywords = [
            w.strip(".,!?;:'\"()[]{}") for w in words
            if w.strip(".,!?;:'\"()[]{}") not in stopwords and len(w) > 2
        ]
        return keywords[:top_n]


def match_emoji(keywords: list[str]) -> str:
    """Return the best matching emoji for the keyword list."""
    for kw in keywords:
        kw_lower = kw.lower()
        if kw_lower in KEYWORD_EMOJI_MAP:
            return KEYWORD_EMOJI_MAP[kw_lower]
        for map_key, emoji_val in KEYWORD_EMOJI_MAP.items():
            if map_key in kw_lower or kw_lower in map_key:
                return emoji_val
    return "📌"


def extract_keywords_with_emoji(
    text: str, language: str = "ko"
) -> tuple[list[str], str]:
    """Extract keywords + best emoji from a sentence."""
    if language in ("ko", "korean"):
        keywords = extract_keywords_korean(text)
    else:
        keywords = extract_keywords_english(text)

    icon = match_emoji(keywords)
    return keywords, icon
