
import streamlit as st
import requests
import math
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import unquote

# ==========================================
# 1. 기본 설정
# ==========================================

st.set_page_config(
    page_title="기상청 날씨 정보",
    page_icon="🌤️",
    layout="wide"
)

KST = ZoneInfo("Asia/Seoul")

BASE_URL = (
    "https://apis.data.go.kr/1360000/"
    "VilageFcstInfoService_2.0"
)

# ==========================================
# 2. 디자인
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #F3F6FA;
}

.main-title {
    background: #163B65;
    padding: 25px;
    border-radius: 12px;
    color: white;
    margin-bottom: 20px;
}

.main-title h1 {
    color: white;
    margin: 0;
}

.main-title p {
    color: #DCE8F5;
}

.current-card {
    background: white;
    border-radius: 15px;
    padding: 25px;
    border: 1px solid #DCE3EC;
    text-align: center;
    min-height: 190px;
}

.current-temp {
    font-size: 65px;
    font-weight: 800;
    color: #163B65;
}

.current-weather {
    font-size: 22px;
    color: #40536A;
}

.info-card {
    background: white;
    border: 1px solid #DCE3EC;
    border-radius: 12px;
    padding: 18px;
    text-align: center;
    margin-bottom: 12px;
}

.info-value {
    font-size: 25px;
    font-weight: bold;
    color: #163B65;
}

.info-label {
    font-size: 14px;
    color: #718096;
}

.forecast-card {
    background: white;
    border: 1px solid #DCE3EC;
    border-radius: 13px;
    padding: 15px;
    height: 100%;
}

.forecast-heading {
    background: #163B65;
    color: white;
    padding: 12px;
    border-radius: 8px;
    text-align: center;
    font-weight: bold;
    margin-bottom: 15px;
}

.period-card {
    background: #F3F6FA;
    border-radius: 9px;
    padding: 13px;
    margin-bottom: 10px;
}

.period-title {
    font-weight: bold;
    color: #163B65;
    font-size: 17px;
}

.period-temp {
    font-size: 25px;
    font-weight: bold;
    color: #263F5C;
    margin: 5px 0;
}

.small-info {
    font-size: 13px;
    color: #566579;
    line-height: 1.8;
}

