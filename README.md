# 👕 What Should I Wear Today?

> 도시와 외출 시간만 고르면, 그 시간대 날씨에 맞는 옷차림과 챙길 것을 알려주는 웹앱

**Arts and Advanced Big Data · Week 6 · Open API Web Service**

---

## What is this?

매일 아침 "오늘 뭐 입지?" 고민을 줄여주는 실생활용 앱입니다.
공개 날씨 API인 **Open-Meteo**에서 시간별 예보를 받아와, 내가 실제로 밖에 있는 시간의 **체감온도**를 기준으로 옷차림을 추천합니다. 하루 평균 기온이 아니라 외출 시간만 보기 때문에, 아침 일찍 나가는 날과 낮에만 나가는 날의 추천이 달라집니다.

## Features

| 기능 | 설명 |
|---|---|
| 🏙️ City | 서울, 수원, 인천, 부산, 대구, 대전, 광주, 제주, 도쿄, 오사카 |
| 📅 Day | 오늘 / 내일 |
| ⏰ Time range | 외출하는 시간대 선택 (예: 9:00–21:00) |
| 👕 Outfit card | 체감온도 구간별 옷차림 추천 (8단계) |
| ☔ Umbrella | 비 올 확률 30% 이상이면 작은 우산, 60% 이상이면 우산 필수 |
| 🧥 Layers | 외출 중 체감온도 차이가 7° 이상이면 겹쳐 입기 + 가장 추운 시간 안내 |
| 💨 Wind / 🕶️ UV | 강풍(25 km/h 이상), 강한 자외선(UV 6 이상) 알림 |
| 📈 Charts | 시간별 기온·체감온도 그래프, 비 올 확률 그래프, 시간별 상세 표 |

## How it works

1. 선택한 도시의 위도·경도로 Open-Meteo API에 2일치 시간별 예보(기온, 체감온도, 강수확률, 풍속, 자외선)를 요청합니다.
2. 선택한 날짜와 외출 시간에 해당하는 시간만 골라냅니다.
3. 그 시간대의 **평균 체감온도**로 옷차림 구간을 정하고, 최대 강수확률·풍속·자외선으로 추가 팁을 만듭니다.
4. 같은 도시는 30분 동안 캐시해서 API를 반복 호출하지 않고, 서비스 오류가 나면 안내 메시지를 보여줍니다.

## Files

```
app.py            Streamlit 앱 (API 호출 + 추천 로직 + 화면 구성)
requirements.txt  배포에 필요한 라이브러리 (streamlit, requests, pandas)
README.md         이 문서
```

## Try it yourself

웹에서 바로 실행: Streamlit Community Cloud에 `main` 브랜치의 `app.py`로 배포

내 컴퓨터에서 실행:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Credits

- 수업: Prof. Jahwan Koo, *Arts and Advanced Big Data*, Week 6 – Open API Web Service
- 날씨 데이터: [Open-Meteo](https://open-meteo.com/) Forecast API (API 키 불필요, 비상업적 이용 무료)
- 옷차림 구간은 흔히 쓰이는 기온별 옷차림 표를 참고해 체감온도 기준으로 정리했습니다. 실제 날씨와 개인 체감에 따라 조절해 주세요.
- AI 활용: 프롬프트로 코드를 생성하고 수정하는 과정에서 Claude(Anthropic)를 사용했습니다.
