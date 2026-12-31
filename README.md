# 영상 제작 현황 (video_status)

DAINEDU 후안샘이 지금까지 만든 강의·숏폼·브이로그 영상을 시리즈별로 정리한 현황 사이트입니다.

- 사이트: https://yalli2.github.io/video_status/
- 기준일: 2026-12-31 (사무실 PC 다운로드·동영상·문서·바탕화면, C:\CLAUDE CODE, OneDrive\ClaudeSync, D:\최종영상, D:\C드라이브에서_옮긴_파일, E:\FC안양 직관 영상, GitHub coreano_basico·dainers_club)

## 업데이트 방법
1. `tools/raw.tsv`에 새 영상 파일 줄을 추가 (`폴더|파일명|MB|날짜|길이`). 휴대폰용·검수용·백업 사본은 넣지 않음
   - 다운로드에서 D드라이브(`C드라이브에서_옮긴_파일`)로 옮긴 파일은 `tools/moved.txt`에 `폴더|파일명`을 추가
2. 새 시리즈라면 `tools/build.py`의 `SERIES`에 항목 추가
   - 강의 제목이 파일명에 없는 시리즈는 `tools/titles.json`에서 관리
3. `cd tools && python3 build.py && python3 make_index.py`
