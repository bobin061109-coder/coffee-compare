"""
pages/cafe_recommender_page.py
위치 기반 카페 이용 패턴 분석 & 맞춤형 카페 추천 - Streamlit 페이지

이 파일 하나를 레포의 pages/ 폴더에 넣으면 Streamlit 멀티페이지 메뉴에
자동으로 노출되고, 바로 화면에서 기능을 사용할 수 있습니다.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict
from enum import Enum
from typing import List, Dict, Optional
import statistics

import streamlit as st
import pandas as pd


# ---------------------------------------------------------------------------
# 1. 데이터 모델 & 분석/추천 로직
# ---------------------------------------------------------------------------

class Purpose(str, Enum):
    TAKEOUT = "takeout"
    WORK = "work"
    SOCIAL = "social"
    UNKNOWN = "unknown"

PURPOSE_LABEL = {
    Purpose.TAKEOUT: "☕ 테이크아웃",
    Purpose.WORK: "💻 작업/공부",
    Purpose.SOCIAL: "👥 모임/소셜",
    Purpose.UNKNOWN: "❓ 패턴 불명확",
}


@dataclass
class VisitLog:
    cafe_id: str
    check_in: datetime
    check_out: datetime
    companions: int = 0

    @property
    def duration_minutes(self) -> float:
        return (self.check_out - self.check_in).total_seconds() / 60

    @property
    def hour(self) -> int:
        return self.check_in.hour

    @property
    def weekday(self) -> int:
        return self.check_in.weekday()


@dataclass
class Cafe:
    cafe_id: str
    name: str
    brand: str
    has_outlets: bool = False
    seat_count: int = 0
    noise_level: str = "medium"
    has_wifi: bool = True
    avg_price: int = 0
    rating: float = 0.0
    congestion_by_hour: Dict[int, float] = field(default_factory=dict)

    def congestion_at(self, hour: int) -> float:
        return self.congestion_by_hour.get(hour, 0.5)


@dataclass
class CafeUsageProfile:
    cafe_id: str
    visit_count: int
    avg_duration: float
    common_hours: List[int]
    inferred_purpose: Purpose


class VisitPatternAnalyzer:
    SHORT_VISIT_MIN = 15
    LONG_VISIT_MIN = 45
    SOCIAL_COMPANION_MIN = 1
    MORNING_RUSH = range(7, 10)
    EVENING_SOCIAL = range(18, 23)

    def __init__(self, logs: List[VisitLog]):
        self.logs = logs

    def _group_by_cafe(self):
        groups = defaultdict(list)
        for log in self.logs:
            groups[log.cafe_id].append(log)
        return groups

    def _infer_purpose(self, visits: List[VisitLog]) -> Purpose:
        if not visits:
            return Purpose.UNKNOWN
        avg_duration = statistics.mean(v.duration_minutes for v in visits)
        avg_companions = statistics.mean(v.companions for v in visits)
        hours = [v.hour for v in visits]
        morning_ratio = sum(1 for h in hours if h in self.MORNING_RUSH) / len(hours)
        evening_ratio = sum(1 for h in hours if h in self.EVENING_SOCIAL) / len(hours)

        if avg_companions >= self.SOCIAL_COMPANION_MIN or evening_ratio >= 0.4:
            return Purpose.SOCIAL
        if avg_duration <= self.SHORT_VISIT_MIN and morning_ratio >= 0.4:
            return Purpose.TAKEOUT
        if avg_duration >= self.LONG_VISIT_MIN:
            return Purpose.WORK
        return Purpose.UNKNOWN

    def analyze(self) -> List[CafeUsageProfile]:
        profiles = []
        for cafe_id, visits in self._group_by_cafe().items():
            hours = [v.hour for v in visits]
            profiles.append(CafeUsageProfile(
                cafe_id=cafe_id,
                visit_count=len(visits),
                avg_duration=statistics.mean(v.duration_minutes for v in visits),
                common_hours=self._most_common(hours),
                inferred_purpose=self._infer_purpose(visits),
            ))
        return profiles

    @staticmethod
    def _most_common(values: List[int], top: int = 3) -> List[int]:
        counts = defaultdict(int)
        for v in values:
            counts[v] += 1
        return [v for v, _ in sorted(counts.items(), key=lambda x: -x[1])[:top]]

    def overall_purpose(self) -> Purpose:
        return self._infer_purpose(self.logs)


PURPOSE_WEIGHTS = {
    Purpose.WORK: {"outlets": 0.35, "quiet": 0.35, "wifi": 0.2, "rating": 0.1},
    Purpose.SOCIAL: {"seat": 0.4, "rating": 0.3, "noise_ok": 0.2, "price": 0.1},
    Purpose.TAKEOUT: {"rating": 0.4, "price": 0.4, "congestion": 0.2},
    Purpose.UNKNOWN: {"rating": 0.5, "price": 0.3, "wifi": 0.2},
}


@dataclass
class Recommendation:
    cafe: Cafe
    score: float
    recommended_hour: int
    reason: str


class CafeRecommender:
    def __init__(self, cafes: List[Cafe]):
        self.cafes = cafes

    def _score_cafe(self, cafe: Cafe, purpose: Purpose, target_hour: int) -> float:
        w = PURPOSE_WEIGHTS[purpose]
        score = 0.0
        if "outlets" in w:
            score += w["outlets"] * (1.0 if cafe.has_outlets else 0.0)
        if "quiet" in w:
            score += w["quiet"] * {"low": 1.0, "medium": 0.5, "high": 0.0}.get(cafe.noise_level, 0.5)
        if "wifi" in w:
            score += w["wifi"] * (1.0 if cafe.has_wifi else 0.0)
        if "seat" in w:
            score += w["seat"] * min(cafe.seat_count / 50, 1.0)
        if "noise_ok" in w:
            score += w["noise_ok"] * {"low": 0.5, "medium": 1.0, "high": 0.8}.get(cafe.noise_level, 0.5)
        if "price" in w:
            score += w["price"] * (1.0 - min(cafe.avg_price / 10000, 1.0))
        if "congestion" in w:
            score += w["congestion"] * (1.0 - cafe.congestion_at(target_hour))
        if "rating" in w:
            score += w["rating"] * (cafe.rating / 5.0)
        return round(score, 3)

    def _best_hour(self, cafe: Cafe, preferred_hours: List[int]) -> int:
        candidates = preferred_hours or list(range(8, 21))
        return min(candidates, key=lambda h: cafe.congestion_at(h))

    def recommend(self, purpose: Purpose, preferred_hours: Optional[List[int]] = None, top_n: int = 3):
        preferred_hours = preferred_hours or []
        results = []
        for cafe in self.cafes:
            best_hour = self._best_hour(cafe, preferred_hours)
            score = self._score_cafe(cafe, purpose, best_hour)
            reason = self._build_reason(cafe, purpose, best_hour)
            results.append(Recommendation(cafe, score, best_hour, reason))
        return sorted(results, key=lambda r: -r.score)[:top_n]

    @staticmethod
    def _build_reason(cafe: Cafe, purpose: Purpose, hour: int) -> str:
        congestion = cafe.congestion_at(hour)
        congestion_desc = "여유로움" if congestion < 0.4 else "보통" if congestion < 0.7 else "혼잡"
        purpose_desc = {
            Purpose.WORK: "콘센트/조용한 좌석 보유",
            Purpose.SOCIAL: f"좌석 {cafe.seat_count}석, 평점 {cafe.rating}",
            Purpose.TAKEOUT: f"평균 {hour}시경 {congestion_desc}",
            Purpose.UNKNOWN: "전반적 평점/가격 기준",
        }[purpose]
        return f"{purpose_desc} · {hour}시 방문 시 예상 혼잡도: {congestion_desc}"


# ---------------------------------------------------------------------------
# 2. 샘플 데이터 (실제 서비스에서는 위치 서비스 로그 / DB로 교체)
# ---------------------------------------------------------------------------

def _sample_logs() -> List[VisitLog]:
    d = lambda h, m=0: datetime(2026, 12, 1, h, m)
    return [
        VisitLog("cafe_a", d(8, 0), d(8, 10), companions=0),
        VisitLog("cafe_a", d(8, 5), d(8, 15), companions=0),
        VisitLog("cafe_b", d(14, 0), d(15, 30), companions=0),
        VisitLog("cafe_b", d(10, 0), d(11, 20), companions=0),
        VisitLog("cafe_c", d(19, 0), d(21, 0), companions=2),
    ]


def _sample_cafes() -> List[Cafe]:
    return [
        Cafe("cafe_x", "조용한 작업실 카페", "BrandA", has_outlets=True,
             seat_count=20, noise_level="low", avg_price=5000, rating=4.5,
             congestion_by_hour={10: 0.3, 11: 0.4, 14: 0.6}),
        Cafe("cafe_y", "모임하기 좋은 카페", "BrandB", seat_count=60,
             noise_level="high", avg_price=6000, rating=4.2,
             congestion_by_hour={19: 0.5, 20: 0.7}),
        Cafe("cafe_z", "빠른 테이크아웃 카페", "BrandC", seat_count=5,
             noise_level="medium", avg_price=3500, rating=4.0,
             congestion_by_hour={8: 0.8, 9: 0.5}),
    ]


# ---------------------------------------------------------------------------
# 3. Streamlit 화면
# ---------------------------------------------------------------------------

st.set_page_config(page_title="위치 기반 카페 추천", page_icon="📍")
st.title("📍 위치 기반 카페 이용 패턴 & 맞춤 추천")
st.caption("방문 빈도 · 체류시간 · 방문 시간대를 분석해 이용 목적을 추론하고, 그에 맞는 카페와 방문 시간을 추천합니다.")

st.info("현재는 데모용 샘플 데이터로 동작합니다. 실제 서비스 연동 시 `VisitLog`를 위치 서비스(GPS/지오펜싱) 체크인 데이터로, `Cafe`의 혼잡도를 실데이터로 교체하세요.")

logs = _sample_logs()
cafes = _sample_cafes()

analyzer = VisitPatternAnalyzer(logs)
profiles = analyzer.analyze()
overall_purpose = analyzer.overall_purpose()

st.subheader("1. 카페별 방문 패턴 분석")
df = pd.DataFrame([{
    "카페": p.cafe_id,
    "방문 횟수": p.visit_count,
    "평균 체류시간(분)": round(p.avg_duration, 1),
    "주 방문 시간대": ", ".join(f"{h}시" for h in p.common_hours),
    "추정 목적": PURPOSE_LABEL[p.inferred_purpose],
} for p in profiles])
st.dataframe(df, use_container_width=True)

st.subheader("2. 당신의 주된 이용 목적")
st.success(f"현재 방문 패턴 기준 추정 목적: **{PURPOSE_LABEL[overall_purpose]}**")

st.subheader("3. 선호 방문 시간대 선택")
preferred_hours = st.multiselect(
    "추천받고 싶은 시간대를 고르세요 (복수 선택 가능)",
    options=list(range(6, 23)),
    default=[9, 10, 11],
    format_func=lambda h: f"{h}시",
)

st.subheader("4. 맞춤 카페 추천 결과")
recommender = CafeRecommender(cafes)
recs = recommender.recommend(overall_purpose, preferred_hours=preferred_hours)

for r in recs:
    with st.container(border=True):
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"**{r.cafe.name}** ({r.cafe.brand})")
            st.caption(r.reason)
        with col2:
            st.metric("추천 점수", r.score)
            st.markdown(f"🕒 추천 방문: **{r.recommended_hour}시**")
