Canonical page: https://digit-video.luopeike.com/ja/batch-extract-video-frames-on-mac

ワークフローガイド

# Macで動画フレームを一括抽出する

動画ファイルやフォルダを追加し、抽出プリセットを選び、結果を確認するかPNG/JPEG画像を自動出力できます。処理はMac内で行われます。

[App Store](https://apps.apple.com/app/id6508171056?ppid=dc893dec-1501-46f7-a577-d2e2b42b6525&pt=117873208&ct=web_batch_compare)

[Android APK](https://dl.digit-video.luopeike.com/DigIt-1.4.8.apk)

[ヘルプ](https://digit-video.luopeike.com/ja/help)

更新日: 2027-01-02

## はじめに

1. Macの一括処理ワークスペースに動画を追加するか、フォルダを選択します。サブフォルダの対応動画も対象になるため、必要な素材だけのフォルダを用意してください。

2. 動画を追加する前に、バランス、カバー、チュートリアル手順のプリセットを選びます。各ジョブは追加時の設定を保持し、その後の変更は新しいジョブに適用されます。

3. 自動出力では、出力先フォルダ、画像形式、名前のテンプレート、既存ファイルの扱いを設定します。名前変更は以前の出力を残します。上書きは専用の出力フォルダで使用してください。

4. 完了した結果を確認し、必要な画像を選んで出力します。現在の処理後に一時停止する操作は、実行中の動画が終わってからキューを止めます。再開すると残りの処理が続きます。

## 一括出力に含まれるもの

自動出力は動画ごとにフォルダを作成します。名前に動画名、フレーム番号、時刻を含められます。任意のJSONメタデータには画像名、時刻、スコアを記録でき、コンタクトシートでは全体を確認できます。プリセットの形式は自動出力に適用され、結果画面の選択画像はPNGで出力されます。

[![Mac一括ワークスペースのサンプルキューと抽出画像。表示は英語版です。](https://digit-video.luopeike.com/images/mac-batch-workspace.webp)](https://digit-video.luopeike.com/images/mac-batch-workspace.webp)

Mac一括ワークスペースのサンプルキューと抽出画像。表示は英語版です。

サンプル動画：Big Buck Bunny。© 2008 Blender Foundation。Dig Itでフレームを配置。 [Big Buck Bunny](https://peach.blender.org/about/) · [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)

## 必要な瞬間に絞って確認する

欲しい場面が抽出した2枚の間にあるときは、Macで元の動画を開いて「フレームの詳細確認」へ。可変フレームレートでも実際のフレームを前後にたどり、候補を追加するか、選択中の1枚と入れ替えられます。

[![サンプル動画を使ったMacの結果と元フレーム確認。表示は英語版です。](https://digit-video.luopeike.com/images/mac-frame-review.webp)](https://digit-video.luopeike.com/images/mac-frame-review.webp)

サンプル動画を使ったMacの結果と元フレーム確認。表示は英語版です。

サンプル動画：Big Buck Bunny。© 2008 Blender Foundation。Dig Itでフレームを配置。 [Big Buck Bunny](https://peach.blender.org/about/) · [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)

## Mac で間隔や時刻を指定して動画フレームを抽出

サンプリング、元解像度の書き出し、カバーの切り抜き、PDF コンタクトシートには Dig It 1.4.3 以降が必要です。サンプリングと元解像度の書き出しは Mac 専用で、カバーと PDF は Mac・iPhone・iPad で利用できます。

Mac のワークスペースに動画を追加する前に、フレーム選択で自動キーフレーム、一定間隔、指定した時刻、均等にサンプリングを選び、上限を 1〜120 に設定します。一定間隔は上限で停止し、均等サンプリングは動画全体をカバーします。時刻は秒数や HH:MM:SS（例：5, 00:12.5, 01:30）で指定できます。自動書き出しでは元動画の解像度を有効にするか、結果を選択して「書き出す → 元の解像度で書き出す → PNG/JPEG」を使います。元画像は 1 枚ずつデコードして保存し、拡大しません。4K 出力には 4K の元動画が必要です。元の解像度での書き出しにはワークスペース内の元動画が必要です。

## カバー画像と印刷用 PDF コンタクトシートを書き出す

Mac、iPhone、iPad で結果を 1 枚選び、「書き出す → カバーを書き出す」を使います。元の比率、16:9、9:16、1:1、4:3、切り抜き位置、最大辺を設定して PNG/JPEG を保存できます。JPEG は 2 MB 以下に制限できます。収まらない場合は画像サイズを小さくしてください。画像は拡大しません。「PDF コンタクトシート」では A4/Letter と 2〜4 列を選べます。最大 120 枚を時刻順に自動でページ分けし、動画名と時刻を付けます。選択がなければ残りの全結果を使用します。PNG シートは引き続き最大 40 枚です。

## MacとiPhone・iPadの違いは？

### Mac

Macには一括キュー、フォルダ読み込み、抽出プリセット、自動PNG/JPEG出力、近くの元動画フレームの確認があります。自動出力を有効にする前に出力先を選択してください。

### iPhone / iPad

写真やファイルからローカル動画を読み込み、バランス・カバー・手順モードから選択。2枚を比較し、PNG静止画、PNG/JPEGカバー、PNGまたはA4/レターのPDFコンタクトシート、GIF・無音MP4を書き出せます。

## 後から編集できるフレームセットを保存

保存ボタンで現在の結果全体と利用可能な時刻をローカル履歴に保持します。再度開いて確認、削除、出力し、同じ記録に変更を保存できます。元動画は履歴に保存されません。メタデータのみの古い記録から失われた画像は再作成できません。

## 関連ガイド

[動画のコンタクトシートを作る 動画の静止画と時刻を、PNG の一覧や自動改ページ付き PDF コンタクトシートに整理。カバー比較、場面の共有、チュートリアル手順の確認に活用でき、元動画を送る必要はありません。 ガイドを読む](https://digit-video.luopeike.com/ja/video-contact-sheet)

[動画から PNG・JPEG カバーを作る iPhone・iPadでカバー候補を2枚比較するか、Macで元動画をコマ送り。選んだ1枚をトリミングし、PNGまたはJPEGのサムネイルを書き出します。 ガイドを読む](https://digit-video.luopeike.com/ja/video-cover-image-from-video)

[動画をチュートリアルの手順画像に 手順モードで解説動画や画面収録の変化点を抽出。確認して選んだ PNG をノート、文書、プレゼンに活用できます。時刻付き PDF コンタクトシートで全体を確認することもできます。 ガイドを読む](https://digit-video.luopeike.com/ja/turn-video-into-step-images)

[選んだ動画フレームからGIF・MP4を作成 動画から抽出した静止画を2〜60枚選び、Mac・iPhone・iPadで無音の短いMP4やアニメーションGIFを作成できます。 ガイドを読む](https://digit-video.luopeike.com/ja/video-frames-to-gif-and-mp4)

[ヘルプ 2枚のフレームの比較、Macでの可変フレームレート動画の確認、編集の取り消し、カバー・コンタクトシート・GIF・無音MP4の書き出し方法を紹介します。](https://digit-video.luopeike.com/ja/help)

[Markdownで読む](https://digit-video.luopeike.com/ja/batch-extract-video-frames-on-mac.md)
