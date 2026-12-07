import csv

import pytest
import config
from main import 읽기, 정제, 내보내기
설정 = config.설정()
최댓값 = 설정["최댓값"]
def 행(분류, 값):    
    """테스트용 행 하나 — 열 이름은 config.py 에서 가져온다."""    
    return {설정["날짜열"]: "2026-03-01", 설정["분류열"]: 분류, 설정["수치열"]: 값}
def test_정상_행은_남는다():    
    남김, 버림 = 정제([행("식비", "55,905")], 설정)    
    assert 남김 == [("2026-03-01", "식비", 55905)]
def test_빈_칸은_버린다():    
    남김, 버림 = 정제([행("식비", "")], 설정)    
    assert 남김 == []    
    assert 버림["수치가 비어 있음"] == 1
def test_없는_파일은_오류를_낸다():            # 공통 버그 ① 을 지킨다    
    with pytest.raises(FileNotFoundError):        
        읽기("data/없는파일.csv")
@pytest.mark.parametrize("값, 남는가", [    
    (최댓값 - 1, True), (최댓값, True), (최댓값 + 1, False),
])
def test_최댓값까지는_남는다(값, 남는가):       # 공통 버그 ② 를 지킨다    
    남김, 버림 = 정제([행("식비", str(값))], 설정)    
    assert (len(남김) == 1) == 남는가
def test_쉼표가_든_금액도_살린다():    
    남김, 버림 = 정제([행("식비", "35,366")], 설정)    
    assert 남김 == [("2026-03-01", "식비", 35366)]


def test_결과를_csv로_내보낸다(tmp_path):
    경로 = tmp_path / "결과.csv"
    내보내기({
        "생활": [606873, 3, 300000],
        "교통": [750180, 2, 400000],
        "식비": [559905, 4, 200000],
    }, str(경로))

    with open(경로, encoding="utf-8-sig", newline="") as f:
        행들 = list(csv.reader(f))

    assert 행들 == [
        ["분류", "합계"],
        ["교통", "750180"],
        ["생활", "606873"],
        ["식비", "559905"],
    ]