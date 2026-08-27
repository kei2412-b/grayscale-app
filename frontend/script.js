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
const sliderContainer = document.getElementById("sliderContainer");
// pythonでバーガーの判別をする処理を行い、HTMLに表示するための変数
const predictionBtn = document.getElementById("predictionBtn");
const resultArea = document.getElementById("resultArea");
//スライドするカードのための変数
const track = document.getElementById("sliderTrack");
const slides = document.querySelectorAll(".slide-card");
let currentIndex = 0;
const totalSlides = slides.length;

function resetToInitialState() {
  // 1. input要素のファイル選択を解除
  fileInput.value = "";

  // 2. 判定結果・複製カードのクリア
  if (resultCard) {
    resultCard.innerHTML = "";
    resultCard.classList.add("hidden");
    resultCard.classList.remove("result-card");
  }

  if (resultArea) {
    resultArea.textContent = "";
    resultArea.classList.add("hidden");
    resultArea.classList.remove("result-area");
  }

  // 3. コンテナ類の表示切り替え
  if (firstContainer) {
    firstContainer.classList.remove("hidden");
    firstContainer.classList.add("first-container");
  }

  if (resultContainer) {
    resultContainer.classList.add("hidden");
    resultContainer.classList.remove("result-container");
  }

  if (sliderContainer) {
    sliderContainer.classList.remove("hidden");
    sliderContainer.classList.add("slider-container");
  }

  // 4. ヘッダーの高さやプレビュー画像を初期化
  if (header) {
    header.style.height = ""; // インラインスタイルを削除してデフォルトに戻す
  }
  originalImg.src = "";

  // 5. リセットボタン自体を非表示化
  if (resetBtn) {
    resetBtn.classList.add("hidden");
  }
}

// リセットボタンが押されたときのイベント
if (resetBtn) {
  resetBtn.addEventListener("click", resetToInitialState);
}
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
      sliderContainer.classList.remove('slider-container')
      sliderContainer.classList.add('hidden');
      originalImg.src = e.target.result; // 読み込んだ画像をimgタグにセット
      originalCard.style.display = "block"; // カードを表示する
      
      originalImg.onload = () => {
        // HTML上のimgタグの実際の表示サイズを取得
        const imgWidth = originalImg.clientWidth;
        const imgHeight = originalImg.clientHeight;

        //ボタンの取得
        const button = predictionBtn || document.querySelector(".prediction-btn");
        const buttonHeight = button ? button.offsetHeight : 0;
        const gap = 16;

        // コンテナのサイズを設定
        originalCard.style.height = `${imgHeight}px`;
        resultContainer.style.width = `${imgWidth}px`;
        resultContainer.style.height = `${imgHeight + buttonHeight + gap}px`;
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
    const productId = data.id;
    // const mainBlock = document.getElementById("main");
    const header = document.getElementById("header");
    const resultCard = document.getElementById("resultCard");

    const targetSlide = Array.from(slides).find(
      slide => slide.getAttribute('data-product') === productId
    )

    if (targetSlide) {
      // カードを丸ごと複製
      const clonedCard = targetSlide.cloneNode(true);

      clonedCard.style.height = '100%'

      header.style.height = '300px';
      // 表示エリアを一旦クリアにしてから複製カードを挿入する
      resultCard.classList.remove('hidden');
      resultCard.classList.add('result-card');
      resultCard.appendChild(clonedCard);
    }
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