.section-title {
    color: #163B65;
    font-size: 23px;
    font-weight: bold;
    margin-top: 25px;
    margin-bottom: 15px;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. 지역 목록
# ==========================================

REGIONS = {
    "서울특별시": [
        "종로구", "중구", "용산구", "성동구", "광진구",
        "동대문구", "중랑구", "성북구", "강북구", "도봉구",
        "노원구", "은평구", "서대문구", "마포구", "양천구",
        "강서구", "구로구", "금천구", "영등포구", "동작구",
        "관악구", "서초구", "강남구", "송파구", "강동구"
    ],
    "부산광역시": [
        "중구", "서구", "동구", "영도구", "부산진구",
        "동래구", "남구", "북구", "해운대구", "사하구",
        "금정구", "강서구", "연제구", "수영구", "사상구",
        "기장군"
    ],
    "대구광역시": [
        "중구", "동구", "서구", "남구", "북구",
        "수성구", "달서구", "달성군", "군위군"
    ],
    "인천광역시": [
        "중구", "동구", "미추홀구", "연수구", "남동구",
        "부평구", "계양구", "서구", "강화군", "옹진군"
    ],
    "광주광역시": [
        "동구", "서구", "남구", "북구", "광산구"
    ],
    "대전광역시": [
        "동구", "중구", "서구", "유성구", "대덕구"
    ],
    "울산광역시": [
        "중구", "남구", "동구", "북구", "울주군"
    ],
    "세종특별자치시": ["세종시"],
    "경기도": [
        "수원시", "용인시", "고양시", "화성시", "성남시",
        "부천시", "남양주시", "안산시", "평택시", "안양시",
        "시흥시", "파주시", "김포시", "의정부시", "광주시",
        "하남시", "광명시", "군포시", "양주시", "오산시",
        "이천시", "구리시", "안성시", "포천시", "의왕시",
        "양평군", "여주시", "동두천시", "과천시", "가평군",
        "연천군"
    ],
    "강원특별자치도": [
        "춘천시", "원주시", "강릉시", "동해시", "태백시",
        "속초시", "삼척시", "홍천군", "횡성군", "영월군",
        "평창군", "정선군", "철원군", "화천군", "양구군",
        "인제군", "고성군", "양양군"
    ],
    "충청북도": [
        "청주시", "충주시", "제천시", "보은군", "옥천군",
        "영동군", "증평군", "진천군", "괴산군", "음성군",
        "단양군"
    ],
    "충청남도": [
        "천안시", "공주시", "보령시", "아산시", "서산시",
        "논산시", "계룡시", "당진시", "금산군", "부여군",
        "서천군", "청양군", "홍성군", "예산군", "태안군"
    ],
    "전북특별자치도": [
        "전주시", "군산시", "익산시", "정읍시", "남원시",
        "김제시", "완주군", "진안군", "무주군", "장수군",
        "임실군", "순창군", "고창군", "부안군"
    ],
    "전라남도": [
        "목포시", "여수시", "순천시", "나주시", "광양시",
        "담양군", "곡성군", "구례군", "고흥군", "보성군",
        "화순군", "장흥군", "강진군", "해남군", "영암군",
        "무안군", "함평군", "영광군", "장성군", "완도군",
        "진도군", "신안군"
    ],
    "경상북도": [
        "포항시", "경주시", "김천시", "안동시", "구미시",
        "영주시", "영천시", "상주시", "문경시", "경산시",
        "의성군", "청송군", "영양군", "영덕군", "청도군",
        "고령군", "성주군", "칠곡군", "예천군", "봉화군",
        "울진군", "울릉군", "군위군"
    ],
    "경상남도": [
        "창원시", "진주시", "통영시", "사천시", "김해시",
        "밀양시", "거제시", "양산시", "의령군", "함안군",
        "창녕군", "고성군", "남해군", "하동군", "산청군",
        "함양군", "거창군", "합천군"
    ],
    "제주특별자치도": [
        "제주시", "서귀포시"
    ]
}


# ==========================================
# 4. 지역 위도, 경도 검색
# geopy 없이 requests만 사용
# ==========================================

@st.cache_data(ttl=86400 * 30)
def get_region_coordinates(province, district):

    url = "https://nominatim.openstreetmap.org/search"

    params = {
        "q": f"{district}, {province}, South Korea",
        "format": "jsonv2",
        "limit": 1,
        "countrycodes": "kr"
    }

    headers = {
        "User-Agent": "KMAWeatherStreamlitSchoolProject/1.0"
    }

    response = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=20
    )

    response.raise_for_status()

    results = response.json()

    if not results:
        raise ValueError(
            "선택한 지역의 좌표를 찾을 수 없습니다."
        )

    lat = float(results[0]["lat"])
    lon = float(results[0]["lon"])

    return lat, lon


# ==========================================
# 5. 기상청 격자 좌표 변환
# ==========================================

def convert_grid(lat, lon):

    RE = 6371.00877
    GRID = 5.0
    SLAT1 = 30.0
    SLAT2 = 60.0
    OLON = 126.0
    OLAT = 38.0
    XO = 43
    YO = 136

    DEGRAD = math.pi / 180.0

    re = RE / GRID
    slat1 = SLAT1 * DEGRAD
    slat2 = SLAT2 * DEGRAD
    olon = OLON * DEGRAD
    olat = OLAT * DEGRAD

    sn = math.tan(math.pi * 0.25 + slat2 * 0.5) / \
         math.tan(math.pi * 0.25 + slat1 * 0.5)

    sn = math.log(math.cos(slat1) / math.cos(slat2)) / \
         math.log(sn)

    sf = math.tan(math.pi * 0.25 + slat1 * 0.5)
    sf = (sf ** sn) * math.cos(slat1) / sn

    ro = math.tan(math.pi * 0.25 + olat * 0.5)
    ro = re * sf / (ro ** sn)

    ra = math.tan(math.pi * 0.25 + lat * DEGRAD * 0.5)
    ra = re * sf / (ra ** sn)

    theta = lon * DEGRAD - olon

    if theta > math.pi:
        theta -= 2.0 * math.pi

    if theta < -math.pi:
        theta += 2.0 * math.pi

    theta *= sn

    x = ra * math.sin(theta) + XO
    y = ro - ra * math.cos(theta) + YO

    return int(x + 1.5), int(y + 1.5)


# ==========================================
# 6. 기상청 API 요청
# ==========================================

