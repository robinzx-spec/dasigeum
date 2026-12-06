# 카카오톡 링크 미리보기(OG 이미지) 적용 (2026-12-07)

`https://robinzx-spec.github.io/dasigeum/` 링크를 카카오톡에 보내면 썸네일이 없고 설명이
기본 문구("여기를 눌러 링크를 확인하세요")로 보이던 문제를 고친 기록입니다.

## 원인

공개 페이지 `<head>`에 Open Graph 메타가 하나도 없었습니다.

```
$ curl -s https://robinzx-spec.github.io/dasigeum/ | grep -c og:image
0
```

카카오톡 공유 크롤러는 `og:image`(절대 URL, PNG/JPG)와 `og:title`/`og:description`을 읽어
미리보기를 만들기 때문에, 태그가 없으면 제목·설명·이미지를 모두 기본값으로 대체합니다.

## 1. 공유 이미지 — `assets/og-doronyang.png`

| 항목 | 값 |
|---|---|
| 크기 | 1200 × 630 (1.91:1, 카카오톡 권장) |
| 형식 | PNG (8-bit RGB, 약 388 KB) |
| 소재 | 탄유(`assets/tanyu/tanyu-hero.webp`), 크림 `#F7F4EE`·브라운 `#754735`·코랄 `#C97B63` 팔레트 |
| 문구 | `모은 냥을, 길냥이에게` + `쇼핑하고, 출석하고, 모은 냥을 / 1냥 = 1원처럼 모아 사료·치료·TNR·구조에 씁니다` |

생성기는 `tools/og-card/make_og.py` 하나입니다.

```
python3 tools/og-card/make_og.py          # → assets/og-doronyang.png 덮어쓰기
```

- 필요 패키지: Pillow, numpy. Pretendard(SIL OFL 1.1)는 처음 실행할 때
  `tools/og-card/fonts/`에 내려받으며, 그 폴더는 `.gitignore`에 있습니다.
- 레이아웃 숫자는 최종 1200×630 좌표로 적혀 있고, 내부에서 3배(3600×1890)로 그린 뒤
  Lanczos로 줄여 가장자리를 매끄럽게 만듭니다.
- 문구를 바꾸려면 스크립트의 `모은 냥을,` / `길냥이에게` / 부제 문자열만 고치고 다시 실행합니다.
  문구가 길어지면 `w2`·`ink` 기준 하이라이트와 부제 줄바꿈 위치를 함께 확인해야 합니다.

## 2. 메타 태그 — 5개 페이지 전부

`index.html`·`terms.html`·`privacy.html`·`support.html`·`account-deletion.html`의
`<meta name="description">` 바로 뒤에 같은 순서로 넣었습니다. 모든 URL은 절대 주소입니다.

| 태그 | 값 |
|---|---|
| `og:type` | `website` |
| `og:site_name` | `도로냥` |
| `og:locale` | `ko_KR` |
| `og:title` | 페이지별 (예: `도로냥 — 모은 냥을, 길냥이에게`, `도로냥 이용약관`) |
| `og:description` | 페이지별 1~2줄 (정책 페이지는 시행일 포함) |
| `og:url` | `https://robinzx-spec.github.io/dasigeum/` + 페이지 경로 |
| `og:image` | `https://robinzx-spec.github.io/dasigeum/assets/og-doronyang.png` |
| `og:image:type` / `:width` / `:height` / `:alt` | `image/png` / `1200` / `630` / 탄유 인사 이미지 설명 |
| `twitter:card` | `summary_large_image` |
| `twitter:title` / `:description` / `:image` / `:image:alt` | og와 같은 값 |

정책·지원 페이지도 사업자 정보가 아닌 서비스 소개 이미지를 함께 쓰므로, 링크를 어디에 붙여도
같은 브랜드 카드가 보입니다.

## 3. 배포와 확인 (2026-12-07 01:57 KST)

- 커밋 `067c611`을 `main`에 푸시 → GitHub Pages(legacy, `main` `/`) 빌드 `built`.
- `curl -I https://robinzx-spec.github.io/dasigeum/assets/og-doronyang.png`
  → `HTTP/2 200`, `content-type: image/png`, `content-length: 397464`.
  내려받은 파일이 저장소 파일과 SHA-256 앞자리까지 일치(`8976c0f5…`), 크기 1200×630 확인.
- 라이브 HTML 5개 모두 `og:title`·`og:url`·`og:image`·`twitter:card` 반영 확인.

## 4. 카카오톡 캐시

링크를 이미 한 번 보낸 URL은 카카오 서버에 미리보기가 캐시되어 있어, 태그를 고쳐도 당분간
옛 미리보기가 보일 수 있습니다. 새 URL이나 쿼리가 붙은 URL은 즉시 새 카드로 보입니다.

캐시를 지우려면 **카카오 공유 디버거**(https://developers.kakao.com/tool/debugger/sharing)에서
`https://robinzx-spec.github.io/dasigeum/`를 넣고 `캐시 초기화`를 누르면 됩니다.
카카오 계정 로그인이 필요한 화면이라 저장소 작업만으로는 처리할 수 없습니다.

앞으로 이미지 문구를 바꿀 때는 같은 URL을 덮어쓰면 캐시 때문에 반영이 늦어질 수 있으므로,
`assets/og-doronyang-v2.png`처럼 파일 이름을 바꾸고 5개 페이지의 `og:image`를 함께 고치는 편이
확실합니다.
