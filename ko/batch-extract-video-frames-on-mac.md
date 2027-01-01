Canonical page: https://digit-video.luopeike.com/ko/batch-extract-video-frames-on-mac

작업 흐름 가이드

# Mac에서 동영상 프레임 일괄 추출하기

동영상 파일이나 폴더를 추가하고 추출 프리셋을 선택한 뒤 결과를 검토하거나 PNG/JPEG를 자동으로 내보내세요. 처리는 Mac에서 이루어집니다.

[App Store](https://apps.apple.com/app/id6508171056?ppid=dc893dec-1501-46f7-a577-d2e2b42b6525&pt=117873208&ct=web_batch_compare)

[Android APK](https://dl.digit-video.luopeike.com/DigIt-1.4.8.apk)

[도움말](https://digit-video.luopeike.com/ko/help)

업데이트: 2027-01-02

## 시작하기

1. Mac 일괄 작업 공간에 동영상을 추가하거나 폴더를 선택하세요. 하위 폴더의 지원 동영상도 포함되므로 필요한 클립만 담은 폴더를 준비하세요.

2. 동영상 추가 전에 균형 검토, 표지 또는 튜토리얼 단계 프리셋을 선택하세요. 각 작업은 추가 당시의 설정을 유지하고 이후 변경은 새 작업에 적용됩니다.

3. 자동 내보내기를 위해 출력 폴더, 이미지 형식, 이름 템플릿과 기존 파일 처리 방식을 설정하세요. 이름 변경은 이전 파일을 보존합니다. 덮어쓰기는 전용 출력 폴더에서만 사용하세요.

4. 완료된 결과를 검토하고 유용한 이미지를 선택해 내보내세요. 현재 작업 후 일시 정지는 진행 중인 동영상을 마친 뒤 큐를 멈추고, 계속은 남은 작업을 처리합니다.

## 일괄 내보내기에 포함되는 내용

자동 내보내기는 동영상마다 폴더를 만듭니다. 이름에 동영상 이름, 프레임 번호와 타임스탬프를 넣을 수 있습니다. 선택적 JSON 메타데이터에는 파일 이름, 시간과 점수가 기록되고 콘택트 시트로 전체 모습을 볼 수 있습니다. 프리셋 형식은 자동 내보내기에 적용되며 결과 페이지는 선택한 이미지를 PNG로 내보냅니다.

[![예시 큐와 추출 프레임이 있는 Mac 일괄 작업 공간입니다. 영어 인터페이스를 표시합니다.](https://digit-video.luopeike.com/images/mac-batch-workspace.webp)](https://digit-video.luopeike.com/images/mac-batch-workspace.webp)

예시 큐와 추출 프레임이 있는 Mac 일괄 작업 공간입니다. 영어 인터페이스를 표시합니다.

예시 동영상: Big Buck Bunny. © 2008 Blender Foundation. Dig It에서 프레임을 배치했습니다. [Big Buck Bunny](https://peach.blender.org/about/) · [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)

## 유용한 순간을 모아 검토하세요

원하는 장면이 추출된 두 이미지 사이에 있다면 Mac에서 원본 영상을 열고 ‘정밀 프레임 검토’를 사용하세요. 가변 프레임률 영상에서도 실제 프레임을 앞뒤로 한 장씩 확인해 후보를 추가하거나 선택한 한 장을 교체할 수 있습니다.

[![예시 동영상으로 보는 Mac 결과와 원본 프레임 검토입니다. 영어 인터페이스를 표시합니다.](https://digit-video.luopeike.com/images/mac-frame-review.webp)](https://digit-video.luopeike.com/images/mac-frame-review.webp)

예시 동영상으로 보는 Mac 결과와 원본 프레임 검토입니다. 영어 인터페이스를 표시합니다.

예시 동영상: Big Buck Bunny. © 2008 Blender Foundation. Dig It에서 프레임을 배치했습니다. [Big Buck Bunny](https://peach.blender.org/about/) · [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)

## Mac에서 간격 또는 타임스탬프로 프레임 추출

샘플링, 원본 해상도 내보내기, 표지 자르기 및 PDF 콘택트 시트는 Dig It 1.4.3 이상이 필요합니다. 샘플링과 원본 해상도 내보내기는 Mac 전용이며 표지와 PDF는 Mac, iPhone, iPad에서 사용할 수 있습니다.

Mac 작업 공간에 동영상을 추가하기 전에 프레임 선택에서 자동 키프레임, 고정 간격, 지정 타임스탬프 또는 균등 샘플링을 선택하고 1–120개 한도를 설정하세요. 고정 간격은 한도에서 멈추고 균등 샘플링은 전체 동영상을 다룹니다. 시간은 초 또는 HH:MM:SS 형식(예: 5, 00:12.5, 01:30)으로 입력합니다. 자동 내보내기에서 원본 해상도를 켜거나 결과를 선택해 내보내기 → 원본 해상도로 내보내기 → PNG/JPEG를 사용하세요. 원본 프레임은 하나씩 디코딩하고 저장하며 확대하지 않습니다. 4K 출력에는 4K 원본이 필요하고 작업 공간의 원본 동영상을 사용할 수 있어야 합니다.

## 커버 이미지와 인쇄용 PDF 콘택트 시트 내보내기

Mac, iPhone 또는 iPad에서 결과 하나를 선택하고 내보내기 → 커버 내보내기를 사용하세요. 원본 비율, 16:9, 9:16, 1:1 또는 4:3, 자르기 위치, 최대 변 길이를 선택해 PNG/JPEG로 저장합니다. JPEG는 2 MB 이하로 제한할 수 있으며 맞지 않으면 크기를 줄이세요. 이미지는 확대하지 않습니다. PDF 콘택트 시트에서는 A4/Letter와 2–4개 열을 선택합니다. 최대 120개 프레임을 시간순으로 자동 분할하고 동영상 이름과 타임스탬프를 표시합니다. 선택하지 않으면 남은 모든 결과를 사용합니다. PNG 시트는 여전히 최대 40개입니다.

## Mac과 iPhone·iPad의 차이는 무엇인가요?

### Mac

Mac에는 일괄 큐, 폴더 가져오기, 추출 프리셋, PNG/JPEG 자동 내보내기와 주변 원본 프레임 검토가 추가됩니다. 자동 내보내기 전에 출력 폴더를 선택하세요.

### iPhone / iPad

사진이나 파일에서 로컬 영상을 불러와 균형·커버·단계 모드를 선택하고, 두 프레임을 비교한 뒤 PNG 정지 이미지, 잘라낸 PNG/JPEG 커버, PNG 또는 A4/Letter PDF 콘택트 시트, GIF·무음 MP4를 내보낼 수 있습니다.

## 다시 편집할 수 있는 프레임 모음 저장

저장 버튼으로 현재 전체 결과와 사용 가능한 시간 정보를 로컬 기록에 보관합니다. 프로젝트를 다시 열어 검토, 삭제, 내보내기를 하고 같은 기록에 변경 사항을 저장할 수 있습니다. 원본 동영상은 저장하지 않으며 메타데이터만 있는 오래된 기록은 사라진 이미지를 다시 만들 수 없습니다.

## 관련 가이드

[동영상 콘택트 시트 만들기 시간 정보와 함께 동영상 이미지를 PNG 요약이나 자동 페이지 나누기 PDF 콘택트 시트로 정리하세요. 원본을 보내지 않고 표지를 비교하거나 장면과 튜토리얼 단계를 공유할 수 있습니다. 가이드 읽기](https://digit-video.luopeike.com/ko/video-contact-sheet)

[동영상에서 PNG 또는 JPEG 표지 만들기 iPhone이나 iPad에서 두 표지 후보를 비교하거나 Mac에서 원본 영상을 한 프레임씩 확인하세요. 한 장을 골라 자른 뒤 PNG 또는 JPEG 표지로 내보내세요. 가이드 읽기](https://digit-video.luopeike.com/ko/video-cover-image-from-video)

[동영상을 튜토리얼 단계 이미지로 단계 모드로 튜토리얼이나 화면 녹화의 변화 지점을 추출하세요. 선택한 PNG 이미지를 노트, 문서 또는 발표에 쓰거나 시간 정보가 있는 PDF 콘택트 시트로 전체를 살펴볼 수 있습니다. 가이드 읽기](https://digit-video.luopeike.com/ko/turn-video-into-step-images)

[선택한 동영상 프레임으로 GIF와 MP4 만들기 추출한 프레임 중 2–60장의 정지 이미지를 선택해 Mac, iPhone, iPad에서 소리 없는 짧은 MP4나 움직이는 GIF를 만드세요. 가이드 읽기](https://digit-video.luopeike.com/ko/video-frames-to-gif-and-mp4)

[도움말 두 프레임 비교, Mac에서 가변 프레임률 영상 확인, 편집 취소, 표지·콘택트 시트·GIF·무음 MP4 내보내기 방법을 안내합니다.](https://digit-video.luopeike.com/ko/help)

[Markdown으로 읽기](https://digit-video.luopeike.com/ko/batch-extract-video-frames-on-mac.md)
