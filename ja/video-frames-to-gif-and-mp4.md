Canonical page: https://digit-video.luopeike.com/ja/video-frames-to-gif-and-mp4

ワークフローガイド

# 選んだ動画フレームからGIF・MP4を作成

動画から抽出した静止画を2〜60枚選び、Mac・iPhone・iPadで無音の短いMP4やアニメーションGIFを作成できます。

[App Store](https://apps.apple.com/app/id6508171056?ppid=85cb12e0-302a-459d-9e78-da6338005bc6&pt=117873208&ct=web_gif_mp4)

[Android APK](https://dl.digit-video.luopeike.com/DigIt-1.4.8.apk)

[ヘルプ](https://digit-video.luopeike.com/ja/help)

更新日: 2027-01-02

選択フレームからのMP4・GIF作成には、Mac・iPhone・iPad版Dig It 1.4.5以降が必要です。この機能を目的にダウンロードする前に、App Storeで利用可能なバージョンをご確認ください。

## はじめに

1. 動画を読み込んでフレームを抽出し、結果画面で2〜60枚の画像を選びます。

2. 書き出しから「ショート動画を作成」または「GIFを作成」を選択。プレビューで確認し、各画像の表示時間と最大辺を設定します。逆順再生やGIFのループも選べます。

3. 書き出したファイルを保存・共有します。通常は元動画の時刻順で、逆順にもできます。履歴に残す場合はプロジェクトを別途保存してください。

## 表示時間・サイズ・書き出しの上限

1枚の表示時間は0.1・0.25・0.5・1・2秒。最大辺はMP4で720・1280・1920ピクセル、GIFで320・480・640ピクセルです。縦横比を保って共通のキャンバスに配置し、画像を拡大しません。1回につき2〜60枚。独立したCLIではなく、アプリの画面で利用する機能です。

[![4枚の選択フレームを使った実際のGIF書き出し設定。英語のMac画面を表示しています。](https://digit-video.luopeike.com/images/mac-frame-animation.webp)](https://digit-video.luopeike.com/images/mac-frame-animation.webp)

4枚の選択フレームを使った実際のGIF書き出し設定。英語のMac画面を表示しています。

サンプル動画：Big Buck Bunny。© 2008 Blender Foundation。Dig Itでフレームを配置。 [Big Buck Bunny](https://peach.blender.org/about/) · [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)

## GIFやMP4に元動画の動きや音声は残りますか？

いいえ。選択した静止画を指定した時間ずつ表示します。MP4は無音で、GIFにも音声はありません。元の連続した動きの復元、フレーム補間、AIによる動きの生成は行いません。見どころや手順の要約向けで、動画全体の動きを保つ変換ではありません。

## カバー画像と印刷用 PDF コンタクトシートを書き出す

サンプリング、元解像度の書き出し、カバーの切り抜き、PDF コンタクトシートには Dig It 1.4.3 以降が必要です。サンプリングと元解像度の書き出しは Mac 専用で、カバーと PDF は Mac・iPhone・iPad で利用できます。

Mac、iPhone、iPad で結果を 1 枚選び、「書き出す → カバーを書き出す」を使います。元の比率、16:9、9:16、1:1、4:3、切り抜き位置、最大辺を設定して PNG/JPEG を保存できます。JPEG は 2 MB 以下に制限できます。収まらない場合は画像サイズを小さくしてください。画像は拡大しません。「PDF コンタクトシート」では A4/Letter と 2〜4 列を選べます。最大 120 枚を時刻順に自動でページ分けし、動画名と時刻を付けます。選択がなければ残りの全結果を使用します。PNG シートは引き続き最大 40 枚です。

## MacとiPhone・iPadの違いは？

### Mac

Macには一括キュー、フォルダ読み込み、抽出プリセット、自動PNG/JPEG出力、近くの元動画フレームの確認があります。自動出力を有効にする前に出力先を選択してください。

### iPhone / iPad

写真やファイルからローカル動画を読み込み、バランス・カバー・手順モードから選択。2枚を比較し、PNG静止画、PNG/JPEGカバー、PNGまたはA4/レターのPDFコンタクトシート、GIF・無音MP4を書き出せます。

## 後から編集できるフレームセットを保存

保存ボタンで現在の結果全体と利用可能な時刻をローカル履歴に保持します。再度開いて確認、削除、出力し、同じ記録に変更を保存できます。元動画は履歴に保存されません。メタデータのみの古い記録から失われた画像は再作成できません。

## 関連ガイド

[Macで動画フレームを一括抽出する 動画ファイルやフォルダを追加し、抽出プリセットを選び、結果を確認するかPNG/JPEG画像を自動出力できます。処理はMac内で行われます。 ガイドを読む](https://digit-video.luopeike.com/ja/batch-extract-video-frames-on-mac)

[動画のコンタクトシートを作る 動画の静止画と時刻を、PNG の一覧や自動改ページ付き PDF コンタクトシートに整理。カバー比較、場面の共有、チュートリアル手順の確認に活用でき、元動画を送る必要はありません。 ガイドを読む](https://digit-video.luopeike.com/ja/video-contact-sheet)

[動画から PNG・JPEG カバーを作る iPhone・iPadでカバー候補を2枚比較するか、Macで元動画をコマ送り。選んだ1枚をトリミングし、PNGまたはJPEGのサムネイルを書き出します。 ガイドを読む](https://digit-video.luopeike.com/ja/video-cover-image-from-video)

[動画をチュートリアルの手順画像に 手順モードで解説動画や画面収録の変化点を抽出。確認して選んだ PNG をノート、文書、プレゼンに活用できます。時刻付き PDF コンタクトシートで全体を確認することもできます。 ガイドを読む](https://digit-video.luopeike.com/ja/turn-video-into-step-images)

[ヘルプ 2枚のフレームの比較、Macでの可変フレームレート動画の確認、編集の取り消し、カバー・コンタクトシート・GIF・無音MP4の書き出し方法を紹介します。](https://digit-video.luopeike.com/ja/help)

[Markdownで読む](https://digit-video.luopeike.com/ja/video-frames-to-gif-and-mp4.md)
