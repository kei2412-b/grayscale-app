// -------------------------------------------------------
// 各HTML要素を取得して変数に保存する
// -------------------------------------------------------
const fileInput      = document.getElementById("file-input");
// const searchBtn     = document.getElementById("search-btn");
const errorMessage   = document.getElementById("error-message");
const originalCard   = document.getElementById("original-card");
const originalImg    = document.getElementById("original-img");
// const resultCard     = document.getElementById("result-card");
const resultImg      = document.getElementById("result-img");
//追加要素
const firstContainer = document.getElementById("first-container");
const resultContainer= document.getElementById("result-container");
const mainBlock = document.getElementById("main");
// pythonでバーガーの判別をする処理を行い、HTMLに表示するための変数
const predictionBtn = document.getElementById("predictionBtn");
const resultArea = document.getElementById("resultArea");
//スライドするカードのための変数
const track = document.getElementById("sliderTrack");
const slides = document.querySelectorAll(".slide-card");
let currentIndex = 0;
const totalSlides = slides.length;
// -------------------------------------------------------
// ファイルが選択されたとき
// -------------------------------------------------------
fileInput.addEventListener("change", () => {
  const file = fileInput.files[0];

  if (file) {
    // ボタンを有効化する
    // searchBtn.disabled = false;

    // エラーメッセージを非表示にする
    errorMessage.style.display = "none";

    // 元画像をプレビュー表示する
    // FileReader を使ってローカルファイルをDataURLとして読み込む
    const reader = new FileReader();
    reader.onload = (e) => {
      originalImg.src = e.target.result;
      originalCard.style.display = "block";
      //　HTML の表示の変更
      firstContainer.classList.add('hidden');
      firstContainer.classList.remove('first-container');
      resultContainer.classList.remove('hidden');
      resultContainer.classList.add('result-container');
      mainBlock.classList.add('hidden');
      originalImg.src = e.target.result; // 読み込んだ画像をimgタグにセット
      originalCard.style.display = "block"; // カードを表示する
      
      originalImg.onload = () => {
        // HTML上のimgタグの実際の表示サイズを取得
        const imgWidth = originalImg.clientWidth;
        const imgHeight = originalImg.clientHeight;

        //ボタンの取得
        const button = predictionBtn || document.querySelector(".prediction^btn");
        const buttonHeight = button ? button.offsetHeight : 0;
        const gap = 16;

        // コンテナのサイズを設定
        resultContainer.style.width = `${imgWidth}px`;
        resultContainer.style.height = `${imgHeight + buttonHeight + gap}`;
      };
    };
    reader.readAsDataURL(file);

    // 変換後の画像カードを一旦隠す（前の変換結果をリセット）
    // resultCard.style.display = "none";
  } else {
    // ファイルが選択されていないときはボタンを無効化
    searchBtn.disabled = true;
  }
});

predictionBtn.addEventListener('click', async () => {
  //ファイルが選択されているか確認
  if (!fileInput.files[0]) {
    alert('画像を選択してください');
    return;
  }

  resultArea.textContent = '判定中...';
  //Python(fastAPI)に送るフォームデータを作成
  const formData = new FormData();
  // main.py の "file: UploadFile" と名前を合わせる
  formData.append("file", fileInput.files[0]);

  try {
    //FastAPIのエンドポイントへPOST送信
    const response = await fetch("http://localhost:8000/api/classify", {
      method: 'POST',
      body: formData
    });

    if (!response.ok) {
      throw new Error("サーバーでエラーが発生しました");
    }

    //FastAPIから返ってきた JSON {"status": "success", "result": "〇〇バーガー"}
    const data = await response.json();
    console.log("受け取ったデータ:", data);
    //HTMLを結果表示のエリアに切り替える
    if (resultContainer) resultContainer.classList.remove('result-container');
      resultContainer.classList.add('hidden');
    if (resultArea) resultArea.classList.remove('hidden');
      resultArea.classList.add('result-area');

    // ★ HTMLの要素に文字列を代入して表示!
    resultArea.textContent = `判定結果: ${data.result}`;
  
  } catch (error) {
    resultArea.textContent = `エラー: ${error.message}`;
  }
});
// -------------------------------------------------------
// 「グレースケールに変換」ボタンが押されたとき
// -------------------------------------------------------
// searchBtn.addEventListener("click", async () => {
//   const file = fileInput.files[0];

//   // ファイルが選択されていない場合は何もしない
//   if (!file) return;

//   // ボタンを一時的に無効化して、連打を防ぐ
//   searchBtn.disabled = true;
//   searchBtn.textContent = "変換中...";

//   // エラーメッセージを非表示にする
//   errorMessage.style.display = "none";

//   try {
//     // FormData を使ってファイルをマルチパート形式でまとめる
//     const formData = new FormData();
//     formData.append("file", file); // "file" はバックエンドの引数名と一致させる

//     // バックエンドのAPIにPOSTリクエストを送る
//     const response = await fetch("http://localhost:8000/api/grayscale", {
//       method: "POST",
//       body: formData,
//     });

//     // レスポンスがエラーの場合は例外を投げる
//     if (!response.ok) {
//       const errorData = await response.json();
//       throw new Error(errorData.detail || "変換に失敗しました。");
//     }

//     // レスポンスのバイナリデータ（PNG画像）を Blob として受け取る
//     const blob = await response.blob();

//     // Blob を画像URLに変換して <img> タグに表示する
//     const imageUrl = URL.createObjectURL(blob);
//     resultImg.src = imageUrl;
//     resultCard.style.display = "block"; // 結果カードを表示する

//   } catch (error) {
//     // エラーが発生した場合はメッセージを表示する
//     errorMessage.textContent = "エラー: " + error.message;
//     errorMessage.style.display = "block";
//   } finally {
//     // 処理が終わったらボタンを元に戻す
//     searchBtn.disabled = false;
//     searchBtn.textContent = "グレースケールに変換";
//   }
// });

//次のスライドへ移動する関数
// function moveToNextSlide() {
//   //最後のカードまで行ったら 0 に戻す
//   currentIndex = (currentIndex + 1) % totalSlides;
//   // x 軸方向に -100%, -200% とずらしていく
//   track.style.transform = `transulateX(-${currentIndex * 100}%)`;

// }
// // 3秒（3000ミリ秒）ごとに自動実行
// let slideInterval = setInterval(moveToNextSlide, 3000);
// // マウスを乗せたときに一時停止し、離れたら再開する設定
// const container = document.querySelector(".slider-container");
// container.addEventListener("mouseenter", () => clearInterval(slideInterval));
// container.addEventListener("mouseleave", () => {
//   slideInterval = setInterval(moveToNextSlide, 3000)
// })

document.addEventListener("DOMContentLoaded", () => {
  const track = document.getElementById('sliderTrack');
  const slides = document.querySelectorAll('.slide-card');


  if (!track || slides.length <= 1) {
    console.warn('⚠️ カードが1枚以下、またはトラックが見つからないためスライドを停止します');
    return;
  }

  let currentIndex = 0;
  const totalSlides = slides.length;

  function moveToNextSlide() {
    currentIndex = (currentIndex + 1) % totalSlides;
    
    const slideWidth = slides[0].getBoundingClientRect().width;
    const trackStyle = window.getComputedStyle(track);
    const gap = parseFloat(trackStyle.gap) || 0;
  
    const moveAmount = (slideWidth + gap) * currentIndex
    
    // 実際にスタイルを書き換える
    track.style.transform = `translateX(-${moveAmount}px)`;
  }

  // 3秒ごとに実行
  setInterval(moveToNextSlide, 3000);
});