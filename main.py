
# -*- coding: utf-8 -*-
"""기록 CSV를 읽어 분류별로 묶어 보는 프로그램."""

import csv
import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    try:
        with open(경로, encoding="utf-8") as f:
            for 행 in csv.DictReader(f):
                행들.append(행)
    except:
        return 행들
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행과 중복 행을 걸러 낸다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0, "중복": 0}
    중복확인 = set()

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        기록 = (행[설정["날짜열"]], 분류, 값)

        if 기록 in 중복확인:
            버림["중복"] += 1
            continue

        중복확인.add(기록)
        남김.append(기록)

    return 남김, 버림


def 묶기(남김):
    """분류별 합계, 건수, 최댓값을 한 번에 계산한다."""
    표 = {}

    for 날짜, 분류, 값 in 남김:
        if 분류 not in 표:
            표[분류] = [0, 0, 값]

        표[분류][0] += 값
        표[분류][1] += 1
        표[분류][2] = max(표[분류][2], 값)

    return 표


def 표_찍기(제목, 표, 단위=""):
    """표의 항목을 값이 큰 순서대로 출력한다."""
    print()
    print(제목)

    for 분류 in sorted(표, key=lambda k: -표[k]):
        값 = 표[분류]
        print("  %-12s %10s %s" % (분류, format(값, ","), 단위))


def 분석하고_출력하기(남김, 설정):
    """분류별 합계, 건수, 최댓값과 전체 평균을 출력한다."""
    단위 = 설정["단위"]
    묶인표 = 묶기(남김)

    합계표 = {분류: 값[0] for 분류, 값 in 묶인표.items()}
    건수표 = {분류: 값[1] for 분류, 값 in 묶인표.items()}
    최대표 = {분류: 값[2] for 분류, 값 in 묶인표.items()}

    표_찍기("[분류별 합계]", 합계표, 단위)
    표_찍기("[분류별 건수]", 건수표, "건")
    표_찍기("[분류별 최댓값]", 최대표, 단위)

    print()
    if len(남김) > 0:
        전체합 = sum(값 for 날짜, 분류, 값 in 남김)
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def 검색하기(남김, 설정):
    """입력한 음식종류의 분석 결과를 출력한다."""
    검색어 = input("\n검색할 음식종류를 입력하세요: ").strip()

    검색결과 = [
        기록 for 기록 in 남김
        if 기록[1] == 검색어
    ]

    if not 검색결과:
        print("해당 음식종류의 주문이 없습니다.")
        return

    print("\n[%s 검색 결과]" % 검색어)
    분석하고_출력하기(검색결과, 설정)

def 결과_저장하기(남김):
    """분류별 분석 결과를 CSV 파일로 저장한다."""
    표 = 묶기(남김)

    with open("summary.csv", "w", encoding="utf-8-sig", newline="") as f:
        작성기 = csv.writer(f)
        작성기.writerow(["음식종류", "합계", "건수", "최댓값"])

        for 분류 in sorted(표, key=lambda k: -표[k][0]):
            작성기.writerow([분류] + 표[분류])

    print("\n분석 결과를 summary.csv에 저장했습니다.")

def main():
    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)
    결과_저장하기(남김)
    검색하기(남김, 설정)


if __name__ == "__main__":
    main()


