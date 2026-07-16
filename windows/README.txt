메모리 포켓몬 (Windows 버전)
=============================

바탕화면에 떠 있는 작은 포켓몬 위젯입니다.
C: 드라이브 사용률(%)을 포켓몬 도감번호로 보고 같은 번호의 공식 도감 이미지를 표시합니다.
예: 1% -> No.0001, 25% -> No.0025.

[ 폴더 구성 ]
  windows_pokemon.pyw  ... 본체
  pokemon_assets.py    ... 포켓몬 이미지 URL/캐시 헬퍼
  pokemon_cache\       ... 공식 이미지 캐시 (자동 생성)
  config.json          ... 설정 (자동 생성)
  requirements.txt     ... 필요한 패키지
  build_exe.bat        ... (선택) exe 만들기
  psyduck_icon.ico     ... exe 아이콘

────────────────────────────────────────
방법 A. 파이썬으로 실행 (간단)
────────────────────────────────────────
1) 파이썬 설치
   https://www.python.org/downloads/ 에서 설치
   ※ 설치 첫 화면에서 "Add Python to PATH" 체크 필수!

2) 필요한 패키지 설치
   - Win + R -> cmd 입력 -> 엔터
   - 이 폴더로 이동 후 아래 입력:
       pip install pyside6 psutil requests

3) 실행
   - windows_pokemon.pyw 더블클릭
   - 안 뜨면 cmd에서 pythonw windows_pokemon.pyw 실행

────────────────────────────────────────
켤 때 자동 실행되게 하기 (선택)
────────────────────────────────────────
1) windows_pokemon.pyw 우클릭 -> "바로 가기 만들기"
2) Win + R -> 입력: shell:startup -> 엔터
3) 열린 시작프로그램 폴더에 방금 만든 바로 가기를 옮겨 넣기

────────────────────────────────────────
방법 B. exe 로 만들기 (파이썬 없이 더블클릭하고 싶을 때)
────────────────────────────────────────
1) 파이썬 설치 후: pip install pyinstaller pyside6 psutil requests
2) build_exe.bat 더블클릭
3) dist\MemoryPokemon.exe 가 생김 -> 그거만 있으면 실행됨
   (config.json 과 pokemon_cache 는 exe 옆에 생성됩니다)

[ 사용법 ]
  - 포켓몬 드래그 : 위치 이동
  - 포켓몬 우클릭 : 디스크/RAM 상세 + 크기 + 새로고침 + 종료
  - 크기 4종      : Small / Medium / Large / Huge

이미지 출처: https://pokemonkorea.co.kr/pokedex
만든이: 현희 (+ Claude)

