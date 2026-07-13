const dropzone = document.getElementById('dropzone');
const fileInput = document.getElementById('file-input');
const dropzoneContent = document.getElementById('dropzone-content');
const previewImg = document.getElementById('preview-img');
const submitBtn = document.getElementById('submit-btn');
const uploadForm = document.getElementById('upload-form');
const errorMsg = document.getElementById('error-msg');
 
const resultCard = document.getElementById('result-card');
const loading = document.getElementById('loading');
const resultContent = document.getElementById('result-content');
const resultPreviewImg = document.getElementById('result-preview-img');
const resultLabel = document.getElementById('result-label');
const confidenceValue = document.getElementById('confidence-value');
const resultDescription = document.getElementById('result-description');
const allPredictionsList = document.getElementById('all-predictions');
const resetBtn = document.getElementById('reset-btn');
const analyzeAgainBtn = document.getElementById('analyze-again-btn');
 
let selectedFile = null;
 
function showError(msg) {
  errorMsg.textContent = msg;
  errorMsg.hidden = false;
}
 
function clearError() {
  errorMsg.hidden = true;
  errorMsg.textContent = '';
}
 
function handleFile(file) {
  clearError();
  if (!file) return;
 
  const validTypes = ['image/png', 'image/jpeg', 'image/jpg'];
  if (!validTypes.includes(file.type)) {
    showError('Format file harus JPG, JPEG, atau PNG.');
    return;
  }
  if (file.size > 10 * 1024 * 1024) {
    showError('Ukuran file maksimal 10MB.');
    return;
  }
 
  selectedFile = file;
  const reader = new FileReader();
  reader.onload = (e) => {
    previewImg.src = e.target.result;
    previewImg.hidden = false;
    dropzoneContent.hidden = true;
  };
  reader.readAsDataURL(file);
  submitBtn.disabled = false;
}
 
// Catatan: dropzone sudah berupa <label for="file-input">, jadi klik di area
// ini SUDAH otomatis membuka file explorer secara native lewat browser.
// Tidak perlu (dan tidak boleh) ditambah fileInput.click() manual di sini,
// karena itu akan membuka dialog file dua kali.
 
fileInput.addEventListener('change', (e) => {
  handleFile(e.target.files[0]);
});
 
['dragenter', 'dragover'].forEach((evt) => {
  dropzone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropzone.classList.add('dragover');
  });
});
 
['dragleave', 'drop'].forEach((evt) => {
  dropzone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropzone.classList.remove('dragover');
  });
});
 
dropzone.addEventListener('drop', (e) => {
  const file = e.dataTransfer.files[0];
  handleFile(file);
});
 
async function runPrediction() {
  if (!selectedFile) return;
 
  clearError();
  resultCard.hidden = false;
  resultContent.hidden = true;
  loading.hidden = false;
  submitBtn.disabled = true;
 
  resultCard.scrollIntoView({ behavior: 'smooth', block: 'start' });
 
  const formData = new FormData();
  formData.append('file', selectedFile);
 
  try {
    const res = await fetch('/predict', {
      method: 'POST',
      body: formData,
    });
    const data = await res.json();
 
    if (!res.ok) {
      throw new Error(data.error || 'Terjadi kesalahan saat memproses gambar.');
    }
 
    resultPreviewImg.src = data.image_url;
    resultLabel.textContent = data.label;
    confidenceValue.textContent = `${data.confidence}%`;
    resultDescription.textContent = data.description;
 
    allPredictionsList.innerHTML = '';
    data.all_predictions.slice(0, 5).forEach((item, idx) => {
      const row = document.createElement('div');
      row.className = 'pred-row' + (idx === 0 ? ' top' : '');
      row.innerHTML = `
        <span class="pred-name">${item.label}</span>
        <span class="pred-bar-track"><span class="pred-bar-fill" style="width:0%"></span></span>
        <span class="pred-pct">${item.confidence}%</span>
      `;
      allPredictionsList.appendChild(row);
      requestAnimationFrame(() => {
        row.querySelector('.pred-bar-fill').style.width = `${item.confidence}%`;
      });
    });
 
    loading.hidden = true;
    resultContent.hidden = false;
  } catch (err) {
    loading.hidden = true;
    resultCard.hidden = true;
    showError(err.message);
  } finally {
    submitBtn.disabled = false;
  }
}
 
uploadForm.addEventListener('submit', (e) => {
  e.preventDefault();
  runPrediction();
});
 
analyzeAgainBtn.addEventListener('click', () => {
  runPrediction();
});
 
resetBtn.addEventListener('click', () => {
  selectedFile = null;
  fileInput.value = '';
  previewImg.hidden = true;
  dropzoneContent.hidden = false;
  submitBtn.disabled = true;
  resultCard.hidden = true;
  clearError();
  document.getElementById('coba').scrollIntoView({ behavior: 'smooth', block: 'start' });
});