def get_api_data(api_name, service_key, params):

    url = f"{BASE_URL}/{api_name}"

    request_params = {
        "serviceKey": service_key,
        "pageNo": 1,
        "numOfRows": 1000,
        "dataType": "JSON",
        **params
    }

    response = requests.get(
        url,
        params=request_params,
        timeout=25
    )

    response.raise_for_status()

    try:
        data = response.json()
    except ValueError:
        raise ValueError(
            "API 응답을 JSON으로 변환하지 못했습니다. "
            "인증키를 확인해 주세요."
        )

    result = data.get("response", {})
    header = result.get("header", {})

    if str(header.get("resultCode")) != "00":
        raise ValueError(
            "기상청 API 오류: "
            + str(header.get("resultCode"))
            + " / "
            + str(header.get("resultMsg"))
        )

    items = result.get("body", {}).get(
        "items", {}
    ).get("item", [])

    if isinstance(items, dict):
        items = [items]

    return items


# ==========================================
# 7. 발표 시각 계산
# ==========================================

def get_latest_forecast_base():

    now = datetime.now(KST) - timedelta(minutes=10)

    hours = [23, 20, 17, 14, 11, 8, 5, 2]

    for hour in hours:

        candidate = now.replace(
            hour=hour,
            minute=0,
            second=0,
            microsecond=0
        )

        if candidate <= now:
            return candidate

    return (now - timedelta(days=1)).replace(
        hour=23,
        minute=0,
        second=0,
        microsecond=0
    )


def get_latest_observation_base():

    now = datetime.now(KST) - timedelta(minutes=10)

    return now.replace(
        minute=0,
        second=0,
        microsecond=0
    )


# ==========================================
# 8. 날씨 데이터 가져오기
# ==========================================

@st.cache_data(ttl=600)
def load_weather(service_key, nx, ny):

    base = get_latest_forecast_base()

    forecast_items = []

    last_error = None

    for i in range(4):

        check_base = base - timedelta(hours=3 * i)

        try:

            forecast_items = get_api_data(
                "getVilageFcst",
                service_key,
                {
                    "base_date": check_base.strftime("%Y%m%d"),
                    "base_time": check_base.strftime("%H00"),
                    "nx": nx,
                    "ny": ny
                }
            )

            if forecast_items:
                break

        except Exception as e:
            last_error = e

    if not forecast_items:
        raise ValueError(
            f"단기예보 조회 실패: {last_error}"
        )

    observation_items = []

    obs_base = get_latest_observation_base()

    for i in range(2):

        check_base = obs_base - timedelta(hours=i)

        try:

            observation_items = get_api_data(
                "getUltraSrtNcst",
                service_key,
                {
                    "base_date": check_base.strftime("%Y%m%d"),
                    "base_time": check_base.strftime("%H00"),
                    "nx": nx,
                    "ny": ny
                }
            )

            if observation_items:
                break

        except Exception:
            continue

    return forecast_items, observation_items


# ==========================================
# 9. 데이터 정리
# ==========================================

def make_forecast_dict(items):

    result = {}

    for item in items:

        key = (
            item["fcstDate"],
            item["fcstTime"],
            item["category"]
        )

        result[key] = item["fcstValue"]

    return result


def make_observation_dict(items):

    result = {}

    for item in items:
        result[item["category"]] = item["obsrValue"]

    return result


def find_nearest_value(data, date, target_hour, category):

    date_string = date.strftime("%Y%m%d")

    candidates = []

    for (d, t, c), value in data.items():

        if d != date_string or c != category:
            continue

        hour = int(t[:2])

        candidates.append(
            (abs(hour - target_hour), hour, value)
        )

    if not candidates:
        return None

    candidates.sort(key=lambda x: (x[0], x[1]))

    return candidates[0][2]


def find_daily_extreme(data, date, category, mode):

    date_string = date.strftime("%Y%m%d")

    values = []

    for (d, t, c), value in data.items():

        if d == date_string and c == category:

            try:
                values.append(float(value))
            except (ValueError, TypeError):
                pass

    if values:
        return max(values) if mode == "MAX" else min(values)

    # TMX/TMN 자료가 없으면 시간별 TMP 사용
    temps = []

    for (d, t, c), value in data.items():

        if d == date_string and c == "TMP":

            try:
                temps.append(float(value))
            except (ValueError, TypeError):
                pass

    if not temps:
        return None

    return max(temps) if mode == "MAX" else min(temps)


