# 탄유(Tanyu) 이미지 자산

도로냥 마스코트 **탄유** 이미지입니다. 앱 저장소 `robinzx-spec/dasigeum-app`의 앱 내 자산을
그대로 가져와 웹에서 쓰기 좋게 크기·포맷만 바꾼 것이며, 그림을 다시 그리거나 색을 바꾸지
않았습니다.

## 원본

| 사이트 파일 | 앱 원본 (`dasigeum-app` `main` @ `f7f118f3a2591bf6a6cd166fe5c8c2d51ff003a6`) | 쓰는 곳 |
|---|---|---|
| `tanyu-hero.webp` | `src/preview/assets/tanyu/welcome.png` (320×257, sha256 `e2a686ef…`) | 첫 화면(히어로) 인사하는 탄유 |
| `tanyu-gift.webp` | `src/preview/assets/tanyu/shopping.png` (330×262, sha256 `c3b33282…`) | 냥 사용처 '기프티콘 교환' |
| `tanyu-support.webp` | `src/preview/assets/tanyu/love.png` (290×257, sha256 `c0f25858…`) | 냥 사용처 '길냥이 지원' |

## 변환 방법

1. 투명 여백만 잘라내고(가장자리 4~6px 유지), 알파 채널은 그대로 둡니다.
2. 긴 변 기준 목표 폭으로 Lanczos 리사이즈(히어로 520px, 카드 320px).
3. WebP(quality 88)로 저장. 결과물은 앱 원본 약 1.3MB → 세 파일 합계 약 112KB.

## 배경색

그림은 투명 배경이라 `--bg`(#F7F4EE)와 `--surface`(#FFFDF9) 어디에 놓아도 흰 사각형이
생기지 않습니다. 히어로에서는 `filter: drop-shadow()`로만 그림자를 줍니다.

## 주의

- 이 폴더의 파일은 공개 저장소에 포함되므로 **공개 자산**입니다. 앱 저장소(비공개)의 자산을
  사이트에 쓰기로 한 결정에 따라 복사했습니다.
- 새 포즈를 추가할 때는 앱 저장소의 `src/preview/assets/tanyu/sources.json`(원본 컷 좌표)을
  함께 확인하세요.
