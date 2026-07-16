# 메모리 포켓몬 (Memory Pokemon)

A tiny desktop widget that maps disk usage percent to Pokemon Pokedex numbers.  
디스크 사용률(%)과 같은 도감번호의 포켓몬 공식 이미지를 보여주는 데스크톱 위젯입니다.

For example, 1% shows No.0001 and 25% shows No.0025.  
이미지는 포켓몬 공식 사이트의 도감 이미지 URL을 사용하고, 실행 중 pokemon_cache에 저장됩니다.

메모리 포켓몬은 바탕화면 위에 둥둥 떠 있는 작은 시스템 위젯입니다.  
디스크 사용률을 반올림해 1~100번 포켓몬 중 같은 번호의 이미지를 표시합니다.

macOS와 Windows를 지원합니다.
포켓몬 이미지는 처음 표시될 때 자동으로 캐시됩니다. 

## Screenshots

<table>
  <tr>
    <td align="center">
      <img src="./cute.png" width="260"><br>
      <sub>디스크 사용률과 같은 번호의 포켓몬 표시</sub>
    </td>
    <td align="center">
      <img src="./simple.png" width="260"><br>
      <sub>공식 도감 이미지를 캐시해서 표시</sub>
    </td>
  </tr>
  <tr>
    <td align="center" colspan="2">
      <img src="./context-menu.png" width="400"><br>
      <sub>우클릭으로 디스크, RAM, 메모리 많이 쓰는 앱과 크기를 확인할 수 있습니다</sub>
    </td>
  </tr>
</table>


## 만든 이유

요즘 Claude Code와 Hermes 같은 AI 도구를 열심히 써보다 보니, 어느 순간 디스크 용량이 생각보다 빨리 줄어드는 걸 느낀다는 친구의 제보가 있었습니다.

클로드 데스크톱앱을 사용하면 가상환경, 패키지, 캐시, 데스크톱 앱 파일들이 조용히 쌓이는 구조라고 하던데 이걸 평소에 눈에 잘 띄게 관리하면 더 잘 관리하게 되지않을까? 싶었습니다.

디스크 사용률 숫자를 그대로 포켓몬 도감번호로 보면 상태가 직관적으로 보이고, 25%에서 피카츄가 나오는 식의 작은 재미도 생깁니다. 

그래서 만든 작은 시스템 모니터이자 데스크톱 펫입니다.


## Features

- 디스크 사용률을 1~100번 도감번호로 매핑해 포켓몬 이미지를 표시합니다
- RAM 사용량도 함께 볼 수 있습니다
- 메모리 많이 쓰는 앱을 확인할 수 있습니다
- 바탕화면 위에 둥둥 떠 있고, 드래그로 위치를 옮길 수 있습니다
- 우클릭으로 상세 사용량, 메모리 많이 쓰는 앱, 크기를 확인하고 바꿀 수 있습니다
- 공식 이미지가 pokemon_cache에 자동 저장되어 다음 실행부터 재사용됩니다
- 설정을 자동 저장합니다
- 로그인 시 자동 실행할 수 있습니다
- macOS와 Windows를 지원합니다

## Pokemon Images

포켓몬 이미지는 포켓몬 공식 사이트의 도감 이미지 URL을 사용합니다.
앱은 현재 디스크 사용률을 반올림한 값을 도감번호로 보고, 1 미만은 No.0001, 100 초과는 No.0100으로 보정합니다.

---

## Installation — macOS
```bash
git clone https://github.com/hyeonheebee/memory-cat.git
cd memory-cat
./install_mac.command        
```
`install_mac.command`는 더블클릭해서 실행해도 됩니다.
Python 3.9 이상이 설치되어 있으면, 가상환경을 만들고 필요한 의존성을 설치한 뒤 앱을 실행합니다.

삭제하려면 아래 명령어를 실행하세요.
```bash
./uninstall_mac.command
```
---

## Installation — Windows

Windows에서는 `windows/` 폴더의 `README.txt`를 참고해주세요.
간단히 실행하려면:
```bat
git clone https://github.com/hyeonheebee/memory-cat.git
cd memory-cat
pip install pyside6 psutil requests
pythonw windows\windows_cat.pyw
```

Python 없이 `.exe`로 사용하고 싶다면 아래 스크립트로 `.exe`를 만들 수 있어요.
```bat
pip install pyinstaller pyside6 psutil requests
windows\build_exe.bat
```
`dist\MemoryPokemon.exe`가 만들어집니다.


---

## Cache

포켓몬 이미지는 처음 필요한 번호가 표시될 때 공식 도감 이미지 URL에서 받아 pokemon_cache/에 저장합니다.
이미 캐시된 이미지는 다음 실행부터 다시 다운로드하지 않습니다.

---

## Project structure
```
desktop_cat.py             macOS app, built with PyObjC
metrics.py                 disk and memory metrics helper (macOS)
pokemon_assets.py          Pokemon image URL mapping and cache helper
windows/windows_cat.pyw    Windows app, built with PySide6
windows/pokemon_assets.py  Windows-local copy of the cache helper
pokemon_cache/             cached official Pokemon images, generated at runtime
```

## Privacy / 개인정보

메모리 포켓몬은 디스크/RAM 정보를 외부로 보내지 않습니다.

- 포켓몬 이미지를 캐시하기 위해 포켓몬 공식 이미지 URL에 요청할 수 있습니다
- 텔레메트리 없음
- 분석/추적 없음
- 디스크와 메모리 사용량은 내 컴퓨터 안에서만 확인합니다

## Notes
이 프로젝트는 재미로 시작한 작은 데스크톱 위젯입니다.

설치 환경에 따라 예상하지 못한 이슈가 있을 수 있습니다.  
써보다가 포켓몬 이미지가 안 뜨거나, 실행이 잘 안 되면 이슈로 알려주세요. 
[피드백 제보 링크](https://forms.gle/yeboaGjzpfzaqWAJA)

## 만든이 / License

심현희 ([@hyeonheebee](https://github.com/hyeonheebee)) + Claude 🐾 · [MIT](LICENSE)