# ==========================================
# 10. 날씨 상태
# ==========================================

def get_weather_status(pty, sky):

    try:
        pty = int(float(pty))
    except (ValueError, TypeError):
        pty = 0

    try:
        sky = int(float(sky))
    except (ValueError, TypeError):
        sky = 1

    precipitation = {
        1: ("🌧️", "비"),
        2: ("🌨️", "비/눈"),
        3: ("❄️", "눈"),
        4: ("🌦️", "소나기"),
        5: ("🌧️", "빗방울"),
        6: ("🌨️", "빗방울/눈날림"),
        7: ("❄️", "눈날림")
    }

    if pty in precipitation:
        return precipitation[pty]

    sky_status = {
        1: ("☀️", "맑음"),
        3: ("⛅", "구름많음"),
        4: ("☁️", "흐림")
    }

    return sky_status.get(sky, ("🌤️", "정보 없음"))


def format_number(value, unit=""):

    if value is None:
        return "-"

    try:
        return f"{float(value):g}{unit}"
    except (ValueError, TypeError):
        return "-"


# ==========================================
# 11. 웹앱 제목
# ==========================================

st.markdown("""
<div class="main-title">
    <h1>🌤️ 기상청 날씨 정보</h1>
    <p>대한민국 지역별 실시간 기온 및 3일간 날씨 예보</p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# 12. 지역 선택
# ==========================================

st.markdown(
    '<div class="section-title">📍 지역 선택</div>',
    unsafe_allow_html=True
)

col1, col2 = st.columns(2)

with col1:

    province = st.selectbox(
        "시·도 선택",
        list(REGIONS.keys())
    )

with col2:

    district = st.selectbox(
        "시·군·구 선택",
        REGIONS[province],
        key=f"district_{province}"
    )


# ==========================================
# 13. API 키 확인
# ==========================================

try:

    service_key = str(
        st.secrets["kma_api"]
    ).strip()

    service_key = unquote(service_key)

except Exception:

    st.error(
        "API 키를 찾을 수 없습니다. "
        "Streamlit Secrets에 kma_api를 등록해 주세요."
    )

    st.stop()


# ==========================================
# 14. 날씨 조회
# ==========================================

if st.button("🔍 선택한 지역 날씨 조회", type="primary"):

    try:

        with st.spinner("날씨 정보를 가져오는 중입니다..."):

            # 지역 좌표
            lat, lon = get_region_coordinates(
                province,
                district
            )

            # 기상청 격자 좌표
            nx, ny = convert_grid(lat, lon)

            # 기상청 자료
            forecast_items, observation_items = load_weather(
                service_key,
                nx,
                ny
            )

            forecast_data = make_forecast_dict(
                forecast_items
            )

            observation_data = make_observation_dict(
                observation_items
            )

        now = datetime.now(KST)
        today = now.date()

        # ======================================
        # 현재 날씨 정보
        # ======================================

        current_temp = observation_data.get("T1H")

        if current_temp is None:
            current_temp = find_nearest_value(
                forecast_data, today, now.hour, "TMP"
            )

        current_sky = find_nearest_value(
            forecast_data, today, now.hour, "SKY"
        )

        current_pty = observation_data.get("PTY")

        if current_pty is None:
            current_pty = find_nearest_value(
                forecast_data, today, now.hour, "PTY"
            )

        current_pop = find_nearest_value(
            forecast_data, today, now.hour, "POP"
        )

        current_reh = observation_data.get("REH")

        if current_reh is None:
            current_reh = find_nearest_value(
                forecast_data, today, now.hour, "REH"
            )

        icon, status = get_weather_status(
            current_pty, current_sky
        )

        today_max = find_daily_extreme(
            forecast_data, today, "TMX", "MAX"
        )

        today_min = find_daily_extreme(
            forecast_data, today, "TMN", "MIN"
        )

        # ======================================
        # 현재 날씨 출력
        # ======================================

        st.markdown("---")

        st.markdown(
            f'<div class="section-title">📍 {province} {district} 현재 날씨</div>',
            unsafe_allow_html=True
        )

        st.caption(
            "조회 시각: " + now.strftime("%Y년 %m월 %d일 %H:%M")
        )

        c1, c2 = st.columns([1.5, 1])

        with c1:

            st.markdown(
                f"""
                <div class="current-card">
                    <div class="current-weather">
                        {icon} {status}
                    </div>
                    <div class="current-temp">
                        {format_number(current_temp, "°")}
                    </div>
                    <div style="color:#718096;">
                        현재 기온
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with c2:

            st.markdown(
                f"""
                <div class="info-card">
                    <div class="info-label">오늘 최고 기온</div>
                    <div class="info-value">
                        {format_number(today_max, "°C")}
                    </div>
                    <hr>
                    <div class="info-label">오늘 최저 기온</div>
                    <div class="info-value">
                        {format_number(today_min, "°C")}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        a, b = st.columns(2)

        with a:

            st.markdown(
                f"""
                <div class="info-card">
                    <div class="info-label">강수확률</div>
                    <div class="info-value">
                        {format_number(current_pop, "%")}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with b:

            st.markdown(
                f"""
                <div class="info-card">
                    <div class="info-label">습도</div>
                    <div class="info-value">
                        {format_number(current_reh, "%")}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        # ======================================
        # 3일간 예보
        # ======================================

        st.markdown("---")

        st.markdown(
            '<div class="section-title">📅 앞으로 3일간의 날씨 예보</div>',
            unsafe_allow_html=True
        )

        st.caption(
            "오늘을 포함한 3일간의 예보입니다."
        )

        dates = [
            today + timedelta(days=i)
            for i in range(3)
        ]

        periods = [
            ("아침", 8, "🌅"),
            ("점심", 12, "☀️"),
            ("저녁", 18, "🌙")
        ]

        day_names = [
            "월요일", "화요일", "수요일",
            "목요일", "금요일", "토요일", "일요일"
        ]

        day_columns = st.columns(3)

        for i, date in enumerate(dates):

            with day_columns[i]:

                date_title = (
                    f"{date.month}월 {date.day}일 "
                    f"({day_names[date.weekday()]})"
                )

                html = f"""
                <div class="forecast-card">
                    <div class="forecast-heading">
                        {date_title}
                    </div>
                """

                for period_name, hour, period_icon in periods:

                    temp = find_nearest_value(
                        forecast_data, date, hour, "TMP"
                    )

                    sky = find_nearest_value(
                        forecast_data, date, hour, "SKY"
                    )

                    pty = find_nearest_value(
                        forecast_data, date, hour, "PTY"
                    )

                    pop = find_nearest_value(
                        forecast_data, date, hour, "POP"
                    )

                    reh = find_nearest_value(
                        forecast_data, date, hour, "REH"
                    )

                    weather_icon, weather_text = get_weather_status(
                        pty, sky
                    )

                    html += f"""
                    <div class="period-card">

                        <div class="period-title">
                            {period_icon} {period_name}
                        </div>

                        <div class="period-temp">
                            {format_number(temp, "°C")}
                        </div>

                        <div style="font-size:15px;">
                            {weather_icon} {weather_text}
                        </div>

                        <div class="small-info">
                            강수확률: {format_number(pop, "%")}<br>
                            습도: {format_number(reh, "%")}
                        </div>

                    </div>
                    """

                html += "</div>"

                st.markdown(
                    html,
                    unsafe_allow_html=True
                )

        # ======================================
        # 자료 출처
        # ======================================

        st.markdown("---")

        st.caption(
            "자료 제공: 기상청 공공데이터포털 단기예보 및 초단기실황"
        )

        st.caption(
            "※ 현재 기온과 습도는 관측값을 우선 사용합니다. "
            "관측값이 없으면 예보값으로 대체합니다."
        )

        st.caption(
            "※ 지역 중심 좌표를 기준으로 조회하므로 "
            "실제 거주 지역의 날씨와 차이가 있을 수 있습니다."
        )

        st.success("날씨 정보 조회가 완료되었습니다!")

    except Exception as e:

        st.error("날씨 정보를 가져오는 중 오류가 발생했습니다.")

        st.exception(e)

        st.info(
            "API 인증키 승인 상태, 지역 좌표 검색, "
            "기상청 API 신청 상태를 확인해 주세요."
        )

else:

    st.info(
        "시·도와 시·군·구를 선택한 후 "
        "'선택한 지역 날씨 조회' 버튼을 눌러주세요."
    )

    st.markdown("""
    **제공 기능**

    - 현재 기온 및 날씨 상태
    - 오늘 최고·최저 기온
    - 강수확률 및 습도
    - 오늘부터 3일간 아침·점심·저녁 예보
    """)
